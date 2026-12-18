const config = require('./config');
const logger = require('./config/logger');
const { createApp } = require('./createApp');

createApp()
    .then((app) => app.listen(config.port, () => {
        logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
    }))
    .catch((err) => {
        logger.error('falha ao iniciar', { message: err.message });
        process.exit(1);
    });
