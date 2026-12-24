const { Router } = require('express');

function createRouter(controller, admin) {
  const router = Router();
  router.post('/checkout', controller.checkout);
  router.get('/admin/financial-report', admin, controller.report);
  router.delete('/users/:id', admin, controller.remove);
  return router;
}

module.exports = { createRouter };
