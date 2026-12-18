function createCourseModel(db) {
    return {
        findActiveById: (id) => db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]),

        // One row per (course, enrollment); courses without enrollments appear once with null enrollment fields.
        listWithEnrollments: () => db.all(
            `SELECT c.id AS course_id, c.title, e.id AS enrollment_id,
                    u.name AS user_name, p.amount, p.status
               FROM courses c
               LEFT JOIN enrollments e ON e.course_id = c.id
               LEFT JOIN users u ON u.id = e.user_id
               LEFT JOIN payments p ON p.enrollment_id = e.id
              ORDER BY c.id, e.id`
        ),
    };
}

module.exports = { createCourseModel };
