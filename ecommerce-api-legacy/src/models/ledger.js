function makeLedger(db) {
  const course = db.prepare('SELECT id, price FROM courses WHERE id = ? AND active = 1');
  const findUser = db.prepare('SELECT id FROM users WHERE email = ?');
  const addUser = db.prepare('INSERT INTO users(name,email,pass) VALUES(?,?,?)');
  const enroll = db.prepare('INSERT INTO enrollments(user_id,course_id) VALUES(?,?)');
  const pay = db.prepare('INSERT INTO payments(enrollment_id,amount,status) VALUES(?,?,?)');
  const audit = db.prepare('INSERT INTO audit_logs(action) VALUES(?)');
  const remove = db.prepare('DELETE FROM users WHERE id = ?');
  const report = db.prepare(`
    SELECT c.id, c.title, e.id AS enrollment, u.name, p.amount, p.status
      FROM courses c
      LEFT JOIN enrollments e ON e.course_id = c.id
      LEFT JOIN users u ON u.id = e.user_id
      LEFT JOIN payments p ON p.enrollment_id = e.id
     ORDER BY c.id, e.id
  `);

  return {
    activeCourse: (id) => course.get(id),
    reportRows: () => report.all(),
    deleteUser: (id) => remove.run(id).changes > 0,

    // Não há await dentro da transação. Outras requisições não intercalam alterações.
    purchase({ name, email, hash }, selected, status) {
      db.exec('BEGIN IMMEDIATE');
      try {
        const userId = findUser.get(email)?.id ?? addUser.run(name, email, hash).lastInsertRowid;
        const enrollmentId = enroll.run(userId, selected.id).lastInsertRowid;
        pay.run(enrollmentId, selected.price, status);
        audit.run(`Checkout curso ${selected.id} por ${userId}`);
        db.exec('COMMIT');
        return enrollmentId;
      } catch (error) {
        db.exec('ROLLBACK');
        throw error;
      }
    },
  };
}

module.exports = { makeLedger };
