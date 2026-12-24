const { DatabaseSync } = require('node:sqlite');

function openDatabase(location) {
  const db = new DatabaseSync(location);
  db.exec(`
    PRAGMA foreign_keys = ON;
    CREATE TABLE users (
      id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE COLLATE NOCASE, pass TEXT
    );
    CREATE TABLE courses (
      id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL NOT NULL, active INTEGER NOT NULL
    );
    CREATE TABLE enrollments (
      id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      course_id INTEGER NOT NULL REFERENCES courses(id)
    );
    CREATE TABLE payments (
      id INTEGER PRIMARY KEY,
      enrollment_id INTEGER UNIQUE NOT NULL REFERENCES enrollments(id) ON DELETE CASCADE,
      amount REAL NOT NULL, status TEXT NOT NULL
    );
    CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    INSERT INTO users (name, email) VALUES ('Leonan', 'leonan@fullcycle.com.br');
    INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997, 1), ('Docker', 497, 1);
    INSERT INTO enrollments (user_id, course_id) VALUES (1, 1);
    INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997, 'PAID');
  `);
  return db;
}

module.exports = { openDatabase };
