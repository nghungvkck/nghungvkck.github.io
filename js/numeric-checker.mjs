// Parse only numeric literals or a single fraction; never evaluate user code.
const literal = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;

export function parseNumericAnswer(value) {
    if (typeof value !== 'string') return null;
    const parts = value.trim().split('/').map(part => part.trim());
    if (parts.length > 2 || parts.some(part => !literal.test(part))) return null;
    const numbers = parts.map(Number);
    if (numbers.some(number => !Number.isFinite(number))) return null;
    if (parts.length === 2 && numbers[1] === 0) return null;
    const result = parts.length === 2 ? numbers[0] / numbers[1] : numbers[0];
    return Number.isFinite(result) ? result : null;
}

export function checkNumericAnswer(value, question) {
    const actual = parseNumericAnswer(value);
    const expected = question.answer;
    const tolerance = question.absolute_tolerance;
    return actual !== null && typeof expected === 'number' && Number.isFinite(expected)
        && typeof tolerance === 'number' && Number.isFinite(tolerance) && tolerance >= 0
        && Math.abs(actual - expected) <= tolerance;
}
