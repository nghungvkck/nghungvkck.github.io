import { checkCommand } from './command-checker.mjs?v=20261205-1';

const $ = id => document.getElementById(id);
const DATA_URL = new URL('../interview/data/questions/', import.meta.url);
// Temporary scope: add topic IDs here when reconnecting other sources.
const ENABLED_TOPIC_IDS = new Set(['docker']);
let activeTopic = null;

function createCommandQuestion(question) {
    const item = document.createElement('li');
    const prompt = document.createElement('label');
    const input = document.createElement('input');
    const form = document.createElement('form');
    const button = document.createElement('button');
    const feedback = document.createElement('p');
    prompt.textContent = question.question;
    prompt.htmlFor = question.id;
    input.id = question.id;
    input.type = 'text';
    input.placeholder = 'docker …';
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
    form.className = 'command-form';
    form.append(input, button);
    form.addEventListener('submit', event => {
        event.preventDefault();
        const correct = checkCommand(input.value, question);
        feedback.textContent = correct ? 'Correct.' : 'Incorrect. Try again.';
        feedback.dataset.result = correct ? 'correct' : 'incorrect';
        input.setAttribute('aria-invalid', String(!correct));
    });
    input.addEventListener('input', () => {
        feedback.textContent = '';
        delete feedback.dataset.result;
        input.removeAttribute('aria-invalid');
    });
    item.append(prompt, form, feedback);
    return item;
}

async function fetchJSON(url) {
    const response = await fetch(url);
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
            if (question.kind === 'command') return createCommandQuestion(question);
            const item = document.createElement('li');
            item.textContent = question.question;
            return item;
        });
        $('question-list').replaceChildren(...items);
        $('questions-view').hidden = false;
        $('app-message').textContent = items.length ? '' : 'No questions yet.';
        $('questions-title').focus({ preventScroll: true });
    } catch {
        if (activeTopic !== topic.id) return;
        $('app-message').textContent = 'Unable to load questions. Select the topic to retry.';
    }
}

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
