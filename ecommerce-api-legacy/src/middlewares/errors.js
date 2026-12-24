const { DomainError } = require('../services/errors');

function handleError(err, req, res, next) {
  if (res.headersSent) return next(err);
  if (err instanceof DomainError) return res.status(err.status).type('text').send(err.message);
  if (err.status >= 400 && err.status < 500) {
    return res.status(err.status).type('text').send('Requisição inválida');
  }
  console.error('Falha interna', err.name);
  res.status(500).type('text').send('Erro interno');
}

module.exports = { handleError };
