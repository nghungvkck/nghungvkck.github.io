import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { checkCommand } from '../../js/command-checker.mjs';

const practice = JSON.parse(fs.readFileSync(new URL('../data/questions/docker.json', import.meta.url)));
const questions = practice.questions.filter(q => q.kind === 'command');

test('all 20 command exercises have unique IDs and accept their reference answers and aliases', () => {
    assert.equal(questions.length, 20);
    assert.equal(new Set(questions.map(q => q.id)).size, 20);
    for (const q of questions) {
        assert.ok(q.answers.length);
        for (const answer of q.answers) {
            assert.equal(checkCommand(answer, q), true, answer);
            for (const prefix of q.commands) {
                const suffix = answer.slice(q.commands[0].join(' ').length);
                assert.equal(checkCommand(prefix.join(' ') + suffix, q), true);
            }
            assert.equal(checkCommand('', q), false);
            assert.equal(checkCommand(answer + ' extra', q), false);
            assert.equal(checkCommand(answer + '; docker ps', q), false);
        }
    }
});

test('accepts whitespace, quotes, flag aliases, ordering, equals and attached short values', () => {
    const run = questions[4];
    for (const command of [
        '  docker   run --publish=8080:80 --name="web" --detach nginx:alpine  ',
        "docker container run -p8080:80 -d --name 'web' nginx:alpine",
        'docker run --name web -dp8080:80 nginx:alpine'
    ]) assert.equal(checkCommand(command, run), true, command);
    assert.equal(checkCommand('docker ps --all', questions[1]), true);
    assert.equal(checkCommand('docker exec --tty --interactive web sh', questions[11]), true);
    assert.equal(checkCommand('docker exec -ti web sh', questions[11]), true);
    assert.equal(checkCommand('docker build --tag=myapp:1.0 .', questions[12]), true);
});

test('rejects wrong arguments, missing/extra flags, shell expressions and case changes', () => {
    const run = questions[4];
    for (const command of [
        'docker run -d --name web -p 80:8080 nginx:alpine',
        'docker run --name web -p 8080:80 nginx:alpine',
        'docker run -d --name web -p 8080:80 --privileged nginx:alpine',
        'docker run -d --name web -p 8080:80 nginx:latest',
        'docker run -d --name WEB -p 8080:80 nginx:alpine',
        'docker run -dd --name web -p 8080:80 nginx:alpine',
        'docker run -d --name "web -p 8080:80 nginx:alpine',
        'docker run -d --name $NAME -p 8080:80 nginx:alpine',
        'docker run -d --name "$(echo web)" -p 8080:80 nginx:alpine',
        'docker run -d --name web -p 8080:80 nginx:alpine\ndocker ps'
    ]) assert.equal(checkCommand(command, run), false, command);
    assert.equal(checkCommand('docker ps', questions[1]), false);
    assert.equal(checkCommand('docker ps -a', questions[0]), false);
    assert.equal(checkCommand('docker exec -it sh web', questions[11]), false);
    assert.equal(checkCommand('docker exec -it web bash', questions[11]), false);
});

test('topic UI provides temporary theory writing spaces and checks command answers on submit', async () => {
    class Element {
        constructor(tagName) { this.tagName = tagName; this.children = []; this.events = {}; this.attributes = {}; this.dataset = {}; this.value = ''; }
        get textContent() { return this.children.map(child => typeof child === 'string' ? child : child.textContent).join(''); }
        set textContent(value) { this.children = value ? [value] : []; }
        append(...nodes) { this.children.push(...nodes); }
        replaceChildren(...nodes) { this.children = nodes; }
        setAttribute(name, value) { this.attributes[name] = value; }
        removeAttribute(name) { delete this.attributes[name]; }
        addEventListener(name, callback) { this.events[name] = callback; }
        focus() {}
        scrollIntoView() {}
    }
    const elements = new Map();
    const get = id => {
        if (!elements.has(id)) elements.set(id, new Element());
        return elements.get(id);
    };
    const previousDocument = globalThis.document;
    const previousFetch = globalThis.fetch;
    globalThis.document = {
        body: get('body'),
        getElementById: get,
        createElement: tagName => new Element(tagName),
        querySelectorAll: () => get('topic-list').children
    };
    globalThis.fetch = async url => ({ ok: true, json: async () => JSON.parse(fs.readFileSync(url)) });
    try {
        await import('../../js/interview.js');
        await new Promise(resolve => setImmediate(resolve));
        assert.equal(get('topic-list').children.length, 1);
        await get('topic-list').children[0].events.click();
        assert.equal(get('questions-view').hidden, false);
        assert.equal(get('question-list').children.length, 1);
        assert.equal(get('body').dataset.mode, 'practice');
        assert.equal(get('question-count').textContent, '95 questions');
        assert.equal(get('topic-list').children[0].children[1].textContent, '95 questions');
        const buttons = () => get('question-navigation').children.flatMap(group => group.children[1].children);
        const jump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-list').children.length, 1);
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 95`);
            assert.equal(buttons().filter(button => button.attributes['aria-current']).length, 1);
            assert.equal(buttons()[index].attributes['aria-current'], 'step');
            return get('question-list').children[0];
        };
        assert.equal(buttons().length, 95);
        assert.equal(get('question-navigation').children.length, 3);
        assert.equal(get('previous-question').disabled, true);
        assert.equal(get('next-question').disabled, false);
        get('next-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 2 / 95');
        get('previous-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 1 / 95');
        jump(94);
        assert.equal(get('next-question').disabled, true);
        get('next-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 95 / 95');
        for (let index = 0; index < 35; index++) {
            const item = jump(index);
            const [label, textarea] = item.children;
            assert.equal(item.children.length, 2);
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.autocomplete, 'off');
            assert.equal(textarea.value, '');
        }
        const theoryInput = jump(0).children[1];
        theoryInput.value = 'My practice answer';
        jump(1);
        assert.equal(jump(0).children[1], theoryInput);
        assert.equal(theoryInput.value, 'My practice answer');
        await get('topic-list').children[0].events.click();
        const freshTheoryInput = get('question-list').children[0].children[1];
        assert.notEqual(freshTheoryInput, theoryInput);
        assert.equal(freshTheoryInput.value, '');
        const codeQuestions = practice.questions.filter(q => q.kind === 'code_reading');
        for (const [index, question] of codeQuestions.entries()) {
            const item = jump(55 + index);
            const [label, snippet, textarea] = item.children;
            assert.equal(item.className, 'code-question');
            assert.equal(item.children.length, 3);
            assert.equal(label.textContent, question.question);
            assert.equal(snippet.tagName, 'pre');
            assert.equal(snippet.tabIndex, 0);
            assert.equal(snippet.children[0].tagName, 'code');
            assert.equal(snippet.children[0].textContent, codeQuestions[index].code);
            assert.equal(snippet.children[0].className, `language-${codeQuestions[index].language}`);
            assert.ok(snippet.children[0].children.some(child => child.tagName === 'span'));
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.autocomplete, 'off');
            assert.equal(textarea.value, '');
        }
        jump(55).children[2].value = 'My code explanation';
        jump(56);
        assert.equal(jump(55).children[2].value, 'My code explanation');
        await get('topic-list').children[0].events.click();
        assert.equal(jump(55).children[2].value, '');
        const commandItem = jump(35);
        const [label, form, feedback] = commandItem.children;
        const [input] = form.children;
        assert.equal(label.htmlFor, input.id);
        assert.equal(input.type, 'text');
        input.value = 'docker ps -a';
        form.events.submit({ preventDefault() {} });
        assert.equal(feedback.textContent, 'Incorrect. Try again.');
        assert.equal(input.attributes['aria-invalid'], 'true');
        input.value = 'docker ps';
        input.events.input();
        assert.equal(feedback.textContent, '');
        form.events.submit({ preventDefault() {} });
        assert.equal(feedback.textContent, 'Correct.');
        assert.equal(input.attributes['aria-invalid'], 'false');
        jump(0);
        assert.equal(jump(35), commandItem);
        assert.equal(input.value, 'docker ps');
        assert.equal(feedback.textContent, 'Correct.');
        get('change-topic').events.click();
        assert.equal(get('body').dataset.mode, undefined);
        assert.equal(get('questions-view').hidden, true);
        await get('topic-list').children[0].events.click();
        assert.equal(get('body').dataset.mode, 'practice');
        assert.equal(get('question-position').textContent, 'Question 1 / 95');
        assert.equal(jump(35).children[1].children[0].value, '');
        const { highlightCode } = await import('../../js/syntax-highlight.mjs');
        const code = new Element('code');
        const source = '# comment\nprintf \'<script>alert("x")</script> & text\\n\'';
        highlightCode(code, source, 'sh');
        assert.equal(code.textContent, source);
        const tokens = [];
        function inspect(node) {
            for (const child of node.children) {
                if (typeof child === 'string') continue;
                assert.equal(child.tagName, 'span');
                tokens.push(child.className);
                inspect(child);
            }
        }
        inspect(code);
        assert.ok(tokens.includes('token comment'));
        assert.ok(tokens.some(token => token.includes('string')));
        highlightCode(code, source, 'unknown-language');
        assert.equal(code.textContent, source);
        assert.equal(code.children.length, 1);
    } finally {
        globalThis.document = previousDocument;
        globalThis.fetch = previousFetch;
    }
});
