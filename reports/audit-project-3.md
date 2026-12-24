# Auditoria de arquitetura · task-manager-api

## Fase 1 — Análise

**Python · Flask 3.0.0 · Flask-SQLAlchemy 3.1.1** — 15 arquivos, 1.158 linhas, incluindo seed e inicializadores. Task Manager com tarefas, usuários, categorias e produtividade. app.py registra três blueprints e inicializa SQLite (tasks.db). Models representam tasks, users e categories. As rotas concentram consultas, cálculos e serialização. Há helpers e serviço de notificação sem integração com o fluxo principal.

Base [6d1ce62](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/tree/6d1ce6248c3e956801010a89d8bdaab48029bf30/task-manager-api). Escopo de código próprio, sem dependências, documentação ou skill. Linhas físicas inclusivas, relativas à raiz do serviço. Contagem por método e caminho, sem rotas automáticas.

## Fase 2 — Auditoria

| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 4 | 2 | 4 | 2 | 12 |

### 01 · [CRITICAL] A01 · Segredos e debug embutidos

- **Local** — `app.py:11-15`, `app.py:34`, `services/notification_service.py:7-10`, `seed.py:19`, `seed.py:26`, `seed.py:33`
- **Descrição** — A app tem chave fixa, depuração, configuração SMTP e senhas de exemplo no código.
- **Impacto** — Configuração de demonstração pode vazar para outro ambiente.
- **Recomendação** — Externalizar parâmetros, desligar debug e eliminar a integração ociosa.

### 02 · [CRITICAL] A04 · Hash inadequado no JSON

- **Local** — `models/user.py:16-32`, `routes/user_routes.py:33`, `routes/user_routes.py:209`
- **Descrição** — MD5 protege as senhas e to_dict inclui o resultado.
- **Impacto** — Respostas de detalhe e login expõem o verificador da conta.
- **Recomendação** — Usar hash adaptativo, permitir transição controlada e serializar apenas campos públicos.

### 03 · [CRITICAL] A04 · Token previsível

- **Local** — `routes/user_routes.py:207-211`
- **Descrição** — O token concatena texto estático ao ID sem validade ou assinatura.
- **Impacto** — O valor não comprova a identidade de quem o apresenta.
- **Recomendação** — Usar tokens assinados, verificar expiração e conferir usuário ativo.

### 04 · [CRITICAL] A05 · Alteração de privilégio sem autorização

- **Local** — `routes/user_routes.py:52`, `routes/user_routes.py:71-78`, `routes/user_routes.py:114-125`
- **Descrição** — Qualquer cliente pode escolher perfil elevado ou alterar credenciais.
- **Impacto** — A aplicação não controla quem modifica a conta.
- **Recomendação** — Restringir mudanças à própria conta ou administrador e reservar perfis elevados ao administrador.

### 05 · [HIGH] A07 · Relatório preso ao transporte

- **Local** — `routes/report_routes.py:12-101`, `routes/report_routes.py:103-155`
- **Descrição** — O blueprint calcula produtividade, conta registros e monta respostas.
- **Impacto** — É difícil reutilizar regras e testar indicadores isolados.
- **Recomendação** — Separar leitura agregada, serviço de indicadores e controller.

### 06 · [HIGH] A08 · Seed destrutivo

- **Local** — `seed.py:11-14`, `seed.py:37`, `seed.py:63`
- **Descrição** — O script apaga os dados ao iniciar e faz commits por etapa.
- **Impacto** — Uma reexecução pode destruir alterações locais e uma falha deixa estado parcial.
- **Recomendação** — Popular somente uma base vazia em transação única.

### 07 · [MEDIUM] A10 · Leituras em laço

- **Local** — `routes/task_routes.py:41-57`, `routes/report_routes.py:53-57`, `routes/report_routes.py:161-164`, `routes/user_routes.py:12-22`
- **Descrição** — Acesso a relacionamentos e contagens pode disparar consultas por registro.
- **Impacto** — O número de consultas varia com o total de relações.
- **Recomendação** — Carregar relações em lote e agrupar contagens com outer join.

### 08 · [MEDIUM] A11 · Conversão e validação dispersas

- **Local** — `routes/task_routes.py:96-114`, `routes/task_routes.py:166-184`, `routes/task_routes.py:260-264`
- **Descrição** — Campos são validados em vários lugares e filtros viram inteiro sem tratar erro.
- **Impacto** — Entradas inválidas podem gerar 500 ou divergir entre POST e PUT.
- **Recomendação** — Centralizar tipos, intervalos e conversão dos filtros em respostas 400.

### 09 · [MEDIUM] A12 · Busca legada de chave primária

- **Local** — `routes/task_routes.py:42`, `routes/task_routes.py:51`, `routes/task_routes.py:67`, `routes/task_routes.py:117`, `routes/task_routes.py:122`, `routes/task_routes.py:158`, `routes/task_routes.py:188`, `routes/task_routes.py:195`, `routes/task_routes.py:227`, `routes/user_routes.py:29`, `routes/user_routes.py:94`, `routes/user_routes.py:136`, `routes/user_routes.py:155`, `routes/report_routes.py:105`, `routes/report_routes.py:192`, `routes/report_routes.py:213`
- **Descrição** — Os handlers chamam Model.query.get.
- **Impacto** — A manutenção fica ligada à interface legada.
- **Recomendação** — Usar db.session.get(Model, chave) e relacionamentos pré-carregados nas listas.

### 10 · [MEDIUM] A12 · Relógio obsoleto

- **Local** — `models/task.py:15-16`, `models/task.py:52`, `models/user.py:14`, `models/category.py:11`, `routes/report_routes.py:35`, `routes/report_routes.py:42`, `routes/report_routes.py:45`, `routes/report_routes.py:71`, `routes/report_routes.py:133`, `routes/task_routes.py:31`, `routes/task_routes.py:72`, `routes/task_routes.py:215`, `routes/task_routes.py:285`, `routes/user_routes.py:172`, `services/notification_service.py:35`, `utils/helpers.py:38`, `seed.py:66-67`, `seed.py:69-70`, `seed.py:74`
- **Descrição** — Há referências diretas a datetime.utcnow em colunas, regras, relatórios e seed.
- **Impacto** — A API está obsoleta e horários sem fuso podem ser interpretados como locais.
- **Recomendação** — Adotar um relógio UTC e ajustar a representação para colunas legadas sem fuso.

### 11 · [LOW] A14 · Imports sem uso

- **Local** — `app.py:7`, `routes/task_routes.py:7`
- **Descrição** — Vários imports não têm leitores no módulo.
- **Impacto** — As dependências parecem maiores do que são.
- **Recomendação** — Manter apenas imports necessários.

### 12 · [LOW] A15 · Condições de atraso redundantes

- **Local** — `models/task.py:50-60`, `routes/task_routes.py:30-39`
- **Descrição** — Ramos aninhados repetem o retorno booleano e a regra se repete na rota.
- **Impacto** — Tarefa sem data ou cancelada pode ter resultados divergentes após manutenção.
- **Recomendação** — Concentrar o predicado em uma regra testável com relógio explícito.

## APIs obsoletas

Query.get é legado desde SQLAlchemy 2.0 e datetime.utcnow está obsoleto desde Python 3.12. Preferir Session.get e datetime.now(UTC). Referências em [SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html#sqlalchemy.orm.Query.get) e [Python](https://docs.python.org/3.12/library/datetime.html#datetime.datetime.utcnow).

## Plano e validação

Validar 22 contratos em banco temporário com seed. São 7 de tarefas, 7 de usuários e login, 4 de categorias, 2 relatórios e 2 de diagnóstico. Conferir filtros, atrasos, edição parcial, integração entre relatórios, credenciais, conflitos e remoção. Preservar modelos e relações. Bloquear atribuição de privilégios sem autorização e retirar senhas do JSON. Tratar migração de credenciais antigas.

## Decisão

Posso aplicar a Fase 3 neste projeto e salvar o relatório? [sim/não]
