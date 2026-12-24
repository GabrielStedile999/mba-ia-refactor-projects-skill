const { timingSafeEqual } = require('node:crypto');
const { DomainError } = require('../services/errors');

function requireAdmin(token) {
  const expected = Buffer.from(token || '');
  return (req, res, next) => {
    const supplied = Buffer.from(req.get('X-Admin-Token') || '');
    if (
      !expected.length ||
      supplied.length !== expected.length ||
      !timingSafeEqual(supplied, expected)
    ) {
      throw new DomainError(403, 'Acesso negado');
    }
    next();
  };
}

module.exports = { requireAdmin };
