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

test('topic UI keeps theory read-only and checks command answers on submit', async () => {
    class Element {
        constructor() { this.children = []; this.events = {}; this.attributes = {}; this.dataset = {}; this.textContent = ''; }
        append(...nodes) { this.children.push(...nodes); }
        replaceChildren(...nodes) { this.children = nodes; }
        setAttribute(name, value) { this.attributes[name] = value; }
        removeAttribute(name) { delete this.attributes[name]; }
        addEventListener(name, callback) { this.events[name] = callback; }
        focus() {}
    }
    const elements = new Map();
    const get = id => {
        if (!elements.has(id)) elements.set(id, new Element());
        return elements.get(id);
    };
    const previousDocument = globalThis.document;
    const previousFetch = globalThis.fetch;
    globalThis.document = {
        getElementById: get,
        createElement: () => new Element(),
        querySelectorAll: () => get('topic-list').children
    };
    globalThis.fetch = async url => ({ ok: true, json: async () => JSON.parse(fs.readFileSync(url)) });
    try {
        await import('../../js/interview.js');
        await new Promise(resolve => setImmediate(resolve));
        assert.equal(get('topic-list').children.length, 1);
        await get('topic-list').children[0].events.click();
        assert.equal(get('questions-view').hidden, false);
        assert.equal(get('question-list').children.length, 55);
        assert.equal(get('question-count').textContent, '55 questions');
        assert.equal(get('topic-list').children[0].children[1].textContent, '55 questions');
        assert.ok(get('question-list').children.slice(0, 35).every(item => item.children.length === 0));
        const [label, form, feedback] = get('question-list').children[35].children;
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
    } finally {
        globalThis.document = previousDocument;
        globalThis.fetch = previousFetch;
    }
});
