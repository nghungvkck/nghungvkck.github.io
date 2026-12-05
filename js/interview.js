import { QUIZ_LENGTH, buildTopicBank, uniqueQuestions, createQuiz, gradeQuiz, isCorrect } from './interview-core.mjs';

const $ = id => document.getElementById(id);
const DATA_URL = new URL('../interview/data/questions/', import.meta.url);
const STORAGE_KEY = 'nghung-interview-v1';
const banks = new Map();
let topics = [], loaded = false, state = null, saved = readSaved();

function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

function readSaved() {
    try {
        const value = JSON.parse(localStorage.getItem(STORAGE_KEY));
        if (!value || value.version !== 1 || value.questions?.length !== QUIZ_LENGTH ||
            new Set(value.questions.map(q => q.id)).size !== QUIZ_LENGTH ||
            !Array.isArray(value.topics) || !value.answers || typeof value.answers !== 'object' ||
            !Number.isInteger(value.position) || value.position < 0 || value.position >= QUIZ_LENGTH) return null;
        for (const q of value.questions) {
            if (typeof q.question !== 'string' || typeof q.topicName !== 'string' ||
                !q.sourcePath?.startsWith('interview/sources/') || q.sourcePath.includes('..') ||
                !Array.isArray(q.options) || q.options.length < 2 || !q.options.some(o => o.correct) ||
                !q.options.every(o => typeof o.text === 'string' && typeof o.correct === 'boolean' && typeof o.id === 'string')) return null;
            const selections = value.answers[q.id] || [];
            if (!Array.isArray(selections) || new Set(selections).size !== selections.length ||
                selections.some(id => !q.options.some(o => o.id === id))) return null;
        }
        if (value.finished && !value.questions.every(q => value.answers[q.id]?.length)) return null;
        return value;
    } catch { return null; }
}

function save() {
    saved = state;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
    catch { message('Trình duyệt không lưu được tiến độ. Bạn vẫn có thể tiếp tục bài trong tab này.'); }
}

function clearSaved() {
    saved = null;
    try { localStorage.removeItem(STORAGE_KEY); } catch { /* Storage may be unavailable. */ }
    updateResume();
}

function updateResume() {
    $('resume-panel').hidden = !saved;
    $('resume-button').textContent = saved?.finished ? 'Xem kết quả đã lưu' : 'Tiếp tục bài đã lưu';
}

function message(text = '') { $('app-message').textContent = text; }

function view(name) {
    for (const section of ['setup', 'quiz', 'results']) $(section + '-view').hidden = section !== name;
    message();
}

function selection() {
    return [...document.querySelectorAll('#topic-list input:checked')].map(input => input.value);
}

function updateSelection() {
    const selected = selection();
    const count = uniqueQuestions(selected.map(id => banks.get(id) || [])).length;
    $('selected-count').textContent = selected.length;
    $('available-count').textContent = count;
    $('start-button').disabled = !loaded || count < QUIZ_LENGTH;
    $('selection-help').textContent = !selected.length ? 'Chọn chủ đề để bắt đầu.' :
        count < QUIZ_LENGTH ? `Có ${count} câu phù hợp. Cần ít nhất 30 câu; hãy chọn thêm chủ đề.` :
        `Đề sẽ lấy 30 câu ngẫu nhiên từ ${selected.length} chủ đề đã chọn, phân bổ giữa các nguồn.`;
}

async function fetchJSON(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Không tải được dữ liệu (${response.status}).`);
    return response.json();
}

async function loadBank() {
    loaded = false;
    $('start-button').disabled = true;
    $('select-all').disabled = true;
    $('clear-all').disabled = true;
    try {
        const index = await fetchJSON(new URL('index.json', DATA_URL));
        const documents = await Promise.all(index.topics.map(t => fetchJSON(new URL(t.file, DATA_URL))));
        topics = index.topics;
        banks.clear();
        documents.forEach(doc => banks.set(doc.topic.id, buildTopicBank(doc)));
        $('topic-list').replaceChildren();
        for (const topic of topics) {
            const count = banks.get(topic.id).length;
            const label = element('label', 'topic-choice');
            const input = document.createElement('input');
            input.type = 'checkbox'; input.value = topic.id; input.name = 'topic';
            input.disabled = !count;
            input.addEventListener('change', updateSelection);
            const content = element('span');
            content.append(element('strong', '', topic.name), element('small', '', `${count} câu phù hợp · ${topic.question_count} câu trong nguồn`));
            label.append(input, content);
            $('topic-list').append(label);
        }
        loaded = true;
        $('select-all').disabled = false;
        $('clear-all').disabled = false;
        $('retry-button').disabled = false;
        updateSelection();
        message();
    } catch (error) {
        message('Chưa tải được ngân hàng câu hỏi. Kiểm tra kết nối và thử lại. Nếu mở file trực tiếp, hãy chạy blog qua máy chủ HTTP hoặc GitHub Pages. ');
        const retry = element('button', 'text-button', 'Tải lại dữ liệu');
        retry.addEventListener('click', loadBank);
        $('app-message').append(retry);
        $('retry-button').disabled = true;
    }
}

function start(ids) {
    try {
        const questions = createQuiz(ids.map(id => banks.get(id) || []));
        state = { version: 1, questions, topics: ids, answers: {}, position: 0, finished: false };
        save();
        $('only-wrong').checked = false;
        view('quiz'); renderQuestion(true);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (error) { message(error.message); }
}

function sourceURL(question, answer = false) {
    const url = new URL('../' + question.sourcePath, import.meta.url);
    url.hash = 'page=' + (answer ? question.answerPage : question.page);
    return url.href;
}

function renderProgress() {
    const answered = state.questions.filter(q => state.answers[q.id]?.length).length;
    $('answered-count').textContent = `${answered} / 30 câu đã trả lời`;
    $('quiz-progress-fill').style.width = `${answered / QUIZ_LENGTH * 100}%`;
    document.querySelector('.quiz-progress').setAttribute('aria-valuenow', answered);
    $('submit-button').disabled = answered !== QUIZ_LENGTH;
    $('submit-help').textContent = answered < QUIZ_LENGTH ? `Còn ${QUIZ_LENGTH - answered} câu chưa trả lời.` : 'Đã trả lời đủ 30 câu. Bạn có thể kiểm tra lại trước khi nộp.';
    $('question-grid').replaceChildren();
    state.questions.forEach((q, index) => {
        const done = Boolean(state.answers[q.id]?.length);
        const button = element('button', done ? 'answered' : '', index + 1);
        button.type = 'button';
        button.setAttribute('aria-label', `Câu ${index + 1}, ${done ? 'đã trả lời' : 'chưa trả lời'}`);
        if (state.position === index) button.setAttribute('aria-current', 'step');
        button.addEventListener('click', () => { state.position = index; save(); renderQuestion(true); });
        $('question-grid').append(button);
    });
}

function renderQuestion(focus = false) {
    const q = state.questions[state.position];
    const multiple = q.options.filter(o => o.correct).length > 1;
    $('question-number').textContent = `CÂU ${String(state.position + 1).padStart(2, '0')} / 30`;
    $('question-topic').textContent = q.topicName;
    $('question-title').textContent = q.question;
    $('answer-instruction').textContent = multiple ? 'Chọn tất cả đáp án đúng.' : 'Chọn một đáp án đúng nhất.';
    $('question-options').replaceChildren(element('legend', 'sr-only', multiple ? 'Chọn các đáp án đúng' : 'Chọn một đáp án'));
    q.options.forEach((option, index) => {
        const label = element('label', 'answer-option');
        const input = document.createElement('input');
        input.type = multiple ? 'checkbox' : 'radio'; input.name = 'quiz-answer'; input.value = option.id;
        input.checked = Boolean(state.answers[q.id]?.includes(option.id));
        input.addEventListener('change', () => {
            state.answers[q.id] = [...$('question-options').querySelectorAll('input:checked')].map(node => node.value);
            save(); renderProgress();
        });
        label.append(input, element('span', 'option-letter', String.fromCharCode(65 + index)), element('span', 'option-text', option.text));
        $('question-options').append(label);
    });
    $('question-source').href = sourceURL(q);
    $('previous-button').disabled = state.position === 0;
    $('next-button').disabled = state.position === QUIZ_LENGTH - 1;
    renderProgress();
    if (focus) $('question-title').focus({ preventScroll: false });
}

function renderReview() {
    $('answer-review').replaceChildren();
    state.questions.forEach((q, index) => {
        const correct = isCorrect(q, state.answers[q.id]);
        if ($('only-wrong').checked && correct) return;
        const details = element('details', 'review-item');
        const summary = element('summary');
        summary.append(element('span', '', `Câu ${index + 1} · ${correct ? 'Đúng' : 'Sai'} · ${q.topicName}`), document.createElement('br'), document.createTextNode(q.question));
        const body = element('div', 'review-body');
        body.append(element('span', 'review-label', 'BẠN ĐÃ CHỌN'),
            element('p', '', q.options.filter(o => state.answers[q.id]?.includes(o.id)).map(o => o.text).join('\n\n')),
            element('span', 'review-label', 'ĐÁP ÁN ĐÚNG THEO TÀI LIỆU'),
            element('p', '', q.options.filter(o => o.correct).map(o => o.text).join('\n\n')));
        if (!q.generated) body.append(element('span', 'review-label', 'ĐÁP ÁN NGUỒN'), element('p', '', q.answer));
        if (q.explanation) body.append(element('span', 'review-label', 'GIẢI THÍCH'), element('p', '', q.explanation));
        const link = element('a', 'source-link', 'Đối chiếu đáp án trong PDF');
        link.href = sourceURL(q, true); link.target = '_blank'; link.rel = 'noopener noreferrer';
        body.append(link); details.append(summary, body); $('answer-review').append(details);
    });
    if (!$('answer-review').children.length) $('answer-review').append(element('p', 'muted', 'Bạn không có câu sai trong bài này.'));
}

function showResults() {
    const result = gradeQuiz(state.questions, state.answers);
    view('results');
    $('result-score').textContent = result.score;
    $('result-message').textContent = `Bạn trả lời đúng ${result.correct}/30 câu (${result.percent}%). Xem lại đáp án để tiếp tục ôn tập.`;
    $('result-stats').replaceChildren();
    const groups = new Map();
    for (const q of state.questions) {
        const group = groups.get(q.topicName) || { total: 0, correct: 0 };
        group.total++; if (isCorrect(q, state.answers[q.id])) group.correct++;
        groups.set(q.topicName, group);
    }
    for (const [name, group] of groups) {
        const item = element('span'); item.append(document.createTextNode(`${name}: `), element('strong', '', `${group.correct}/${group.total}`));
        $('result-stats').append(item);
    }
    renderReview();
    $('results-title').focus();
}

$('select-all').addEventListener('click', () => {
    document.querySelectorAll('#topic-list input:not(:disabled)').forEach(input => { input.checked = true; }); updateSelection();
});
$('clear-all').addEventListener('click', () => {
    document.querySelectorAll('#topic-list input').forEach(input => { input.checked = false; }); updateSelection();
});
$('start-button').addEventListener('click', () => { if (loaded) start(selection()); });
$('previous-button').addEventListener('click', () => {
    if (state.position > 0) { state.position--; save(); renderQuestion(true); }
});
$('next-button').addEventListener('click', () => {
    if (state.position < QUIZ_LENGTH - 1) { state.position++; save(); renderQuestion(true); }
});
$('submit-button').addEventListener('click', () => {
    if (!state.questions.every(q => state.answers[q.id]?.length)) return;
    state.finished = true; save(); showResults();
});
$('exit-button').addEventListener('click', () => { view('setup'); updateResume(); });
$('resume-button').addEventListener('click', () => {
    if (!saved) return;
    state = saved;
    if (state.finished) showResults(); else { view('quiz'); renderQuestion(true); }
});
$('discard-button').addEventListener('click', clearSaved);
$('new-topics-button').addEventListener('click', () => { view('setup'); updateResume(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
$('retry-button').addEventListener('click', () => { if (loaded) start(state.topics); });
$('only-wrong').addEventListener('change', renderReview);
updateResume();
loadBank();
