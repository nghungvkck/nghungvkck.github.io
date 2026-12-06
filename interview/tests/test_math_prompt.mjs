import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { renderMathPrompt } from '../../js/math-prompt.mjs';

class Element {
    constructor(tagName) { this.tagName = tagName; this.children = []; this.attributes = {}; this.style = {}; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren(...nodes) { this.children = nodes; }
    setAttribute(key, value) { this.attributes[key] = value; }
    set textContent(text) { this.children = [text]; }
    get textContent() { return this.children.map(child => typeof child === 'string' ? child : child.textContent).join(''); }
}
const doc = { createElement: name => new Element(name) };
const render = text => { const target = new Element('label'); renderMathPrompt(target, text, doc); return target; };
function descendants(node) {
    return node.children.filter(child => typeof child !== 'string').flatMap(child => [child, ...descendants(child)]);
}
const tags = (node, tagName) => descendants(node).filter(child => child.tagName === tagName);
const bank = JSON.parse(fs.readFileSync(new URL('../data/questions/math.json', import.meta.url)));

test('transpose, inverse powers and compound subscripts keep the correct scope', () => {
    const result = render('x^TAx + A^(-1/2) + x_(k+1) + x1_k + ||C||_F² + R13');
    assert.deepEqual(tags(result, 'sup').map(x => x.textContent), ['T', '-1/2']);
    assert.deepEqual(tags(result, 'sub').map(x => x.textContent), ['k+1', 'k,1', 'F', '1,3']);
    assert.ok(result.textContent.includes('xTAx')); // Only T is a superscript, not TAx.
    assert.ok(result.textContent.includes('‖C‖F²'));
});

test('matrices have consistent rows and columns, preserve signs and use accessible labels', () => {
    const result = render('A=[[2+t,1,0],[1,3,-1],[0,1,2]], b=(1,2,3)^T.');
    const matrix = descendants(result).find(x => x.className === 'math-matrix');
    assert.equal(matrix.style.gridTemplateColumns, 'repeat(3, max-content)');
    assert.deepEqual(matrix.children.map(x => x.textContent), ['2+t', '1', '0', '1', '3', '-1', '0', '1', '2']);
    assert.equal(matrix.attributes.role, 'math');
    assert.equal(matrix.attributes['aria-label'], '3 by 3 matrix: 2+t, 1, 0; 1, 3, -1; 0, 1, 2');
    assert.ok(matrix.children.every(x => x.attributes['aria-hidden'] === 'true'));
});

test('statistics distinguish covariance Sigma, summation, bars and estimator hats', () => {
    const result = render('Σ=[[2,1],[1,3]]; Σ_(i=1)^N E_i; Xbar1-Xbar2; yhat; sup_H0 L; sup_θ>0 L');
    assert.ok(result.textContent.startsWith('Σ='));
    assert.ok(result.textContent.includes('∑'));
    assert.equal(descendants(result).filter(x => x.className === 'math-overbar').length, 2);
    assert.equal(descendants(result).filter(x => x.className === 'math-hat').length, 1);
    assert.ok(tags(result, 'sub').some(x => x.textContent === 'θ>0'));
    assert.ok(tags(result, 'sub').some(x => x.textContent === 'H0'));
    assert.deepEqual(tags(result, 'sup').map(x => x.textContent), ['N']);
});

test('all 150 prompts retain paragraph breaks and render authored notation without raw markup', () => {
    for (const question of bank.questions) {
        const result = render(question.question);
        assert.equal((result.textContent.match(/\n/g) || []).length, (question.question.match(/\n/g) || []).length, question.id);
        assert.equal(/[\^_]|\[\[|\b(?:Xbar|xbar|xhat|yhat)\b/.test(result.textContent), false, question.id);
        const matrices = descendants(result).filter(x => x.className === 'math-matrix');
        assert.equal(matrices.length, (question.question.match(/\[\[/g) || []).length, question.id);
        for (const matrix of matrices) {
            const [rows, , columns] = matrix.attributes['aria-label'].split(' ');
            assert.equal(matrix.children.length, Number(rows)*Number(columns), question.id);
        }
        for (const node of descendants(result)) assert.ok(['span', 'sub', 'sup'].includes(node.tagName));
    }
});

test('plain inequalities and HTML-like input remain safe literal text', () => {
    const source = 'For -1<t<1, P(X<Y). <img src=x onerror=alert(1)> & text';
    assert.equal(render(source).textContent, source);
    assert.equal(descendants(render(source)).length, 0);
    const target = render('A=[[1,2],[3,4]]');
    renderMathPrompt(target, 'Replacement text', doc);
    assert.equal(target.textContent, 'Replacement text');
    assert.equal(target.children.length, 1);
});
