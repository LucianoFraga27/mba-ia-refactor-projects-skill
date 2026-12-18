const logger = require('../config/logger');

class AppError extends Error {
    constructor(message, status = 400) {
        super(message);
        this.status = status;
    }
}
class BadRequestError extends AppError { constructor(m) { super(m, 400); } }
class UnauthorizedError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }
class ConflictError extends AppError { constructor(m) { super(m, 409); } }

const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

// eslint-disable-next-line no-unused-vars
function errorHandler(err, req, res, next) {
    if (err instanceof AppError) return res.status(err.status).json({ error: err.message });
    if (err instanceof SyntaxError && err.status === 400) return res.status(400).json({ error: 'JSON inválido' });
    logger.error('erro não tratado', { message: err.message });
    return res.status(500).json({ error: 'Erro interno' });
}

module.exports = {
    AppError, BadRequestError, UnauthorizedError, ForbiddenError, NotFoundError, ConflictError,
    asyncHandler, errorHandler,
};
