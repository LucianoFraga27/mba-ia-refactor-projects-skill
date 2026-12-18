const logger = require('../config/logger');
const {
    BadRequestError, UnauthorizedError, NotFoundError, ConflictError,
} = require('../middlewares/errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+$/;
const isText = (value) => typeof value === 'string' && value.trim() !== '';

function parseCheckoutBody(body) {
    const { usr, eml, pwd, c_id: courseId, card } = body || {};
    const numericCourseId = Number(courseId);
    const valid = isText(usr) && isText(eml) && EMAIL_PATTERN.test(eml) && isText(card)
        && courseId !== null && courseId !== '' && Number.isInteger(numericCourseId)
        && (pwd === undefined || typeof pwd === 'string');
    if (!valid) throw new BadRequestError('Bad Request');
    return { name: usr, email: eml, password: pwd, courseId: numericCourseId, card };
}

function createCheckoutController({ db, users, courses, enrollments, payments, auditLogs, passwordService, paymentService }) {
    return {
        async checkout(req, res) {
            const { name, email, password, courseId, card } = parseCheckoutBody(req.body);

            const course = await courses.findActiveById(courseId);
            if (!course) throw new NotFoundError('Curso não encontrado');

            const existing = await users.findByEmail(email);
            if (existing) {
                const passwordOk = password !== undefined && await passwordService.verify(password, existing.pass);
                if (!passwordOk) throw new UnauthorizedError('Credenciais inválidas');
            } else if (!isText(password)) {
                throw new BadRequestError('Bad Request');
            }

            const status = paymentService.authorize(card);
            if (status === 'DENIED') throw new BadRequestError('Pagamento recusado');

            const newPasswordHash = existing ? null : await passwordService.hash(password);

            const { enrollmentId, userId } = await db.transaction(async () => {
                let id = existing && existing.id;
                if (!existing) {
                    if (await users.findByEmail(email)) throw new ConflictError('E-mail já cadastrado');
                    id = await users.create({ name, email, passwordHash: newPasswordHash });
                }
                if (await enrollments.exists(id, courseId)) throw new ConflictError('Usuário já matriculado neste curso');

                const enrollment = await enrollments.create(id, courseId);
                await payments.create(enrollment, course.price, status);
                await auditLogs.record(`Checkout curso ${courseId} por ${id}`);
                return { enrollmentId: enrollment, userId: id };
            });

            logger.info('checkout concluído', { userId, courseId, enrollmentId });
            res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
        },
    };
}

module.exports = { createCheckoutController };
