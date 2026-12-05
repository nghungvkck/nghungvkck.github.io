// Run from the project root: node --test interview/tests/test_quiz.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { buildTopicBank, createQuiz, uniqueQuestions, gradeQuiz, isCorrect } from '../../js/interview-core.mjs';

const data = new URL('../data/questions/', import.meta.url);
const index = JSON.parse(fs.readFileSync(new URL('index.json', data)));
const documents = index.topics.map(t => JSON.parse(fs.readFileSync(new URL(t.file, data))));
const banks = documents.map(doc => buildTopicBank(doc));

test('uses source answers and only in-topic answers as generated distractors', () => {
    for (let i = 0; i < documents.length; i++) {
        const doc = documents[i];
        const valid = doc.questions.filter(q => q.answer && !['missing', 'incomplete'].includes(q.answer_status));
        const sourceAnswers = new Set(valid.map(q => q.answer));
        for (const q of banks[i]) {
            const original = valid.find(s => s.id === q.id);
            assert.ok(original);
            assert.ok(q.options.some(o => o.correct));
            assert.equal(q.topicId, doc.topic.id);
            if (q.generated && !/^(yes|no|true|false)[.!]?$/i.test(q.answer.trim())) {
                assert.equal(q.options.length, 4);
                assert.equal(new Set(q.options.map(o => o.text)).size, 4);
                assert.equal(q.options.find(o => o.correct).text, original.answer);
                q.options.forEach(o => assert.ok(sourceAnswers.has(o.text)));
            }
        }
    }
});

test('makes 30 distinct questions and represents every eligible selected source', () => {
    for (let run = 0; run < 20; run++) {
        const quiz = createQuiz(banks);
        assert.equal(quiz.length, 30);
        assert.equal(new Set(quiz.map(q => q.fingerprint)).size, 30);
        assert.equal(new Set(quiz.map(q => q.topicId)).size, banks.filter(bank => bank.length > 0).length);
    }
});

test('Docker questions without answers are excluded from automatic quizzes', () => {
    const docker = banks[index.topics.findIndex(t => t.id === 'docker')];
    assert.equal(docker.length, 0);
    assert.throws(() => createQuiz([docker]), /30/);
    assert.ok(createQuiz(banks).every(q => q.topicId !== 'docker'));
});

test('single NLP and LLM sources and their combination work independently', () => {
    const nlp = banks[index.topics.findIndex(t => t.id === 'nlp')];
    const llm = banks[index.topics.findIndex(t => t.id === 'llm')];
    for (const selected of [[nlp], [llm], [nlp, llm]]) {
        const quiz = createQuiz(selected);
        assert.equal(quiz.length, 30);
        assert.ok(quiz.every(q => selected.flat().some(s => s.id === q.id)));
    }
});

test('rejects insufficient or duplicated-only pools', () => {
    const small = banks[index.topics.findIndex(t => t.id === 'oop')];
    assert.ok(small.length < 30);
    assert.throws(() => createQuiz([small]), /30/);
    assert.throws(() => createQuiz([small, small]), /30/);
    assert.equal(uniqueQuestions([small, small]).length, small.length);
});

test('scores perfect, incorrect and mixed answers on a 10-point scale', () => {
    const quiz = createQuiz(banks);
    const answers = Object.fromEntries(quiz.map(q => [q.id, q.options.filter(o => o.correct).map(o => o.id)]));
    assert.deepEqual(gradeQuiz(quiz, answers), { correct: 30, total: 30, score: '10.00', percent: 100 });
    assert.equal(gradeQuiz(quiz, {}).score, '0.00');
    for (const q of quiz.slice(0, 15)) answers[q.id] = [q.options.find(o => !o.correct).id];
    assert.equal(gradeQuiz(quiz, answers).score, '5.00');
});

test('multiple-answer scoring requires exactly the correct set', () => {
    const q = { options: [{ id: 'a', correct: true }, { id: 'b', correct: false }, { id: 'c', correct: true }] };
    assert.equal(isCorrect(q, ['a']), false);
    assert.equal(isCorrect(q, ['a', 'b', 'c']), false);
    assert.equal(isCorrect(q, ['c', 'a']), true);
});
