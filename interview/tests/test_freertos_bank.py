"""Check authored junior MCU/FreeRTOS material; never execute faulty firmware snippets."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BANK = json.loads((ROOT / 'data/questions/freertos.json').read_text())

# Syntax-only declarations, not a FreeRTOS implementation or an MCU model.
STUB = r'''
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <string.h>
typedef int BaseType_t;
typedef unsigned UBaseType_t;
typedef uint32_t TickType_t;
typedef void *QueueHandle_t;
typedef void *TaskHandle_t;
typedef void *SemaphoreHandle_t;
typedef void *TimerHandle_t;
#define pdTRUE 1
#define pdFALSE 0
#define pdPASS 1
#define portMAX_DELAY UINT32_MAX
#define pdMS_TO_TICKS(ms) ((TickType_t)(ms))
#define portYIELD_FROM_ISR(flag) ((void)(flag))
#define UART_IRQn 3
BaseType_t xQueueSend(QueueHandle_t, const void *, TickType_t);
BaseType_t xQueueSendFromISR(QueueHandle_t, const void *, BaseType_t *);
BaseType_t xQueueReceive(QueueHandle_t, void *, TickType_t);
QueueHandle_t xQueueCreate(UBaseType_t, UBaseType_t);
BaseType_t xTaskCreate(void (*)(void *), const char *, unsigned, void *, UBaseType_t, TaskHandle_t *);
void vTaskPrioritySet(TaskHandle_t, UBaseType_t);
void vTaskStartScheduler(void);
void vTaskDelay(TickType_t);
BaseType_t xTaskDelayUntil(TickType_t *, TickType_t);
TickType_t xTaskGetTickCount(void);
void vTaskNotifyGiveFromISR(TaskHandle_t, BaseType_t *);
uint32_t ulTaskNotifyTake(BaseType_t, TickType_t);
BaseType_t xSemaphoreTake(SemaphoreHandle_t, TickType_t);
BaseType_t xSemaphoreGive(SemaphoreHandle_t);
void NVIC_SetPriority(int, unsigned);
void NVIC_EnableIRQ(int);
void use_value(uint32_t);
void uart_read_exact(uint8_t *, size_t);
uint8_t uart_read_byte(void);
void log_text(const char *);
void sample_sensor(void);
bool bus_write(const uint8_t *, size_t);
void worker(void *);
void process_one_packet(void);
'''


class FreeRTOSBankTests(unittest.TestCase):
    def test_sections_provenance_and_answer_free_records(self):
        questions = BANK['questions']
        self.assertEqual(len(questions), 120)
        self.assertEqual(len({q['id'] for q in questions}), 120)
        normalized = [' '.join(q['question'].casefold().split()) for q in questions]
        self.assertEqual(len(set(normalized)), 120)
        self.assertEqual(list(Counter(q['section'] for q in questions).values()), [35, 20, 20, 15, 20, 10])
        self.assertEqual(Counter(q['kind'] for q in questions), {'open_ended': 90, 'code_reading': 20, 'code_writing': 10})
        for q in questions:
            for field in ['answer', 'answers', 'choices', 'explanation', 'grading']:
                self.assertNotIn(field, q)
        self.assertTrue(all(q['question'].startswith('Intentional bug:') for q in questions[90:110]))
        self.assertTrue(all(q['language'] == 'c' and q['code'] for q in questions[90:]))
        archive_path = ROOT.parent / BANK['source']['path']
        self.assertEqual(hashlib.sha256(archive_path.read_bytes()).hexdigest(), BANK['source']['sha256'])
        archive = json.loads(archive_path.read_text())
        self.assertEqual([q['question'] for q in archive['questions']], [q['question'] for q in questions])
        with sqlite3.connect((ROOT / 'database/interview.sqlite3').as_uri() + '?mode=ro', uri=True) as db:
            rows = db.execute("SELECT id, question, content_hash FROM questions WHERE topic_id='freertos' ORDER BY ordinal").fetchall()
            self.assertEqual(len(rows), 90)
            for row, q in zip(rows, questions[:90]):
                self.assertEqual(row[:2], (q['id'], q['question']))
                self.assertEqual(row[2], hashlib.sha256(q['question'].encode()).hexdigest())
            search = db.execute("SELECT question_id,question,answer FROM question_search WHERE topic_id='freertos'").fetchall()
            self.assertEqual({(r[0], r[1]) for r in search}, {(q['id'], q['question']) for q in questions[:90]})
            self.assertTrue(all(not r[2] for r in search))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM source_pages WHERE source_id='freertos-junior-authored'").fetchone()[0], 6)

    def test_c_snippets_have_valid_syntax_with_declared_mock_interfaces(self):
        compiler = shutil.which('cc') or shutil.which('gcc')
        if not compiler:
            self.skipTest('A C compiler is required for syntax-only snippet validation')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'interfaces.h').write_text(STUB)
            for name in ['FreeRTOS.h', 'task.h', 'queue.h', 'semphr.h']:
                (root / name).write_text('/* Syntax-only test header; interfaces.h supplies declarations. */\n')
            for q in BANK['questions'][90:]:
                with self.subTest(question=q['id']):
                    source = root / (q['id'] + '.c')
                    source.write_text(q['code'])
                    result = subprocess.run([compiler, '-std=c11', '-fsyntax-only', '-Werror=implicit-function-declaration',
                                             '-include', str(root / 'interfaces.h'), '-I', str(root), str(source)],
                                            text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
