import { checkCommand } from './command-checker.mjs?v=20261206-3';
import { highlightCode } from './syntax-highlight.mjs?v=20261205-2';
import { checkNumericAnswer } from './numeric-checker.mjs?v=20261206-1';
import { renderMathPrompt } from './math-prompt.mjs?v=20261206-1';

const $ = id => document.getElementById(id);
const DATA_URL = new URL('../interview/data/questions/', import.meta.url);
const ENABLED_TOPIC_IDS = new Set(['docker', 'cv', 'aws', 'llm', 'data-science', 'databases', 'embedded-linux', 'git', 'freertos', 'math']);
let activeTopic = null;

function createTheoryQuestion(question) {
    const item = document.createElement('li');
    const prompt = document.createElement('label');
    const input = document.createElement('textarea');
    item.className = question.kind === 'code_reading' ? 'code-question' : 'theory-question';
    prompt.textContent = question.question;
    prompt.htmlFor = question.id;
    input.id = question.id;
    input.className = 'theory-answer';
    input.rows = question.kind === 'code_writing' ? 16 : 4;
    input.placeholder = question.kind === 'code_writing'
        ? (question.language === 'sql' ? 'Write your SQL query here…'
            : question.language === 'c' ? 'Write your C code and explain your reasoning…'
                : 'Write complete files here, with a filename before each file…')
        : 'Write your answer here…';
    input.autocomplete = 'off';
    item.append(prompt);
    if (question.kind === 'code_reading' || (question.kind === 'code_writing' && question.code)) {
        const snippet = document.createElement('pre');
        const code = document.createElement('code');
        snippet.className = 'question-code';
        snippet.tabIndex = 0;
        snippet.setAttribute('aria-label', `${question.language} code`);
        code.className = `language-${question.language}`;
        highlightCode(code, question.code, question.language);
        snippet.append(code);
        item.append(snippet);
    }
    item.append(input);
    return item;
}

function createMultipleChoiceQuestion(question) {
    const item = document.createElement('li');
    const form = document.createElement('form');
    const fieldset = document.createElement('fieldset');
    const legend = document.createElement('legend');
    const feedback = document.createElement('p');
    item.className = 'multiple-choice-question';
    form.className = 'multiple-choice-form';
    legend.textContent = question.question;
    fieldset.append(legend);
    feedback.id = `${question.id}-feedback`;
    feedback.className = 'command-feedback';
    feedback.setAttribute('role', 'status');
    fieldset.setAttribute('aria-describedby', feedback.id);
    const options = question.choices.map(choice => {
        const label = document.createElement('label');
        const input = document.createElement('input');
        const text = document.createElement('span');
        label.className = 'multiple-choice-option';
        input.type = 'radio';
        input.name = question.id;
        input.value = choice.label;
        input.required = true;
        input.autocomplete = 'off';
        text.textContent = `${choice.label.toUpperCase()}. ${choice.text}`;
        label.append(input, text);
        fieldset.append(label);
        return { input, choice };
    });
    form.append(fieldset, feedback);
    form.addEventListener('submit', event => event.preventDefault());
    form.addEventListener('change', () => {
        const selected = options.find(option => option.input.checked);
        if (!selected) return;
        const correct = selected.choice.is_correct === 1;
        feedback.textContent = correct ? 'Correct.' : 'Incorrect. Try again.';
        feedback.dataset.result = correct ? 'correct' : 'incorrect';
    });
    item.append(form);
    return item;
}

function createCommandQuestion(question, numeric = false) {
    const item = document.createElement('li');
    item.className = numeric ? 'math-question' : 'command-question';
    const prompt = document.createElement('label');
    const multiline = question.grading === 'git_sequence';
    const input = document.createElement(multiline ? 'textarea' : 'input');
    const form = document.createElement('form');
    const button = document.createElement('button');
    const feedback = document.createElement('p');
    if (numeric) renderMathPrompt(prompt, question.question);
    else prompt.textContent = question.question;
    prompt.htmlFor = question.id;
    input.id = question.id;
    if (multiline) input.rows = 8;
    else input.type = 'text';
    input.placeholder = question.placeholder || 'docker …';
    input.required = true;
    input.autocomplete = 'off';
    input.spellcheck = false;
    input.autocapitalize = 'off';
    input.setAttribute('aria-describedby', `${question.id}-feedback`);
    button.type = 'submit';
    button.textContent = 'Check';
    feedback.id = `${question.id}-feedback`;
    feedback.className = 'command-feedback';
    feedback.setAttribute('role', 'status');
    form.className = multiline ? 'command-form command-sequence-form' : 'command-form';
    form.append(input, button);
    form.addEventListener('submit', event => {
        event.preventDefault();
        const correct = numeric ? checkNumericAnswer(input.value, question) : checkCommand(input.value, question);
        feedback.textContent = correct ? 'Correct.' : 'Incorrect. Try again.';
        feedback.dataset.result = correct ? 'correct' : 'incorrect';
        input.setAttribute('aria-invalid', String(!correct));
    });
    input.addEventListener('input', () => {
        feedback.textContent = '';
        delete feedback.dataset.result;
        input.removeAttribute('aria-invalid');
    });
    item.append(prompt);
    item.append(form, feedback);
    if (numeric) {
        const help = document.createElement('p');
        help.id = `${question.id}-help`;
        help.className = 'muted';
        help.textContent = `${question.difficulty[0].toUpperCase()}${question.difficulty.slice(1)} · Enter one number or fraction (e.g. 0.25 or 1/4). Use a decimal point. Round to at least 6 decimal places; absolute tolerance: 0.000001. No units or percent signs.`;
        input.setAttribute('aria-describedby', `${help.id} ${feedback.id}`);
        item.append(help);
    }
    return item;
}

async function fetchJSON(url) {
    const response = await fetch(url, { cache: 'no-cache' });
    if (!response.ok) throw new Error(`Unable to load data (${response.status}).`);
    return response.json();
}

async function showTopic(topic, button) {
    activeTopic = topic.id;
    document.querySelectorAll('#topic-list button').forEach(node => {
        node.setAttribute('aria-pressed', String(node === button));
    });
    $('questions-view').hidden = true;
    $('question-list').replaceChildren();
    $('app-message').textContent = 'Loading questions…';
    try {
        const doc = await fetchJSON(new URL(topic.file, DATA_URL));
        if (activeTopic !== topic.id) return;
        $('questions-title').textContent = topic.name;
        $('question-count').textContent = `${doc.questions.length} ${doc.questions.length === 1 ? 'question' : 'questions'}`;
        const items = doc.questions.map(question => {
            if (question.kind === 'numeric') return createCommandQuestion(question, true);
            if (question.kind === 'command') return createCommandQuestion(question);
            if (question.kind === 'multiple_choice') return createMultipleChoiceQuestion(question);
            return createTheoryQuestion(question);
        });
        let currentIndex = 0;
        const navigationButtons = [];
        function selectQuestion(index) {
            if (index < 0 || index >= items.length) return;
            currentIndex = index;
            // Reuse the same nodes to keep writing and feedback only in this session.
            $('question-list').replaceChildren(items[index]);
            $('question-list').start = index + 1;
            $('question-position').textContent = `Question ${index + 1} / ${items.length}`;
            $('previous-question').disabled = index === 0;
            $('next-question').disabled = index === items.length - 1;
            navigationButtons.forEach((node, buttonIndex) => {
                if (buttonIndex === index) node.setAttribute('aria-current', 'step');
                else node.removeAttribute('aria-current');
            });
            navigationButtons[index]?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
            $('question-content').scrollTop = 0;
        }
        $('question-navigation').replaceChildren();
        const groups = new Map();
        const labels = { open_ended: 'Theory', multiple_choice: 'Multiple choice', command: 'Commands', code_reading: 'Code reading', code_writing: 'Write complete files' };
        doc.questions.forEach((question, index) => {
            const groupedBySection = ['embedded-linux', 'git', 'freertos', 'math'].includes(topic.id);
            const groupKey = groupedBySection ? question.section : question.kind;
            if (!groups.has(groupKey)) {
                const group = document.createElement('div');
                const heading = document.createElement('p');
                const grid = document.createElement('div');
                group.className = 'question-navigation-group';
                heading.className = 'question-group-title';
                heading.id = `navigation-${groupKey.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
                heading.textContent = groupedBySection ? question.section : question.kind === 'code_writing' && doc.topic.id === 'databases' ? 'SQL query practice' : labels[question.kind] || 'Questions';
                grid.className = 'question-number-grid';
                grid.setAttribute('role', 'group');
                grid.setAttribute('aria-labelledby', heading.id);
                group.append(heading, grid);
                $('question-navigation').append(group);
                groups.set(groupKey, grid);
            }
            const jump = document.createElement('button');
            jump.type = 'button';
            jump.className = 'question-number';
            jump.textContent = String(index + 1);
            jump.title = question.question;
            jump.setAttribute('aria-label', `Question ${index + 1}: ${question.question}`);
            jump.setAttribute('aria-controls', 'question-list');
            jump.addEventListener('click', () => selectQuestion(index));
            groups.get(groupKey).append(jump);
            navigationButtons.push(jump);
        });
        $('previous-question').onclick = () => selectQuestion(currentIndex - 1);
        $('next-question').onclick = () => selectQuestion(currentIndex + 1);
        $('question-position').textContent = '';
        $('previous-question').disabled = true;
        $('next-question').disabled = true;
        selectQuestion(0);
        $('questions-view').hidden = false;
        document.body.dataset.mode = 'practice';
        $('app-message').textContent = items.length ? '' : 'No questions yet.';
        $('questions-title').focus({ preventScroll: true });
    } catch {
        if (activeTopic !== topic.id) return;
        $('app-message').textContent = 'Unable to load questions. Select the topic to retry.';
    }
}

$('change-topic').addEventListener('click', () => {
    delete document.body.dataset.mode;
    $('questions-view').hidden = true;
    $('topics-title').focus({ preventScroll: true });
});

async function loadTopics() {
    $('app-message').textContent = '';
    try {
        const index = await fetchJSON(new URL('index.json', DATA_URL));
        const topics = index.topics.filter(topic => ENABLED_TOPIC_IDS.has(topic.id));
        $('topic-list').replaceChildren();
        for (const topic of topics) {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'topic-choice';
            button.setAttribute('aria-pressed', 'false');
            button.setAttribute('aria-controls', 'questions-view');
            const name = document.createElement('strong');
            name.textContent = topic.name;
            const count = document.createElement('small');
            count.textContent = `${topic.question_count} ${topic.question_count === 1 ? 'question' : 'questions'}`;
            button.append(name, count);
            button.addEventListener('click', () => showTopic(topic, button));
            $('topic-list').append(button);
        }
    } catch {
        $('topic-list').replaceChildren();
        $('app-message').textContent = 'Unable to load topics. ';
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'text-button';
        retry.textContent = 'Retry';
        retry.addEventListener('click', loadTopics);
        $('app-message').append(retry);
    }
}

loadTopics();
