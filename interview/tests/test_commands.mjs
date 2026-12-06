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

test('200 Linux commands accept references and reject changed commands without execution', () => {
    const bank = JSON.parse(fs.readFileSync(new URL('../data/questions/embedded-linux.json', import.meta.url)));
    assert.equal(bank.questions.length, 200);
    for (const q of bank.questions) {
        for (const answer of q.answers) {
            assert.equal(checkCommand(answer, q), true, q.id + ': ' + answer);
            assert.equal(checkCommand('  ' + answer + '  ', q), true);
            assert.equal(checkCommand(answer + ' extra', q), false);
            assert.equal(checkCommand(answer + '; echo injected', q), false);
            assert.equal(checkCommand(answer + '\nwhoami', q), false);
        }
        assert.equal(checkCommand('', q), false);
        assert.equal(checkCommand('unrelated-command', q), false);
    }
    assert.equal(checkCommand('cat\u00a0/etc/os-release', bank.questions[5]), false);
    const printHome = bank.questions[102];
    assert.equal(checkCommand("printf   '%s\\n'   \"$HOME\"", printHome), true);
    assert.equal(checkCommand("printf '%s\\n' '$HOME'", printHome), false);
    assert.equal(checkCommand("printf '%s  \\n' \"$HOME\"", printHome), false);
    const redirects = bank.questions[107];
    assert.equal(checkCommand('./sensor 2>&1 > /tmp/sensor.log', redirects), false);
    assert.equal(checkCommand('./sensor >> /tmp/sensor.log 2>&1', redirects), false);
});

test('Git tasks require complete ordered multiline sequences and accept declared per-step variants', () => {
    const bank = JSON.parse(fs.readFileSync(new URL('../data/questions/git.json', import.meta.url)));
    assert.equal(bank.questions.length, 50);
    for (const q of bank.questions) {
        const lines = q.answers[0].split('\n');
        assert.ok(lines.length >= 2);
        assert.equal(checkCommand(q.answers[0], q), true, q.id);
        assert.equal(checkCommand('\n  ' + lines.join('  \r\n\n  ') + '\n', q), true);
        assert.equal(checkCommand(lines.slice(1).join('\n'), q), false);
        assert.equal(checkCommand([...lines].reverse().join('\n'), q), false);
        assert.equal(checkCommand(lines.join(' && '), q), false);
        assert.equal(checkCommand(q.answers[0] + '\ngit status', q), false);
        assert.equal(checkCommand(q.answers[0].replace('git ', 'echo '), q), false);
        for (const [index, variants] of q.steps.entries()) {
            for (const variant of variants) {
                const changed = [...lines];
                changed[index] = variant;
                assert.equal(checkCommand(changed.join('\n'), q), true, variant);
                changed[index] += ' extra';
                assert.equal(checkCommand(changed.join('\n'), q), false);
            }
        }
    }
    const amend = bank.questions[8];
    assert.equal(checkCommand("git commit --amend -m 'Fix validation'\ngit log --oneline -1", amend), true);
    assert.equal(checkCommand('git commit --amend -m "Fix  validation"\ngit log --oneline -1', amend), false);
    assert.equal(checkCommand('git commit --amend -m "$(whoami)"\ngit log --oneline -1', amend), false);
    assert.equal(checkCommand('', amend), false);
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
        constructor(tagName) { this.tagName = tagName; this.children = []; this.events = {}; this.attributes = {}; this.dataset = {}; this.style = {}; this.value = ''; }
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
        assert.equal(get('topic-list').children.length, 10);
        await get('topic-list').children[0].events.click();
        assert.equal(get('questions-view').hidden, false);
        assert.equal(get('question-list').children.length, 1);
        assert.equal(get('body').dataset.mode, 'practice');
        assert.equal(get('question-count').textContent, '105 questions');
        assert.equal(get('topic-list').children[0].children[1].textContent, '105 questions');
        const buttons = () => get('question-navigation').children.flatMap(group => group.children[1].children);
        const jump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-list').children.length, 1);
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 105`);
            assert.equal(buttons().filter(button => button.attributes['aria-current']).length, 1);
            assert.equal(buttons()[index].attributes['aria-current'], 'step');
            return get('question-list').children[0];
        };
        assert.equal(buttons().length, 105);

        assert.equal(get('question-navigation').children.length, 4);
        assert.equal(get('previous-question').disabled, true);
        assert.equal(get('next-question').disabled, false);
        get('next-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 2 / 105');
        get('previous-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 1 / 105');
        jump(104);
        assert.equal(get('next-question').disabled, true);
        get('next-question').onclick();
        assert.equal(get('question-position').textContent, 'Question 105 / 105');
        for (let index = 0; index < 35; index++) {
            const item = jump(index);
            const [label, textarea] = item.children;
            assert.equal(item.children.length, 2);
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.autocomplete, 'off');
            assert.equal(textarea.value, '');
        }
        for (let index = 95; index < 105; index++) {
            const item = jump(index);
            assert.equal(item.children.length, 2);
            const [label, textarea] = item.children;
            assert.equal(textarea.rows, 16);
            assert.equal(label.htmlFor, textarea.id);
            textarea.value = 'Dockerfile\nFROM example:local';
            jump(0);
            assert.equal(jump(index).children[1].value, 'Dockerfile\nFROM example:local');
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
        assert.equal(get('question-position').textContent, 'Question 1 / 105');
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

        // CV uses ungraded theory and Python writing spaces.
        await get('topic-list').children[1].events.click();
        assert.equal(get('questions-title').textContent, 'Computer Vision');
        assert.equal(get('question-count').textContent, '90 questions');
        assert.equal(get('question-navigation').children.length, 2);
        assert.equal(buttons().length, 90);
        assert.equal(get('question-navigation').children[0].children[0].textContent, 'Theory');
        const cvQuestions = JSON.parse(fs.readFileSync(new URL('../data/questions/cv.json', import.meta.url))).questions;
        const cvJump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 90`);
            return get('question-list').children[0];
        };
        for (let index = 0; index < 60; index++) {
            const item = cvJump(index);
            assert.equal(item.className, 'theory-question');
            assert.equal(item.children.length, 2);
            const [label, textarea] = item.children;
            assert.equal(label.textContent, cvQuestions[index].question);
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.tagName, 'textarea');
            textarea.value = `My explanation ${index}`;
            cvJump(60);
            assert.equal(cvJump(index), item);
            assert.equal(textarea.value, `My explanation ${index}`);
        }
        for (let index = 60; index < 90; index++) {
            const item = cvJump(index);
            assert.equal(item.children.length, 3);
            const [label, snippet, textarea] = item.children;
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(snippet.children[0].textContent, cvQuestions[index].code);
            assert.equal(snippet.children[0].className, 'language-python');
            assert.ok(snippet.children[0].children.some(child => child.tagName === 'span'));
        }
        const cvInput = cvJump(60).children[2];
        cvInput.value = 'My OpenCV explanation';
        cvJump(89);
        assert.equal(get('next-question').disabled, true);
        assert.equal(cvJump(60).children[2].value, 'My OpenCV explanation');
        get('change-topic').events.click();
        await get('topic-list').children[1].events.click();
        assert.equal(cvJump(60).children[2].value, '');
        assert.notEqual(cvJump(60).children[2], cvInput);
        assert.equal(cvJump(0).children[1].value, '');
        // AWS has editorial MCQs and ungraded Boto3 coding exercises.
        await get('topic-list').children[2].events.click();
        assert.equal(get('questions-title').textContent, 'AWS');
        assert.equal(get('question-count').textContent, '120 questions');
        assert.equal(buttons().length, 120);
        assert.equal(get('question-navigation').children.length, 2);
        const aws = JSON.parse(fs.readFileSync(new URL('../data/questions/aws.json', import.meta.url))).questions;
        const awsJump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 120`);
            return get('question-list').children[0];
        };
        for (let index = 0; index < 100; index++) {
            const item = awsJump(index);
            assert.equal(item.className, 'multiple-choice-question');
            const [form] = item.children;
            const [fieldset, feedback] = form.children;
            assert.equal(feedback.textContent, '');
            const radios = fieldset.children.slice(1).map(label => label.children[0]);
            assert.equal(radios.length, 4);
            const wrong = aws[index].choices.findIndex(c => c.is_correct === 0);
            const correct = aws[index].choices.findIndex(c => c.is_correct === 1);
            radios[wrong].checked = true;
            form.events.change();
            assert.equal(feedback.textContent, 'Incorrect. Try again.');
            radios[wrong].checked = false;
            radios[correct].checked = true;
            form.events.change();
            assert.equal(feedback.textContent, 'Correct.');
            awsJump(100);
            assert.equal(awsJump(index), item);
            assert.equal(radios[correct].checked, true);
        }
        for (let index = 100; index < 120; index++) {
            const [label, snippet, textarea] = awsJump(index).children;
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(snippet.children[0].textContent, aws[index].code);
            assert.equal(snippet.children[0].className, 'language-python');
            assert.ok(snippet.children[0].children.some(child => child.tagName === 'span'));
        }
        assert.equal(get('next-question').disabled, true);
        const awsInput = awsJump(100).children[2];
        awsInput.value = 'Use an instance role';
        awsJump(0);
        assert.equal(awsJump(100).children[2].value, 'Use an instance role');
        await get('topic-list').children[2].events.click();
        assert.equal(awsJump(100).children[2].value, '');
        const awsRadio = awsJump(0).children[0].children[0].children[1].children[0];
        assert.ok(!awsRadio.checked);
        await get('topic-list').children[3].events.click();
        assert.equal(get('questions-title').textContent, 'LLM & NLP');
        assert.equal(get('question-count').textContent, '201 questions');
        assert.equal(buttons().length, 201);
        assert.equal(get('question-navigation').children.length, 2);
        assert.equal(get('question-navigation').children[0].children[0].textContent, 'Theory');
        const llm = JSON.parse(fs.readFileSync(new URL('../data/questions/llm.json', import.meta.url))).questions;
        const llmJump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 201`);
            return get('question-list').children[0];
        };
        for (let index = 0; index < 201; index++) {
            const item = llmJump(index);
            assert.equal(item.children[0].textContent, llm[index].question);
            assert.equal(item.className, index < 151 ? 'theory-question' : 'code-question');
            const input = item.children[index < 151 ? 1 : 2];
            assert.equal(input.tagName, 'textarea');
            if (index >= 151) {
                assert.equal(item.children[1].children[0].textContent, llm[index].code);
                assert.equal(item.children[1].children[0].className, 'language-python');
            }
            input.value = `Explanation ${index}`;
        }
        assert.equal(get('next-question').disabled, true);
        assert.equal(llmJump(0).children[1].value, 'Explanation 0');
        assert.equal(llmJump(151).children[2].value, 'Explanation 151');
        await get('topic-list').children[3].events.click();
        assert.equal(llmJump(0).children[1].value, '');
        assert.equal(llmJump(151).children[2].value, '');
        await get('topic-list').children[4].events.click();
        assert.equal(get('questions-title').textContent, 'Data Science');
        assert.equal(get('question-count').textContent, '181 questions');
        assert.equal(buttons().length, 181);
        assert.equal(get('question-navigation').children.length, 1);
        assert.equal(get('question-navigation').children[0].children[0].textContent, 'Theory');
        const ds = JSON.parse(fs.readFileSync(new URL('../data/questions/data-science.json', import.meta.url))).questions;
        const dsJump = index => {
            buttons()[index].events.click();
            assert.equal(get('question-position').textContent, `Question ${index + 1} / 181`);
            return get('question-list').children[0];
        };
        for (let index = 0; index < ds.length; index++) {
            const item = dsJump(index);
            assert.equal(item.className, 'theory-question');
            assert.equal(item.children.length, 2);
            const [label, textarea] = item.children;
            assert.equal(label.textContent, ds[index].question);
            assert.equal(label.htmlFor, textarea.id);
            assert.equal(textarea.tagName, 'textarea');
            textarea.value = `My answer ${index}`;
        }
        assert.equal(get('next-question').disabled, true);
        assert.equal(dsJump(0).children[1].value, 'My answer 0');
        assert.equal(get('previous-question').disabled, true);
        assert.equal(dsJump(180).children[1].value, 'My answer 180');
        await get('topic-list').children[4].events.click();
        assert.equal(dsJump(0).children[1].value, '');
        assert.equal(dsJump(180).children[1].value, '');
        await get('topic-list').children[5].events.click();
        assert.equal(get('question-count').textContent, '70 questions');
        assert.equal(get('question-navigation').children[1].children[0].textContent, 'SQL query practice');
        const databaseBank = JSON.parse(fs.readFileSync(new URL('../data/questions/databases.json', import.meta.url)));
        for (let index = 0; index < 70; index++) {
            buttons()[index].events.click();
            const item = get('question-list').children[0];
            const textarea = item.children.at(-1);
            assert.equal(item.children[0].textContent, databaseBank.questions[index].question);
            assert.equal(textarea.tagName, 'textarea');
            assert.equal(item.children.length, index < 50 ? 2 : 3);
            if (index >= 50) {
                assert.equal(item.children[1].children[0].textContent, databaseBank.questions[index].code);
                assert.equal(textarea.rows, 16);
            }
            textarea.value = `Answer ${index}`;
        }
        buttons()[50].events.click();
        assert.equal(get('question-list').children[0].children.at(-1).value, 'Answer 50');
        await get('topic-list').children[5].events.click();
        buttons()[50].events.click();
        assert.equal(get('question-list').children[0].children.at(-1).value, '');
        await get('topic-list').children[6].events.click();
        assert.equal(get('question-count').textContent, '200 questions');
        assert.equal(get('question-navigation').children.length, 10);
        const linux = JSON.parse(fs.readFileSync(new URL('../data/questions/embedded-linux.json', import.meta.url)));
        for (let index = 0; index < 200; index++) {
            buttons()[index].events.click();
            const item = get('question-list').children[0];
            assert.equal(item.className, 'command-question');
            const [label, form, feedback] = item.children;
            assert.equal(label.textContent, linux.questions[index].question);
            assert.equal(item.children.length, 3);
            assert.equal(form.className, 'command-form');
            const input = form.children[0];
            assert.equal(input.placeholder, 'Enter a Linux command…');
            input.value = 'wrong';
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'incorrect');
            input.events.input();
            assert.equal(feedback.textContent, '');
            input.value = linux.questions[index].answers[0];
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'correct');
        }
        buttons()[0].events.click();
        assert.equal(get('question-list').children[0].children[2].dataset.result, 'correct');
        await get('topic-list').children[6].events.click();
        assert.equal(get('question-list').children[0].children[1].children[0].value, '');
        assert.equal(get('question-list').children[0].children[2].textContent, '');
        await get('topic-list').children[7].events.click();
        assert.equal(get('questions-view').hidden, false);
        assert.equal(get('question-count').textContent, '50 questions');
        assert.equal(get('question-navigation').children.length, 5);
        const git = JSON.parse(fs.readFileSync(new URL('../data/questions/git.json', import.meta.url)));
        for (let index = 0; index < 50; index++) {
            buttons()[index].events.click();
            const [label, form, feedback] = get('question-list').children[0].children;
            const input = form.children[0];
            assert.equal(label.textContent, git.questions[index].question);
            assert.equal(input.tagName, 'textarea');
            assert.equal(input.rows, 8);
            assert.equal(input.attributes['aria-describedby'], feedback.id);
            input.value = git.questions[index].answers[0].split('\n')[0];
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'incorrect');
            input.events.input();
            assert.equal(feedback.textContent, '');
            input.value = git.questions[index].answers[0];
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'correct');
        }
        buttons()[0].events.click();
        assert.equal(get('question-list').children[0].children[1].children[0].value, git.questions[0].answers[0]);
        assert.equal(get('question-list').children[0].children[2].dataset.result, 'correct');
        await get('topic-list').children[7].events.click();
        assert.equal(get('question-list').children[0].children[1].children[0].value, '');
        assert.equal(get('question-list').children[0].children[2].textContent, '');
        await get('topic-list').children[8].events.click();
        assert.equal(get('questions-view').hidden, false);
        assert.equal(get('question-count').textContent, '120 questions');
        const freertos = JSON.parse(fs.readFileSync(new URL('../data/questions/freertos.json', import.meta.url)));
        assert.equal(get('question-navigation').children.length, 6);
        assert.deepEqual(get('question-navigation').children.map(group => group.children[1].children.length), [35, 20, 20, 15, 20, 10]);
        for (let index = 0; index < 120; index++) {
            buttons()[index].events.click();
            const item = get('question-list').children[0];
            const question = freertos.questions[index];
            assert.equal(item.children[0].textContent, question.question);
            const input = item.children.at(-1);
            assert.equal(input.tagName, 'textarea');
            assert.equal(input.id, question.id);
            assert.equal(input.rows, index >= 110 ? 16 : 4);
            assert.equal(item.children.length, index < 90 ? 2 : 3);
            if (index >= 90) {
                assert.equal(item.children[1].children[0].textContent, question.code);
                assert.equal(item.children[1].children[0].className, 'language-c');
            }
            if (index >= 110) assert.equal(input.placeholder, 'Write your C code and explain your reasoning…');
            assert.equal(item.children.some(node => node.className === 'command-feedback'), false);
            input.value = `notes for ${index}`;
        }
        for (const index of [0, 89, 90, 109, 110, 119]) {
            buttons()[index].events.click();
            assert.equal(get('question-list').children[0].children.at(-1).value, `notes for ${index}`);
        }
        await get('topic-list').children[8].events.click();
        buttons()[119].events.click();
        assert.equal(get('question-list').children[0].children.at(-1).value, '');
        // Numeric exercises share the navigation and temporary state contract.
        await get('topic-list').children[9].events.click();
        assert.equal(get('question-count').textContent, '150 questions');
        assert.equal(get('question-navigation').children.length, 10);
        assert.deepEqual(get('question-navigation').children.map(g => g.children[1].children.length), Array(10).fill(15));
        const math = JSON.parse(fs.readFileSync(new URL('../data/questions/math.json', import.meta.url)));
        for (let index = 0; index < 150; index++) {
            buttons()[index].events.click();
            const [label, form, feedback, help] = get('question-list').children[0].children;
            const input = form.children[0];
            assert.equal(get('question-list').children[0].className, 'math-question');
            assert.equal(label.className, 'math-prompt');
            assert.ok(label.textContent.length > 0);
            assert.equal(/[\^_]|\[\[/.test(label.textContent), false, math.questions[index].id);
            assert.equal(input.tagName, 'input');
            assert.equal(label.htmlFor, input.id);
            assert.ok(help.textContent.includes('0.000001'));
            input.value = String(math.questions[index].answer + 1);
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'incorrect');
            input.value = Number(math.questions[index].answer).toFixed(6);
            input.events.input();
            assert.equal(feedback.textContent, '');
            form.events.submit({ preventDefault() {} });
            assert.equal(feedback.dataset.result, 'correct', math.questions[index].id);
        }
        buttons()[0].events.click();
        assert.equal(get('question-list').children[0].children[2].dataset.result, 'correct');
        await get('topic-list').children[9].events.click();
        assert.equal(get('question-list').children[0].children[1].children[0].value, '');
        assert.equal(get('question-list').children[0].children[2].textContent, '');
        // Switching back keeps the Docker renderer and its bank intact.
        await get('topic-list').children[0].events.click();
        assert.equal(get('question-count').textContent, '105 questions');
        assert.equal(jump(0).className, 'theory-question');
    } finally {
        globalThis.document = previousDocument;
        globalThis.fetch = previousFetch;
    }
});
