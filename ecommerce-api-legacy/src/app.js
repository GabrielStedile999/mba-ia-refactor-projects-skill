const express = require('express');
const settings = require('./config/settings');
const { openDatabase } = require('./models/database');
const { makeLedger } = require('./models/ledger');
const { makeCheckout } = require('./services/checkout');
const { makeController } = require('./controllers/lms');
const { createRouter } = require('./routes/api');
const { requireAdmin } = require('./middlewares/admin');
const { handleError } = require('./middlewares/errors');

function createApp(db, config = settings) {
  const ledger = makeLedger(db);
  const controller = makeController(ledger, makeCheckout(ledger));
  const app = express();
  app.disable('x-powered-by');
  app.use(express.json({ limit: config.bodyLimit }));
  app.use('/api', createRouter(controller, requireAdmin(config.adminToken)));
  app.use((req, res) => res.status(404).type('text').send('Rota não encontrada'));
  app.use(handleError);
  return app;
}

if (require.main === module) {
  const db = openDatabase(settings.database);
  const app = createApp(db);
  const server = app.listen(settings.port, settings.host, () => {
    console.log(`LMS em http://${settings.host}:${settings.port}`);
  });
  for (const signal of ['SIGTERM', 'SIGINT']) {
    process.once(signal, () => server.close(() => db.close()));
  }
}

module.exports = { createApp };
