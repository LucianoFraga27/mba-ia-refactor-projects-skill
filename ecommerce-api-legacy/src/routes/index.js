const express = require('express');
const { asyncHandler } = require('../middlewares/errors');

function createRoutes({ controllers, auth }) {
    const router = express.Router();

    router.post('/api/auth/login', asyncHandler(controllers.auth.login));
    router.post('/api/checkout', asyncHandler(controllers.checkout.checkout));
    router.get(
        '/api/admin/financial-report',
        auth.authenticate,
        auth.requireAdmin,
        asyncHandler(controllers.report.financialReport)
    );
    router.delete(
        '/api/users/:id',
        auth.authenticate,
        auth.requireAdmin,
        asyncHandler(controllers.user.remove)
    );

    return router;
}

module.exports = { createRoutes };
