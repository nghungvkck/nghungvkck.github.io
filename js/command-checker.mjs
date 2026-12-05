// Compare a single Docker CLI invocation. Never execute user input.
function tokenize(input) {
    const tokens = [];
    let token = '', quote = null, started = false;
    for (let i = 0; i < input.length; i++) {
        const char = input[i];
        if (char === '\n' || char === '\r') return null;
        if (quote) {
            if (char === quote) quote = null;
            else if (quote === '"' && (char === '$' || char === '`' || char === '\\')) return null;
            else token += char;
        } else if (char === '"' || char === "'") {
            quote = char;
            started = true;
        } else if (/\s/.test(char)) {
            if (started) tokens.push(token);
            token = '';
            started = false;
        } else {
            if (/[;&|<>$`\\*?()[\]{}#]/.test(char)) return null;
            token += char;
            started = true;
        }
    }
    if (quote) return null;
    if (started) tokens.push(token);
    return tokens;
}

function signature(input, exercise) {
    const tokens = tokenize(input);
    if (!tokens) return null;
    const prefix = exercise.commands.find(command => command.every((token, i) => tokens[i] === token));
    if (!prefix) return null;
    const options = [];
    let i = prefix.length;
    const definitions = exercise.options || [];
    const addOption = (name, inlineValue) => {
        const definition = definitions.find(option => option.names.includes(name));
        if (!definition) return false;
        let value = null;
        if (definition.value) {
            value = inlineValue ?? tokens[++i];
            if (value === undefined || value === '') return false;
        } else if (inlineValue !== undefined) return false;
        options.push([definition.names[0], value]);
        return true;
    };
    for (; i < tokens.length && tokens[i].startsWith('-'); i++) {
        const token = tokens[i];
        if (token === '--') { i++; break; }
        if (token.startsWith('--')) {
            const separator = token.indexOf('=');
            if (!addOption(separator < 0 ? token : token.slice(0, separator), separator < 0 ? undefined : token.slice(separator + 1))) return null;
        } else {
            for (let j = 1; j < token.length; j++) {
                const name = `-${token[j]}`;
                const definition = definitions.find(option => option.names.includes(name));
                if (!definition) return null;
                if (!addOption(name, definition.value && j + 1 < token.length ? token.slice(j + 1) : undefined)) return null;
                if (definition.value) break;
            }
            if (token === '-') return null;
        }
    }
    return JSON.stringify({ options: options.sort((a, b) => JSON.stringify(a).localeCompare(JSON.stringify(b))), args: tokens.slice(i) });
}

export function checkCommand(input, exercise) {
    const actual = signature(input.trim(), exercise);
    return actual !== null && exercise.answers.some(answer => actual === signature(answer, exercise));
}
