const { randomBytes, scrypt } = require('node:crypto');
const { promisify } = require('node:util');
const { DomainError } = require('./errors');

const derive = promisify(scrypt);

async function hashPassword(password) {
  if (password === undefined) return null; // Compra sem senha não habilita credencial local.
  const salt = randomBytes(16);
  const key = await derive(password, salt, 64);
  return `scrypt:${salt.toString('hex')}:${key.toString('hex')}`;
}

function readInput(input) {
  const { usr: name, eml: email, pwd: password, c_id: courseId, card } = input ?? {};
  const id = typeof courseId === 'string' && /^\d+$/.test(courseId) ? Number(courseId) : courseId;
  if (
    typeof name !== 'string' ||
    !name.trim() ||
    name.length > 200 ||
    typeof email !== 'string' ||
    email.length > 254 ||
    !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ||
    !Number.isSafeInteger(id) ||
    id < 1 ||
    typeof card !== 'string' ||
    !/^\d{13,19}$/.test(card) ||
    (password !== undefined && (typeof password !== 'string' || !password || password.length > 512))
  ) {
    throw new DomainError(400, 'Bad Request');
  }
  return { name: name.trim(), email: email.toLowerCase(), password, courseId: id, card };
}

// Simulação local do contrato original. Nunca encaminha ou armazena o cartão.
function simulatedPayment(card) {
  return card.startsWith('4') ? 'PAID' : 'DENIED';
}

function makeCheckout(ledger, authorize = simulatedPayment) {
  return async function checkout(input) {
    const { name, email, password, courseId, card } = readInput(input);
    const course = ledger.activeCourse(courseId);
    if (!course) throw new DomainError(404, 'Curso não encontrado');
    const status = await authorize(card);
    if (status !== 'PAID') throw new DomainError(400, 'Pagamento recusado');
    const hash = await hashPassword(password);
    return ledger.purchase({ name, email, hash }, course, status);
  };
}

module.exports = { makeCheckout };
