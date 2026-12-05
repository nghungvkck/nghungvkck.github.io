const $ = id => document.getElementById(id);
const DATA_URL = new URL('../interview/data/questions/', import.meta.url);
// Temporary scope: add topic IDs here when reconnecting other sources.
const ENABLED_TOPIC_IDS = new Set(['docker']);
let activeTopic = null;

async function fetchJSON(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Không tải được dữ liệu (${response.status}).`);
    return response.json();
}

async function showTopic(topic, button) {
    activeTopic = topic.id;
    document.querySelectorAll('#topic-list button').forEach(node => {
        node.setAttribute('aria-pressed', String(node === button));
    });
    $('questions-view').hidden = true;
    $('question-list').replaceChildren();
    $('app-message').textContent = 'Đang tải câu hỏi…';
    try {
        const doc = await fetchJSON(new URL(topic.file, DATA_URL));
        if (activeTopic !== topic.id) return;
        $('questions-title').textContent = topic.name;
        $('question-count').textContent = `${doc.questions.length} câu hỏi`;
        const items = doc.questions.map(question => {
            const item = document.createElement('li');
            item.textContent = question.question;
            return item;
        });
        $('question-list').replaceChildren(...items);
        $('questions-view').hidden = false;
        $('app-message').textContent = items.length ? '' : 'Chủ đề này chưa có câu hỏi.';
        $('questions-title').focus({ preventScroll: true });
    } catch {
        if (activeTopic !== topic.id) return;
        $('app-message').textContent = 'Không tải được câu hỏi. Bấm lại chủ đề để thử lại.';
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
            count.textContent = `${topic.question_count} câu hỏi`;
            button.append(name, count);
            button.addEventListener('click', () => showTopic(topic, button));
            $('topic-list').append(button);
        }
    } catch {
        $('topic-list').replaceChildren();
        $('app-message').textContent = 'Không tải được danh sách chủ đề. ';
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'text-button';
        retry.textContent = 'Thử lại';
        retry.addEventListener('click', loadTopics);
        $('app-message').append(retry);
    }
}

loadTopics();
