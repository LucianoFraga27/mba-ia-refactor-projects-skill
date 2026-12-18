const express = require('express');
const config = require('./config');
const { createDatabase } = require('./database/connection');
const { createSchema, seed } = require('./database/schema');
const passwordService = require('./services/password.service');
const paymentService = require('./services/payment.service');
const { createTokenService } = require('./services/token.service');
const { createUserModel } = require('./models/user.model');
const { createCourseModel } = require('./models/course.model');
const { createEnrollmentModel } = require('./models/enrollment.model');
const { createPaymentModel } = require('./models/payment.model');
const { createAuditLogModel } = require('./models/audit-log.model');
const { createAuthController } = require('./controllers/auth.controller');
const { createCheckoutController } = require('./controllers/checkout.controller');
const { createReportController } = require('./controllers/report.controller');
const { createUserController } = require('./controllers/user.controller');
const { createAuth } = require('./middlewares/auth');
const { errorHandler } = require('./middlewares/errors');
const { createRoutes } = require('./routes');

async function createApp() {
    const db = createDatabase();
    await createSchema(db);
    await seed(db, passwordService, config.seedAdminPassword);

    const tokenService = createTokenService({ secret: config.authSecret, ttlSeconds: config.tokenTtlSeconds });
    const models = {
        users: createUserModel(db),
        courses: createCourseModel(db),
        enrollments: createEnrollmentModel(db),
        payments: createPaymentModel(db),
        auditLogs: createAuditLogModel(db),
    };
    const deps = { db, ...models, passwordService, paymentService, tokenService };
    const controllers = {
        auth: createAuthController(deps),
        checkout: createCheckoutController(deps),
        report: createReportController(deps),
        user: createUserController(deps),
    };

    const app = express();
    app.use(express.json());
    app.use(createRoutes({ controllers, auth: createAuth(tokenService) }));
    app.use(errorHandler);
    return app;
}

module.exports = { createApp };
