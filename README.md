# refactor-arch · auditoria e refatoração MVC

Skill para OpenAI Codex aplicada a três APIs do [desafio Full Cycle](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/tree/6d1ce6248c3e956801010a89d8bdaab48029bf30). O ponto de partida é o commit `6d1ce62`. Todos os caminhos e números de linha da análise e dos relatórios se referem a essa revisão, relativos à pasta de cada projeto.

**34 achados na base · 44 de 44 rotas validadas · 88 requisições HTTP após a refatoração**

[Como Executar](#como-executar) · [Análise Manual](#análise-manual) · [Construção da Skill](#construção-da-skill) · [Resultados](#resultados) · [Checklist](#checklist-de-validação)

## Como Executar

### Testar as três APIs juntas

Use Python 3.12 com venv, Node.js 24 com npm e, para trabalhar com o histórico, Git. O painel e os testes rodam localmente sem conta de IA, Docker ou banco externo. O primeiro preparo baixa as dependências. Na raiz do repositório, em Linux ou macOS, execute em sequência os comandos abaixo.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r code-smells-project/requirements.txt -r task-manager-api/requirements.txt
npm ci --prefix ecommerce-api-legacy
.venv/bin/python tests/lab.py
```

Em Windows PowerShell, use os comandos equivalentes.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r code-smells-project/requirements.txt -r task-manager-api/requirements.txt
npm.cmd ci --prefix ecommerce-api-legacy
.\.venv\Scripts\python.exe tests/lab.py
```

Abra **[http://127.0.0.1:3030](http://127.0.0.1:3030)**. O painel inicia cada API em uma porta livre, executa os cenários em bancos descartáveis e encerra os processos. Escolha uma API, filtre por método ou caminho e alterne entre requisição e resposta. Os 4xx exibidos são recusas esperadas e verificadas. Use **Executar testes** para repetir a suíte e **Exportar JSON** para obter as evidências sem credenciais. Ctrl+C encerra o painel.

![Painel local de testes de contrato](reports/painel.png)

### Validar no terminal

Com as dependências instaladas, rode na raiz. No Windows, troque `.venv/bin/python` por `.\.venv\Scripts\python.exe` e use `npm.cmd`.

```bash
.venv/bin/python tests/check_skill.py
.venv/bin/python tests/validate.py
npm test --prefix ecommerce-api-legacy
```

O resultado esperado da suíte HTTP é **44 contratos e 88 requisições**. O comando npm executa mais três testes de integração do checkout. Para isolar um serviço, acrescente, por exemplo, `--project task-manager-api` ao comando de validate.py. O verificador da skill usa o histórico do Git para conferir os intervalos de linha. No ZIP sem histórico ele verifica as outras propriedades e avisa sobre essa limitação.

### Usar as APIs diretamente

Abra um terminal por serviço a partir da raiz. Os comandos abaixo usam o ambiente virtual já preparado. A [matriz de rotas](tests/routes.json) lista os caminhos originais com IDs normalizados. Os testes de [validate.py](tests/validate.py) mostram corpos de requisição e respostas esperadas.

| API | Comandos em cada terminal | Primeiro teste |
|---|---|---|
| [Loja](code-smells-project/README.md) | `cd code-smells-project` e `../.venv/bin/python app.py` | GET [produtos](http://127.0.0.1:5000/produtos) |
| [LMS](ecommerce-api-legacy/README.md) | `cd ecommerce-api-legacy` e `npm start` | POST /api/checkout na porta 3000 com o [exemplo](ecommerce-api-legacy/api.http) |
| [Tarefas](task-manager-api/README.md) | `cd task-manager-api`, `../.venv/bin/python seed.py` e `../.venv/bin/python app.py` | GET [tarefas](http://127.0.0.1:5001/tasks) |

Se a porta 3000 já estiver ocupada, defina `PORT` no terminal do LMS e ajuste a URL do cliente. Em Bash, `PORT=3001 npm start` usa a porta 3001.

### Invocar a skill

Para a análise assistida, instale e autentique o [Codex CLI](https://developers.openai.com/codex/cli/) com `npm install -g @openai/codex` e `codex login`. A skill usa o modelo disponível na sessão. Consulte [Skills](https://developers.openai.com/codex/skills/) e [Modelos](https://developers.openai.com/codex/models/). Inicie o Codex **dentro do projeto** para que a pasta local seja descoberta. Use aspas simples para preservar o cifrão em Bash e PowerShell. Também é possível iniciar `codex` e digitar `$refactor-arch` na conversa.

```bash
cd code-smells-project
codex '$refactor-arch'

cd ../ecommerce-api-legacy
codex '$refactor-arch'

cd ../task-manager-api
codex '$refactor-arch'
```

Ao final da Fase 2, revise as linhas, informe o destino do relatório e responda **sim** para executar a Fase 3 ou **não** para encerrar sem alterações. Em outros projetos, copie a pasta inteira `.agents/skills/refactor-arch/`, incluindo referências e script.

**Para reproduzir a análise original**, use a revisão `4ba18ba`, que já contém a análise manual e as três cópias da skill, com as APIs ainda intactas. A branch final contém as correções, então uma nova auditoria nela deve produzir resultados diferentes. Com o histórico disponível, crie uma árvore separada a partir da raiz.

```bash
git worktree add --detach ../auditoria-mvc 4ba18ba
cd ../auditoria-mvc/code-smells-project
codex '$refactor-arch'
```

Use os mesmos comandos nos outros dois projetos dessa árvore. Para reproduzir os testes do legado, instale os requirements originais em um virtualenv `.venv` **em cada** projeto Flask da árvore separada e rode `npm ci` na pasta do LMS legado. Na raiz da entrega final, execute `.venv/bin/python tests/validate.py --legacy ../auditoria-mvc`. Os servidores legados ficam restritos a loopback com bancos temporários. Não exponha os serviços originais.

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

## Construção da Skill

O [SKILL.md](code-smells-project/.agents/skills/refactor-arch/SKILL.md) coordena três fases. O agente consulta somente as referências necessárias a cada decisão. As cópias no [LMS](ecommerce-api-legacy/.agents/skills/refactor-arch/SKILL.md) e em [Tarefas](task-manager-api/.agents/skills/refactor-arch/SKILL.md) usam os mesmos caminhos relativos. O [registro do Codex CLI](reports/skills.log) confirma a descoberta das três cópias por `skills/list`.

| Fase | Material | Decisão |
|---|---|---|
| 1 · Análise | [Heurísticas](code-smells-project/.agents/skills/refactor-arch/references/analise.md) e [inventário](code-smells-project/.agents/skills/refactor-arch/scripts/inventory.py) | Contar fontes, inspecionar manifestos, localizar o ponto de entrada e seguir uma leitura e uma escrita até o banco. |
| 2 · Auditoria | [Catálogo](code-smells-project/.agents/skills/refactor-arch/references/catalogo.md) e [modelo de relatório](code-smells-project/.agents/skills/refactor-arch/references/relatorio.md) | Exigir evidência por arquivo e linha, contar por severidade, indicar mudanças observáveis e aguardar decisão humana. |
| 3 · Refatoração | [Regras MVC](code-smells-project/.agents/skills/refactor-arch/references/mvc.md) e [playbook](code-smells-project/.agents/skills/refactor-arch/references/playbook.md) | Aplicar os padrões adequados, testar fluxos reais e relatar o que ficou fora do escopo. |

Os 15 padrões têm exemplos antes e depois. A01–A05 cobrem segredos, SQL inseguro, concentração extrema de responsabilidades, credenciais e privilégios. A06–A09 tratam de estado global, regras presas ao transporte, transações e erros. A10–A12 cobrem N+1, validação e APIs antigas. A13–A15 abordam constantes de negócio, nomes e condicionais. A seleção veio das falhas observadas nas três bases.

O inventário auxiliar usa a biblioteca padrão do Python para contar linhas e sinalizar imports e chamadas. O agente verifica as pistas contra o código, versões e documentação. Por exemplo, a interpolação de um valor passado a `like` via SQLAlchemy continua vinculada pelo ORM. Já o login da loja concatenava texto à própria instrução SQL. Tratar ambos os casos como equivalentes produziria um falso positivo.

A skill pode seguir outros ecossistemas pela cadeia de chamadas, mesmo sem o script. A validação empírica desta entrega cobre somente as duas stacks do desafio. O agente fez a revisão semântica e a edição nesta sessão do Codex. A execução local do inventário e a descoberta no CLI foram verificadas separadamente. Não houve três sessões independentes do CLI.

## Resultados

### Auditoria da revisão original

Os relatórios são fotografias da Fase 2. Os arquivos incluem localização, descrição, impacto, recomendação, avaliação de APIs obsoletas e plano de validação. O [inventário inicial](reports/inventory.log) conta linhas físicas, inclui inicializadores e seed e exclui a skill, testes e dependências.

| Projeto e relatório | Fontes | Linhas | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| [1 · Loja](reports/audit-project-1.md) | 4 | 780 | 4 | 3 | 2 | 2 | 11 |
| [2 · LMS](reports/audit-project-2.md) | 3 | 180 | 4 | 3 | 2 | 2 | 11 |
| [3 · Tarefas](reports/audit-project-3.md) | 15 | 1.158 | 4 | 2 | 4 | 2 | 12 |
| **Total** | **22** | **2.118** | **12** | **8** | **8** | **6** | **34** |

**Pausa da Fase 2.** O código das três APIs permaneceu na revisão de origem durante a auditoria. Os 34 achados foram apresentados em conjunto para revisão. O responsável confirmou explicitamente a aplicação local nos três projetos antes das mudanças. Os relatórios entraram no histórico em `8f633ac`, e a caracterização das APIs originais em `47f8f44`, antes dos commits de MVC.

### Estrutura antes e depois

| Projeto | Antes | Depois |
|---|---|---|
| Loja · `56bb5d9` | Quatro módulos. Conexão global, SQL nas rotas administrativas e pedidos sem reserva consistente. | [app.py](code-smells-project/app.py) compõe configuração, [rotas](code-smells-project/routes/api.py), controllers, serviços, modelos por recurso e middlewares. Conexão por contexto e reserva transacional. |
| LMS · `867e218` | AppManager criava o banco e encadeava callbacks para HTTP, matrículas, pagamentos e relatório. | [src/app.js](ecommerce-api-legacy/src/app.js) injeta o provedor de checkout e o repositório. [Router](ecommerce-api-legacy/src/routes/api.js) preserva caminhos. Uma leitura reúne cursos e alunos. |
| Tarefas · `8dfa893` | Modelos e blueprints existentes, mas lógica de validação, estatísticas e acesso aos dados concentrados nos handlers. | [app.py](task-manager-api/app.py) registra cinco blueprints e tratamento de erros. Modelos preservados, [agregações](task-manager-api/models/statistics.py) e [serviço de relatórios](task-manager-api/services/reports.py) separados. |

A loja passou a somar quantidades repetidas antes de reservar o estoque. No LMS, o desafio foi impedir que um callback intermediário deixasse parte da compra registrada. A transação local começa depois da autorização simulada, sem operações assíncronas no meio das escritas. Em Tarefas, o desafio foi manter as datas existentes. O relógio usa UTC explícito e converte para o formato sem offset já adotado pelo SQLite. A busca de chave primária mudou para `db.session.get`.

### Boot e HTTP

O [log anterior](reports/before.log) mostra 57 requisições. O [log final](reports/after.log) inclui cenários adicionais de erro, integridade e autorização. A suíte exige pelo menos um sucesso HTTP em cada par de verbo e caminho original, verifica campos das respostas e consulta novamente os dados após alterações. A [matriz](tests/routes.json) exclui arquivos estáticos, HEAD e OPTIONS automáticos.

| Serviço | Rotas com sucesso | Requisições finais | Exemplos de verificações |
|---|---:|---:|---|
| Loja | 19/19 | 39 | Busca por apóstrofo, preço zero, rollback de estoque, faturamento, login, recusa sem token e reset isolado. |
| LMS | 3/3 | 13 | Curso inexistente, aprovação, recusa, relatório, acesso administrativo e remoção da matrícula. |
| Tarefas | 22/22 | 36 | Seed repetido, edição parcial, atrasos, agregações, perfil elevado recusado e invalidação do token após troca de senha. |
| **Total** | **44/44** | **88** | **Todos os contratos originais exercitados.** |

Os [três testes adicionais do LMS](reports/checkout.log) simulam uma falha no último INSERT, um pagamento recusado e duas compras simultâneas para o mesmo e-mail. A validação também foi repetida com instalação limpa a partir do Git. A execução usou Python 3.12.14, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.1.10, Node.js 24.22.3 e Express 5.3.0. Node 24 disponibiliza SQLite integrado, dispensando a compilação do pacote nativo antigo.

### Checklist de validação

Cada coluna representa um projeto. ✓ indica conferência realizada.

| Fase e critério | Loja | LMS | Tarefas |
|---|:---:|:---:|:---:|
| 1 · Linguagem detectada | ✓ Python | ✓ JavaScript | ✓ Python |
| 1 · Framework original | ✓ Flask 3.1.1 | ✓ Express 4.22.1 | ✓ Flask 3.0.0 |
| 1 · Domínio identificado | ✓ Loja | ✓ Ensino e checkout | ✓ Tarefas |
| 1 · Arquivos originais conferidos | ✓ 4 | ✓ 3 | ✓ 15 |
| 2 · Relatório conforme template | ✓ | ✓ | ✓ |
| 2 · Arquivos e intervalos de linhas | ✓ 27 referências | ✓ 23 referências | ✓ 64 referências |
| 2 · Ordem CRITICAL a LOW | ✓ | ✓ | ✓ |
| 2 · Pelo menos cinco achados, incluindo CRITICAL ou HIGH | ✓ 11 | ✓ 11 | ✓ 12 |
| 2 · APIs obsoletas verificadas | ✓ Sem ocorrência confirmada | ✓ Sem ocorrência confirmada | ✓ Query.get e utcnow |
| 2 · Pausa e confirmação humana | ✓ | ✓ | ✓ |
| 3 · Estrutura MVC | ✓ | ✓ | ✓ |
| 3 · Configuração extraída | ✓ | ✓ | ✓ |
| 3 · Models para persistência | ✓ | ✓ | ✓ |
| 3 · Views ou rotas separadas | ✓ | ✓ | ✓ |
| 3 · Controllers coordenam fluxos | ✓ | ✓ | ✓ |
| 3 · Erros centralizados | ✓ | ✓ | ✓ |
| 3 · Ponto de entrada | ✓ app.py | ✓ src/app.js | ✓ app.py |
| 3 · Boot real sem erro | ✓ | ✓ | ✓ |
| 3 · Endpoints originais respondem | ✓ 19/19 | ✓ 3/3 | ✓ 22/22 |

### Mudanças de contrato e limites

- **Loja e LMS** exigem `X-Admin-Token` nas operações administrativas. Sem `ADMIN_TOKEN`, essas rotas negam acesso. O reset da loja exige também `ALLOW_DB_RESET=1`. O diagnóstico só permite `SELECT 1`. Listas e respostas de login não expõem senhas. Na loja, faça backup antes do primeiro boot sobre um banco antigo, pois as senhas em claro são convertidas para hash.
- **LMS** usa dados em memória e cartão fictício. A exclusão de usuário remove matrículas e pagamentos relacionados. O texto de sucesso foi corrigido. Não há cobrança real, integração externa ou política de retenção financeira.
- **Tarefas** usa a porta 5001 por padrão para coexistir com a loja. O login emite token assinado e temporário. Alteração e exclusão de contas exigem sessão válida. Administradores controlam privilégios. Contas antigas com MD5 precisam de [redefinição local](task-manager-api/README.md). O seed preserva bases já populadas.
- **Escopo local**. As APIs usam dados fictícios. A leitura dos cadastros e parte das operações de negócio continuam abertas, conforme o contrato didático. O CORS irrestrito e a rotina SMTP sem chamadores foram retirados. A suíte cobre os fluxos indicados e não substitui análise de produção, autorização completa, testes de carga ou revisão humana.
