const { BadRequestError, NotFoundError } = require('../middlewares/errors');

function createUserController({ db, users }) {
    return {
        async remove(req, res) {
            const id = Number(req.params.id);
            if (!Number.isInteger(id)) throw new BadRequestError('Id inválido');

            await db.transaction(async () => {
                if (!(await users.findById(id))) throw new NotFoundError('Usuário não encontrado');
                await users.removeWithDependents(id);
            });
            res.send('Usuário deletado, com suas matrículas e pagamentos.');
        },
    };
}

module.exports = { createUserController };
