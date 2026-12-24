const port = Number(process.env.PORT || 3000);
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('PORT inválida');

module.exports = Object.freeze({
  port,
  host: process.env.HOST || '127.0.0.1',
  adminToken: process.env.ADMIN_TOKEN,
  database: ':memory:',
  bodyLimit: '32kb',
});
