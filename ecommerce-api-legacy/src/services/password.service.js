const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const KEY_LENGTH = 64;
const SALT_BYTES = 16;

async function hash(password) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const derived = await scrypt(password, salt, KEY_LENGTH);
    return `${salt}:${derived.toString('hex')}`;
}

async function verify(password, stored) {
    const [salt, expected] = String(stored || '').split(':');
    if (!salt || !expected) return false;
    const derived = await scrypt(password, salt, KEY_LENGTH);
    const expectedBuffer = Buffer.from(expected, 'hex');
    return expectedBuffer.length === derived.length && crypto.timingSafeEqual(expectedBuffer, derived);
}

module.exports = { hash, verify };
