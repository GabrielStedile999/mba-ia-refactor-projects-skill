# refactor-arch · auditoria e refatoração MVC

Skill para OpenAI Codex aplicada a três APIs do [desafio Full Cycle](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/tree/6d1ce6248c3e956801010a89d8bdaab48029bf30). O ponto de partida é o commit `6d1ce62`. Todos os caminhos e números de linha da análise e dos relatórios se referem a essa revisão, relativos à pasta de cada projeto.

## Análise Manual

A leitura começou pelos pontos de entrada e acompanhou uma requisição de escrita e uma de leitura até o banco em cada API. A tabela de cada projeto registra os problemas selecionados antes de criar a skill. Para conferir uma linha antiga, use, por exemplo, `git show 6d1ce62:code-smells-project/models.py | cat -n`.

### 1 · Loja — code-smells-project

| Severidade | Evidência | Por que importa |
|---|---|---|
| CRITICAL | `app.py:47-78` | Qualquer cliente consegue limpar tabelas ou enviar SQL ao servidor. O módulo que registra rotas também altera dados diretamente. |
| CRITICAL | `models.py:109-111` | A consulta de login mistura credenciais do cliente com o texto do SQL. |
| HIGH | `database.py:4-11` | Uma conexão mutável cruza requisições e pode misturar transações concorrentes. |
| MEDIUM | `models.py:219-225` | A listagem consulta o banco para cada pedido e depois para cada item. O número de leituras cresce com o volume vendido. |
| MEDIUM | `controllers.py:43-54`, `controllers.py:87-92` | O PUT permite nome e categoria que o POST recusaria. |
| LOW | `models.py:257-262` | Limites e percentuais comerciais dispersos dificultam revisar a política de descontos. |
| LOW | `controllers.py:56-58` | A variável local `id` esconde a função nativa e não indica a entidade criada. |

### 2 · LMS — ecommerce-api-legacy

| Severidade | Evidência | Por que importa |
|---|---|---|
| CRITICAL | `src/AppManager.js:45` | O log revela o cartão e a chave do provedor. |
| CRITICAL | `src/AppManager.js:4-139` | Uma única classe cria o banco, registra HTTP, decide o pagamento, persiste e monta relatórios. Testar uma regra exige o restante do sistema. |
| HIGH | `src/AppManager.js:50-61` | Matrícula, pagamento e auditoria são gravados sem transação. Uma falha intermediária deixa uma venda incompleta. |
| MEDIUM | `src/AppManager.js:89-106` | O relatório faz consultas por curso e por matrícula, inclusive para obter uma coluna de usuário que nem é exibida. |
| MEDIUM | `src/AppManager.js:29-35` | A validação testa presença sem conferir tipo. Um cartão numérico chega a uma operação exclusiva de strings. |
| LOW | `src/AppManager.js:29-33` | Nomes de uma letra escondem o papel dos campos recebidos. |
| LOW | `src/utils.js:10` | Um acumulador exportado e nunca atualizado confunde quem procura a fonte da receita. |

### 3 · Tarefas — task-manager-api

| Severidade | Evidência | Por que importa |
|---|---|---|
| CRITICAL | `models/user.py:16-32` | O hash MD5 da senha é devolvido pela serialização pública, inclusive no login. |
| HIGH | `routes/report_routes.py:12-101` | A rota agrega dados, calcula indicadores e formata o relatório. A regra de produtividade fica presa a HTTP. |
| MEDIUM | `routes/task_routes.py:41-57` | A lista acessa usuário e categoria dentro do laço. A sessão pode reaproveitar objetos, mas há leituras extras por relação. |
| MEDIUM | `routes/task_routes.py:260-264` | Um filtro não numérico vira erro interno em vez de resposta de validação. |
| MEDIUM | `routes/task_routes.py:67` | A busca pela chave primária usa a interface legada de SQLAlchemy. |
| LOW | `app.py:7` | Módulos importados sem uso escondem a única dependência necessária para o horário. |
| LOW | `models/task.py:50-60` | A regra de atraso tem quatro saídas booleanas e condicionais aninhadas que dificultam conferir seus limites. |
