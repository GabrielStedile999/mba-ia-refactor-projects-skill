function financialReport(rows) {
  const courses = new Map();
  for (const row of rows) {
    if (!courses.has(row.id)) {
      courses.set(row.id, { course: row.title, revenue: 0, students: [] });
    }
    if (row.enrollment == null) continue;
    const course = courses.get(row.id);
    const paid = row.status === 'PAID' ? row.amount : 0;
    course.revenue += paid;
    course.students.push({ student: row.name, paid });
  }
  return [...courses.values()];
}

module.exports = { financialReport };
