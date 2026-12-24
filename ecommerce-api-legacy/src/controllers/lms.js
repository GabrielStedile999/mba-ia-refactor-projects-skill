const { DomainError } = require('../services/errors');
const { financialReport } = require('../services/finance');

function makeController(ledger, checkout) {
  return {
    async checkout(req, res) {
      const enrollmentId = await checkout(req.body);
      res.json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    },
    report(req, res) {
      res.json(financialReport(ledger.reportRows()));
    },
    remove(req, res) {
      const id = Number(req.params.id);
      if (!/^\d+$/.test(req.params.id) || !Number.isSafeInteger(id) || id < 1) {
        throw new DomainError(400, 'ID inválido');
      }
      if (!ledger.deleteUser(id)) throw new DomainError(404, 'Usuário não encontrado');
      res.type('text').send('Usuário deletado');
    },
  };
}

module.exports = { makeController };
