export const QUIZ_LENGTH = 30;

export function shuffled(items, random = Math.random) {
    const result = [...items];
    for (let i = result.length - 1; i > 0; i--) {
        const j = Math.floor(random() * (i + 1));
        [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
}

const normalized = value => String(value || '').normalize('NFKC').replace(/\s+/g, ' ').trim().toLowerCase();
const usable = q => q.question?.trim() && q.answer?.trim() &&
    !['missing', 'incomplete'].includes(q.answer_status);

// Source wording is preserved. Distractors are answers to other questions in
// the same topic; they are practice choices, not newly authored explanations.
export function buildTopicBank(document, random = Math.random) {
    const questions = document.questions.filter(usable);
    const topic = document.topic;
    return questions.flatMap(q => {
        let options;
        if (q.choices?.length) {
            if (!q.choices.every(c => typeof c.is_correct === 'boolean' || c.is_correct === 0 || c.is_correct === 1) ||
                !q.choices.some(c => c.is_correct)) return [];
            options = q.choices.map(c => ({ text: c.text, correct: Boolean(c.is_correct) }));
        } else if (/^(yes|no|true|false)[.!]?$/i.test(q.answer.trim())) {
            const key = q.answer.trim().replace(/[.!]$/, '').toLowerCase();
            const pair = ['yes', 'no'].includes(key) ? ['Yes', 'No'] : ['True', 'False'];
            options = pair.map(text => ({ text, correct: text.toLowerCase() === key }));
        } else {
            const seen = new Set([normalized(q.answer)]);
            // Prefer similarly sized answers, while keeping all distractors in-topic.
            const candidates = shuffled(questions.filter(other => other.id !== q.id &&
                normalized(other.question) !== normalized(q.question) && !other.choices?.length), random)
                .sort((a, b) => Math.abs(Math.log((a.answer.length + 1) / (q.answer.length + 1))) -
                    Math.abs(Math.log((b.answer.length + 1) / (q.answer.length + 1))));
            const distractors = [];
            for (const candidate of candidates) {
                const key = normalized(candidate.answer);
                if (!key || seen.has(key)) continue;
                seen.add(key);
                distractors.push({ text: candidate.answer, correct: false });
                if (distractors.length === 3) break;
            }
            if (distractors.length < 3) return [];
            options = [{ text: q.answer, correct: true }, ...distractors];
        }
        return [{
            id: q.id, fingerprint: normalized(q.question), question: q.question,
            topicId: topic.id, topicName: topic.name,
            options: shuffled(options, random).map((option, index) => ({ ...option, id: String(index) })),
            answer: q.answer, explanation: q.explanation || '',
            sourcePath: document.source.path, page: q.page_start,
            answerPage: q.answer_page_start || q.page_start,
            generated: !q.choices?.length
        }];
    });
}

export function uniqueQuestions(banks) {
    const seen = new Set();
    return banks.flat().filter(q => {
        if (seen.has(q.fingerprint)) return false;
        seen.add(q.fingerprint);
        return true;
    });
}

export function createQuiz(banks, random = Math.random) {
    if (uniqueQuestions(banks).length < QUIZ_LENGTH) {
        throw new Error('Chưa đủ 30 câu phù hợp. Hãy chọn thêm chủ đề.');
    }
    // Rotate across topics, so a large source cannot crowd out smaller selections.
    const buckets = shuffled(banks.map(bank => shuffled(bank, random)), random);
    const selected = [], seen = new Set();
    while (selected.length < QUIZ_LENGTH) {
        for (const bucket of buckets) {
            let question;
            while (bucket.length) {
                const candidate = bucket.pop();
                if (!seen.has(candidate.fingerprint)) { question = candidate; break; }
            }
            if (question) {
                seen.add(question.fingerprint);
                selected.push(question);
            }
            if (selected.length === QUIZ_LENGTH) break;
        }
    }
    return shuffled(selected, random);
}

export function isCorrect(question, selected = []) {
    const correct = question.options.filter(o => o.correct).map(o => o.id);
    return selected.length === correct.length && correct.every(id => selected.includes(id));
}

export function gradeQuiz(questions, answers) {
    const correct = questions.filter(q => isCorrect(q, answers[q.id])).length;
    return { correct, total: questions.length, score: (correct / questions.length * 10).toFixed(2),
        percent: Math.round(correct / questions.length * 100) };
}
