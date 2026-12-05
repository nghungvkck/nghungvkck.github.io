// Legacy quiz utilities use synthetic fixtures, independent of deleted banks.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { buildTopicBank, createQuiz, uniqueQuestions, gradeQuiz, isCorrect } from '../../js/interview-core.mjs';

function fixture(id, count) {
    return buildTopicBank({
        topic: { id, name: id }, source: { path: 'fixture.pdf' },
        questions: Array.from({ length: count }, (_, i) => ({
            id: `${id}-${i}`, question: `${id} sample ${i}`, answer: `${id} answer ${i}`,
            answer_status: 'source_unverified', page_start: 1, choices: []
        }))
    });
}

test('Docker theory remains excluded from the legacy automatic quiz', () => {
    const doc = JSON.parse(fs.readFileSync(new URL('../data/questions/docker.json', import.meta.url)));
    assert.equal(buildTopicBank(doc).length, 0);
    assert.throws(() => createQuiz([buildTopicBank(doc)]), /30/);
});

test('quiz selection uses unique questions and includes each eligible topic', () => {
    const banks = [fixture('sample-a', 40), fixture('sample-b', 20)];
    const quiz = createQuiz(banks);
    assert.equal(quiz.length, 30);
    assert.equal(new Set(quiz.map(q => q.fingerprint)).size, 30);
    assert.equal(new Set(quiz.map(q => q.topicId)).size, 2);
    const small = fixture('small', 10);
    assert.equal(uniqueQuestions([small, small]).length, 10);
    assert.throws(() => createQuiz([small, small]), /30/);
});

test('quiz scoring handles correct, wrong and partially correct attempts', () => {
    const quiz = createQuiz([fixture('sample', 40)]);
    const answers = Object.fromEntries(quiz.map(q => [q.id, q.options.filter(o => o.correct).map(o => o.id)]));
    assert.equal(gradeQuiz(quiz, answers).score, '10.00');
    assert.equal(gradeQuiz(quiz, {}).score, '0.00');
    for (const q of quiz.slice(0, 15)) answers[q.id] = [q.options.find(o => !o.correct).id];
    assert.equal(gradeQuiz(quiz, answers).score, '5.00');
    const question = { options: [{ id: 'a', correct: true }, { id: 'b', correct: false }, { id: 'c', correct: true }] };
    assert.equal(isCorrect(question, ['a']), false);
    assert.equal(isCorrect(question, ['a', 'b', 'c']), false);
    assert.equal(isCorrect(question, ['c', 'a']), true);
});
