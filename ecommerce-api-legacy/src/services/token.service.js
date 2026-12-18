const crypto = require('crypto');

function createTokenService({ secret, ttlSeconds }) {
    const sign = (body) => crypto.createHmac('sha256', secret).update(body).digest('base64url');

    function issue(user) {
        const payload = {
            sub: user.id,
            role: user.role,
            exp: Math.floor(Date.now() / 1000) + ttlSeconds,
        };
        const body = Buffer.from(JSON.stringify(payload)).toString('base64url');
        return `${body}.${sign(body)}`;
    }

    // Returns the payload, or null when the token is malformed, forged or expired.
    function verify(token) {
        const [body, signature] = String(token || '').split('.');
        if (!body || !signature) return null;
        const expected = Buffer.from(sign(body));
        const received = Buffer.from(signature);
        if (expected.length !== received.length || !crypto.timingSafeEqual(expected, received)) return null;
        try {
            const payload = JSON.parse(Buffer.from(body, 'base64url').toString());
            return payload.exp > Math.floor(Date.now() / 1000) ? payload : null;
        } catch (err) {
            return null;
        }
    }

    return { issue, verify };
}

module.exports = { createTokenService };
