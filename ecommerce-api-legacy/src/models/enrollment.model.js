function createEnrollmentModel(db) {
    return {
        exists: async (userId, courseId) => Boolean(
            await db.get('SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?', [userId, courseId])
        ),

        async create(userId, courseId) {
            const result = await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
            return result.lastID;
        },
    };
}

module.exports = { createEnrollmentModel };
