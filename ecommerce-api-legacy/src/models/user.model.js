function createUserModel(db) {
    return {
        findByEmail: (email) => db.get('SELECT * FROM users WHERE email = ?', [email]),
        findById: (id) => db.get('SELECT * FROM users WHERE id = ?', [id]),

        async create({ name, email, passwordHash, role = 'user' }) {
            const result = await db.run(
                'INSERT INTO users (name, email, pass, role) VALUES (?, ?, ?, ?)',
                [name, email, passwordHash, role]
            );
            return result.lastID;
        },

        // Removes the user together with their enrollments and payments. Call inside a transaction.
        async removeWithDependents(id) {
            await db.run(
                'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
                [id]
            );
            await db.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
            await db.run('DELETE FROM users WHERE id = ?', [id]);
        },
    };
}

module.exports = { createUserModel };
