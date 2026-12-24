const test = require('node:test');
const assert = require('node:assert/strict');
const { openDatabase } = require('../src/models/database');
const { makeLedger } = require('../src/models/ledger');
const { makeCheckout } = require('../src/services/checkout');

const input = { usr: 'Ana', eml: 'ana@example.org', c_id: 2, card: '4111222233334444' };

function setup(t) {
  const db = openDatabase(':memory:');
  t.after(() => db.close());
  return { db, checkout: makeCheckout(makeLedger(db)) };
}

test('uma falha no último INSERT desfaz usuário, matrícula e pagamento', async (t) => {
  const { db, checkout } = setup(t);
  db.exec(`CREATE TRIGGER abort_audit BEFORE INSERT ON audit_logs
    BEGIN SELECT RAISE(ABORT, 'falha simulada'); END`);
  await assert.rejects(checkout(input), /falha simulada/);
  for (const table of ['users', 'enrollments', 'payments']) {
    assert.equal(db.prepare(`SELECT count(*) AS total FROM ${table}`).get().total, 1);
  }
  assert.deepEqual(db.prepare('PRAGMA foreign_key_check').all(), []);
});

test('pagamento recusado não cria conta', async (t) => {
  const { db, checkout } = setup(t);
  await assert.rejects(checkout({ ...input, card: '5111222233334444' }), { status: 400 });
  assert.equal(db.prepare('SELECT count(*) AS total FROM users').get().total, 1);
});

test('dois checkouts simultâneos compartilham um cadastro e não gravam senha em claro', async (t) => {
  const { db, checkout } = setup(t);
  const customer = { ...input, pwd: require('node:crypto').randomUUID() };
  await Promise.all([checkout(customer), checkout(customer)]);
  const users = db.prepare('SELECT pass FROM users WHERE email=?').all(input.eml);
  assert.equal(users.length, 1);
  assert.match(users[0].pass, /^scrypt:/);
  assert.notEqual(users[0].pass, customer.pwd);
  assert.equal(db.prepare('SELECT count(*) AS total FROM audit_logs').get().total, 2);
});
