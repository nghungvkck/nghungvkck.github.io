import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { parseNumericAnswer, checkNumericAnswer } from '../../js/numeric-checker.mjs';

const bank = JSON.parse(fs.readFileSync(new URL('../data/questions/math.json', import.meta.url)));

test('numeric input accepts decimals, signs, scientific notation and fractions', () => {
    for (const [input, expected] of [[' -1 / 4 ', -.25], ['+.5', .5], ['2e-3', .002], ['1/-2', -.5], ['0', 0], ['3.', 3]]) {
        assert.equal(parseNumericAnswer(input), expected);
    }
    for (const input of ['', ' ', 'NaN', 'Infinity', '1/0', '0/0', '1/2/3', '1,5', '25%', '2 kg', 'sqrt(2)', '1+1', '0x10', '1e999', '1e999/1e999', '1/1e-999', 'alert(1)', '1;2', '1 2', '1\n2']) {
        assert.equal(parseNumericAnswer(input), null, input);
    }
});

test('absolute tolerance rejects wrong and empty answers, including near zero', () => {
    const q = { answer: .25, absolute_tolerance: 1e-6 };
    assert.equal(checkNumericAnswer('1/4', q), true);
    assert.equal(checkNumericAnswer('0.2500005', q), true);
    assert.equal(checkNumericAnswer('0.250002', q), false);
    assert.equal(checkNumericAnswer('25', q), false);
    assert.equal(checkNumericAnswer('', { answer: 0, absolute_tolerance: 1e-6 }), false);
    assert.equal(checkNumericAnswer('0', { answer: 0, absolute_tolerance: 1e-6 }), true);
    for (const malformed of [{}, { answer: '0', absolute_tolerance: 1e-6 }, { answer: 0, absolute_tolerance: -1 }, { answer: Infinity, absolute_tolerance: 1 }]) {
        assert.equal(checkNumericAnswer('0', malformed), false);
    }
});

test('all 150 keys and six-place rounded answers pass; nearby wrong answers fail', () => {
    assert.equal(bank.questions.length, 150);
    for (const q of bank.questions) {
        assert.equal(checkNumericAnswer(String(q.answer), q), true, q.id);
        assert.equal(checkNumericAnswer(q.answer.toFixed(6), q), true, q.id);
        assert.equal(checkNumericAnswer(String(q.answer + .001), q), false, q.id);
    }
});
