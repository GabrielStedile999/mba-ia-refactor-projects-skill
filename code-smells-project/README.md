# Loja · Flask

Instale as dependências com `python -m pip install -r requirements.txt` em um ambiente virtual Python 3.12. Rode `python app.py` nesta pasta. Abra <http://127.0.0.1:5000/produtos>. Veja também o [guia dos três serviços](../README.md).

- `DATABASE` muda o caminho de `loja.db`. Na primeira abertura, um banco vazio recebe 10 produtos e 3 pessoas. A versão original do schema recebe uma conversão única das senhas para hash. Faça backup de bases que pretenda preservar.
- Para testar login, crie uma conta por POST /usuarios com nome, email e senha. `SEED_PASSWORD` é opcional e vale somente para o primeiro seed. Sem ela, as senhas da amostra são aleatórias.
- Os dois POST em /admin exigem `X-Admin-Token` igual à variável `ADMIN_TOKEN`. Sem configuração, ficam bloqueados. /admin/query aceita apenas `{"sql":"SELECT 1"}`. /admin/reset-db exige ainda `ALLOW_DB_RESET=1`, apaga os dados e não repovoa o banco. A suíte só o exercita em uma pasta temporária.
- `HOST` e `PORT` definem o listener. A API usa loopback por padrão. O exemplo não implementa autorização individual para o catálogo, usuários e pedidos. Use somente dados fictícios.
