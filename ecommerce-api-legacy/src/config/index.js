const crypto = require('crypto');
const logger = require('./logger');

const authSecret = process.env.AUTH_SECRET || crypto.randomBytes(32).toString('hex');
if (!process.env.AUTH_SECRET) {
    logger.warn('AUTH_SECRET não definido: usando um segredo aleatório (os tokens deixam de valer ao reiniciar)');
}

module.exports = {
    port: Number(process.env.PORT) || 3000,
    authSecret,
    tokenTtlSeconds: Number(process.env.TOKEN_TTL_SECONDS) || 3600,
    seedAdminPassword: process.env.SEED_ADMIN_PASSWORD || '123',
};
