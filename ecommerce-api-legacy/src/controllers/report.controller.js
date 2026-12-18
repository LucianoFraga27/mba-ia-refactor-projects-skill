function buildFinancialReport(rows) {
    const report = [];
    const byCourse = new Map();

    for (const row of rows) {
        if (!byCourse.has(row.course_id)) {
            const entry = { course: row.title, revenue: 0, students: [] };
            byCourse.set(row.course_id, entry);
            report.push(entry);
        }
        if (row.enrollment_id === null) continue;

        const entry = byCourse.get(row.course_id);
        if (row.status === 'PAID') entry.revenue += row.amount;
        entry.students.push({
            student: row.user_name || 'Unknown',
            paid: row.amount || 0,
        });
    }
    return report;
}

function createReportController({ courses }) {
    return {
        async financialReport(req, res) {
            res.json(buildFinancialReport(await courses.listWithEnrollments()));
        },
    };
}

module.exports = { createReportController };
