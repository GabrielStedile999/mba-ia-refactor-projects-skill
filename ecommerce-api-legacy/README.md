# LMS · Node.js e Express

Use Node.js 24 com npm. Execute `npm ci` e `npm start` nesta pasta. Cada boot recria o SQLite em memória, com dois cursos e uma matrícula. `npm test` valida transações e concorrência. Veja o [guia completo](../README.md).

- O listener padrão é `127.0.0.1:3000`. Ajuste `HOST` e `PORT` se necessário.
- Para relatório e exclusão, configure `ADMIN_TOKEN` e envie o mesmo valor no header `X-Admin-Token`. Sem a variável, esses endpoints respondem 403. O [arquivo de requisições](api.http) usa a sintaxe do REST Client para VS Code.
- Checkout simulado aceita um cartão **fictício** de 13 a 19 dígitos começando com 4. Os demais prefixos simulam recusa. Não use cartões ou contas reais. A senha é opcional, com hash scrypt quando presente. O serviço não autentica o titular do e-mail.
- A exclusão do aluno remove as matrículas e pagamentos relacionados na demonstração. Uma operação financeira real exigiria uma política própria de retenção.
