const { BadRequestError, UnauthorizedError } = require('../middlewares/errors');

function createAuthController({ users, passwordService, tokenService }) {
    return {
        async login(req, res) {
            const { email, password } = req.body || {};
            if (typeof email !== 'string' || typeof password !== 'string') throw new BadRequestError('Bad Request');

            const user = await users.findByEmail(email);
            const passwordOk = user && await passwordService.verify(password, user.pass);
            if (!passwordOk) throw new UnauthorizedError('Credenciais inválidas');

            res.json({ token: tokenService.issue(user) });
        },
    };
}

module.exports = { createAuthController };
