// Presentation only: keep canonical prompts and numeric grading keys untouched.
// Build DOM nodes rather than interpreting authored text as HTML or executable math.
const matrix = /^\[\[([^\[\]]+(?:\]\s*,\s*\[[^\[\]]+)*)\]\]/;

function normalizeNotation(text) {
    return text
        .replace(/\b([xXyYzZ])bar(\d*)/g, (_, symbol, index) => `bar(${symbol})${index ? `_${index}` : ''}`)
        .replace(/\b([xy])hat\b/g, 'hat($1)')
        .replace(/\bx1_k\b/g, 'x_(k,1)')
        .replace(/\bR13\b/g, 'R_(1,3)')
        .replace(/\bdx1\b/g, 'd x_1')
        .replace(/(?<![\p{L}\p{N}])([xyzdwXYEβμnhεSRMV])(\d+|i|n|t)(?![\p{L}\p{N}])/gu, '$1_$2')
        .replace(/sup_H0/g, 'sup_(H_0)')
        .replace(/sup_θ>0/g, 'sup_(θ>0)')
        .replace(/\bH0\b/g, 'H_0')
        .replace(/\bR\^([234])/g, 'ℝ^$1')
        .replace(/Σ(?=_|\()/g, '∑')
        .replace(/\|\|/g, '‖');
}

function scriptToken(text) {
    if (text[0] === '(') {
        let depth = 0;
        for (let i = 0; i < text.length; i++) {
            if (text[i] === '(') depth++;
            if (text[i] === ')' && --depth === 0) {
                return { value: text.slice(1, i), length: i + 1 };
            }
        }
        return null;
    }
    const match = /^(?:[+-]?\d+|∞|T|\+|[\p{L}]+(?:\d+)?)/u.exec(text);
    return match && { value: match[0], length: match[0].length };
}

function appendNotation(parent, text, doc) {
    let plain = '';
    const flush = () => {
        if (plain) parent.append(plain);
        plain = '';
    };
    for (let i = 0; i < text.length;) {
        const tail = text.slice(i);
        const rows = matrix.exec(tail);
        if (rows) {
            flush();
            const values = rows[1].split(/\]\s*,\s*\[/).map(row => row.split(',').map(value => value.trim()));
            const element = doc.createElement('span');
            element.className = 'math-matrix';
            element.style.gridTemplateColumns = `repeat(${values[0].length}, max-content)`;
            element.setAttribute('role', 'math');
            element.setAttribute('aria-label', `${values.length} by ${values[0].length} matrix: ${values.map(row => row.join(', ')).join('; ')}`);
            for (const row of values) {
                for (const value of row) {
                    const cell = doc.createElement('span');
                    cell.className = 'math-matrix-cell';
                    cell.setAttribute('aria-hidden', 'true');
                    appendNotation(cell, value, doc);
                    element.append(cell);
                }
            }
            parent.append(element);
            i += rows[0].length;
            continue;
        }
        const decorated = /^(bar|hat)\(([xXyYzZ])\)/.exec(tail);
        if (decorated) {
            flush();
            const symbol = doc.createElement('span');
            symbol.className = decorated[1] === 'bar' ? 'math-overbar' : 'math-hat';
            symbol.textContent = decorated[2];
            symbol.setAttribute('aria-label', `${decorated[2]} ${decorated[1]}`);
            parent.append(symbol);
            i += decorated[0].length;
            continue;
        }
        if (text[i] === '^' || text[i] === '_') {
            const token = scriptToken(text.slice(i + 1));
            if (token) {
                flush();
                const script = doc.createElement(text[i] === '^' ? 'sup' : 'sub');
                appendNotation(script, token.value, doc);
                parent.append(script);
                i += token.length + 1;
                continue;
            }
        }
        plain += text[i++];
    }
    flush();
}

export function renderMathPrompt(element, source, doc = document) {
    element.replaceChildren();
    element.className = 'math-prompt';
    appendNotation(element, normalizeNotation(source), doc);
}
