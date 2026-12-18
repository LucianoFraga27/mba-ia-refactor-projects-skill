const log = (level, message, meta) => {
    const line = `${new Date().toISOString()} [${level}] ${message}`;
    const out = level === 'ERROR' ? console.error : console.log;
    if (meta) out(line, JSON.stringify(meta));
    else out(line);
};

module.exports = {
    info: (message, meta) => log('INFO', message, meta),
    warn: (message, meta) => log('WARN', message, meta),
    error: (message, meta) => log('ERROR', message, meta),
};
