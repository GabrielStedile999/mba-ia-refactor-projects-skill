# Auditoria de arquitetura · ecommerce-api-legacy

## Fase 1 — Análise

**JavaScript · Node.js · Express 4.22.1** (lock) — 3 arquivos, 180 linhas. API educacional de checkout e matrículas. src/app.js instancia AppManager, que cria SQLite em memória via sqlite3, fornece dados iniciais, define rotas e processa pagamentos simulados. Tabelas users, courses, enrollments, payments e audit_logs. src/utils.js contém estado compartilhado.

Base [6d1ce62](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/tree/6d1ce6248c3e956801010a89d8bdaab48029bf30/ecommerce-api-legacy). Escopo de código próprio, sem dependências, documentação ou skill. Linhas físicas inclusivas, relativas à raiz do serviço. Contagem por método e caminho, sem rotas automáticas.

## Fase 2 — Auditoria

| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 4 | 3 | 2 | 2 | 11 |

### 01 · [CRITICAL] A01 · Segredos e cartão nos logs

- **Local** — `src/utils.js:1-7`, `src/AppManager.js:45`
- **Descrição** — Há credenciais no módulo de configuração e o pagamento imprime cartão e chave.
- **Impacto** — O histórico de execução expõe dados financeiros.
- **Recomendação** — Remover valores e campos de log sensíveis. Usar provedor local sem credencial.

### 02 · [CRITICAL] A03 · God Class

- **Local** — `src/AppManager.js:4-139`
- **Descrição** — A classe controla schema, seeds, roteamento, decisões de pagamento e relatório.
- **Impacto** — Testes de negócio exigem infraestrutura HTTP e persistência.
- **Recomendação** — Montar modelos, serviços, controllers e router na entrada.

### 03 · [CRITICAL] A04 · Tratamento inadequado de senhas

- **Local** — `src/utils.js:17-23`, `src/AppManager.js:18`, `src/AppManager.js:68-69`
- **Descrição** — A rotina repete um prefixo de Base64. Também há senha padrão e seed em claro.
- **Impacto** — Senhas diferentes podem produzir o mesmo valor armazenado.
- **Recomendação** — Usar scrypt com salt aleatório e eliminar senhas padrão conhecidas.

### 04 · [CRITICAL] A05 · Operações privilegiadas sem autorização

- **Local** — `src/AppManager.js:80`, `src/AppManager.js:131-136`
- **Descrição** — Relatório e exclusão não verificam a identidade administrativa.
- **Impacto** — Um consumidor pode ler dados financeiros e excluir usuários.
- **Recomendação** — Aplicar middleware administrativo com chave externa e negar por padrão.

### 05 · [HIGH] A06 · Cache global mutável

- **Local** — `src/utils.js:9-15`, `src/AppManager.js:59`
- **Descrição** — O cache recebe uma entrada por comprador e nunca é lido ou expirado.
- **Impacto** — Mantém dados de usuários na memória sem benefício.
- **Recomendação** — Remover o cache e consultar o estado persistido.

### 06 · [HIGH] A08 · Checkout e exclusão sem integridade

- **Local** — `src/AppManager.js:50-61`, `src/AppManager.js:66-71`, `src/AppManager.js:131-136`
- **Descrição** — Há inserções independentes, criação antes do aceite e remoção sem tratar dependentes.
- **Impacto** — Recusas, falhas e deleções podem deixar registros inconsistentes.
- **Recomendação** — Usar uma transação com chaves estrangeiras e regra de exclusão explícita.

### 07 · [HIGH] A09 · Falhas descartadas

- **Local** — `src/AppManager.js:57-60`, `src/AppManager.js:92-93`, `src/AppManager.js:133-136`
- **Descrição** — Os callbacks ignoram err e podem responder sucesso ou acessar um resultado ausente.
- **Impacto** — Um erro de banco parece sucesso ou interrompe a resposta.
- **Recomendação** — Encaminhar a falha a um middleware central e confirmar o commit primeiro.

### 08 · [MEDIUM] A10 · Relatório N+1

- **Local** — `src/AppManager.js:89-106`
- **Descrição** — Para cada curso busca matrículas e para cada matrícula busca aluno e pagamento.
- **Impacto** — O número de consultas cresce com a turma.
- **Recomendação** — Usar LEFT JOIN preservando cursos vazios e somar apenas pagamentos confirmados.

### 09 · [MEDIUM] A11 · Checkout sem validação de tipo

- **Local** — `src/AppManager.js:29-35`, `src/AppManager.js:46`
- **Descrição** — A validação aceita valores verdadeiros que não são strings.
- **Impacto** — Um cartão numérico pode interromper o processamento.
- **Recomendação** — Validar formato, email e identificador antes de consultar.

### 10 · [LOW] A14 · Aliases de uma letra

- **Local** — `src/AppManager.js:29-33`
- **Descrição** — O mapeamento interno usa u, e e p.
- **Impacto** — É fácil confundir parâmetros ao criar o usuário.
- **Recomendação** — Desestruturar campos para nomes de domínio mantendo as chaves HTTP.

### 11 · [LOW] A14 · Acumulador sem uso

- **Local** — `src/utils.js:10`, `src/utils.js:25`, `src/AppManager.js:2`
- **Descrição** — totalRevenue é exportado e importado sem atualização ou leitura útil.
- **Impacto** — Sugere uma segunda fonte de receita.
- **Recomendação** — Excluir o símbolo e calcular receita a partir de pagamentos.

## APIs obsoletas

Sem uso confirmado de API deprecated nos três módulos. Buffer.from é atual. O erro está na finalidade do processamento de senhas. Dependências transitivas ficam fora da contagem de código.

## Plano e validação

Validar 3 contratos. POST /api/checkout com curso ativo, inexistente e pagamento recusado, GET /api/admin/financial-report antes e depois da venda e DELETE /api/users/:id com verificação de integridade. Restringir relatório e exclusão ao operador. Manter cartão fictício e garantir que erros não deixem matrícula parcial.

## Decisão

Posso aplicar a Fase 3 neste projeto e salvar o relatório? [sim/não]
