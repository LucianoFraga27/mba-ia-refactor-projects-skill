async function createSchema(db) {
    await db.run('PRAGMA foreign_keys = ON');
    await db.run(`CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT NOT NULL UNIQUE,
        pass TEXT,
        role TEXT NOT NULL DEFAULT 'user'
    )`);
    await db.run('CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
    await db.run(`CREATE TABLE enrollments (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id),
        course_id INTEGER NOT NULL REFERENCES courses(id),
        UNIQUE (user_id, course_id)
    )`);
    await db.run(`CREATE TABLE payments (
        id INTEGER PRIMARY KEY,
        enrollment_id INTEGER NOT NULL REFERENCES enrollments(id),
        amount REAL,
        status TEXT
    )`);
    await db.run('CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
}

async function seed(db, passwordService, adminPassword) {
    const hash = await passwordService.hash(adminPassword);
    await db.run(
        "INSERT INTO users (name, email, pass, role) VALUES ('Leonan', 'leonan@fullcycle.com.br', ?, 'admin')",
        [hash]
    );
    await db.run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
}

module.exports = { createSchema, seed };
