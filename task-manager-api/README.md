# Task Manager · Flask e SQLAlchemy

Use Python 3.12 e instale `python -m pip install -r requirements.txt` em um ambiente virtual. Nesta pasta, rode `python seed.py` e depois `python app.py`. Acesse <http://127.0.0.1:5001/tasks>. Consulte o [guia geral](../README.md).

- O seed cria 3 usuários, 4 categorias e 10 tarefas apenas quando as tabelas estão vazias. Não apaga dados. O padrão é `instance/tasks.db`. Mude a conexão com `DATABASE_URL`. O listener usa `HOST` e `PORT`.
- Crie um usuário comum via POST /users e faça POST /login com email e password. Use o token com `Authorization: Bearer <token>` em PUT ou DELETE /users/{id}. Só o próprio usuário ou administrador pode modificar uma conta. Papel e ativação exigem administrador.
- O token é assinado, expira em `TOKEN_TTL` segundos (3600 por padrão) e é invalidado ao mudar a senha. Defina `SECRET_KEY` aleatória e estável se quiser manter sessões entre reinícios. Sem configuração, a chave é efêmera.
- Senhas do seed são aleatórias a menos que `SEED_PASSWORD` seja definida antes do primeiro seed. Nunca use essa convenção em produção. Para testar o perfil admin, defina a senha localmente com `python -m flask --app app set-password joao@email.com`. O comando solicita a senha sem exibi-la.
- Contas migradas com MD5 precisam de redefinição pelo mesmo comando, substituindo o e-mail. A API não aceita os verificadores antigos. A leitura dos dados e o CRUD de tarefas e categorias seguem abertos como no exercício. Use dados fictícios.
