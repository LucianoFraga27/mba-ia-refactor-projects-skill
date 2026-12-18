const { UnauthorizedError, ForbiddenError } = require('./errors');

function createAuth(tokenService) {
    function authenticate(req, res, next) {
        const [scheme, token] = String(req.headers.authorization || '').split(' ');
        const payload = scheme === 'Bearer' ? tokenService.verify(token) : null;
        if (!payload) return next(new UnauthorizedError('Token ausente ou inválido'));
        req.auth = payload;
        return next();
    }

    function requireAdmin(req, res, next) {
        if (req.auth.role !== 'admin') return next(new ForbiddenError('Acesso restrito a administradores'));
        return next();
    }

    return { authenticate, requireAdmin };
}

module.exports = { createAuth };
