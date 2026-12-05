import Prism from './vendor/prism-python.mjs';

const LANGUAGES = { dockerfile: 'docker', yaml: 'yaml', sh: 'bash', python: 'python' };

export function highlightCode(element, source, language) {
    const grammar = Prism.languages[LANGUAGES[language]];
    element.replaceChildren();
    if (!grammar) {
        element.textContent = source;
        return;
    }
    // Build text nodes and spans, so code is always displayed as text.
    function appendToken(parent, token) {
        if (typeof token === 'string') {
            parent.append(token);
        } else if (Array.isArray(token)) {
            token.forEach(child => appendToken(parent, child));
        } else {
            const span = document.createElement('span');
            span.className = ['token', token.type, ...[token.alias || []].flat()].join(' ');
            appendToken(span, token.content);
            parent.append(span);
        }
    }
    appendToken(element, Prism.tokenize(source, grammar));
}
