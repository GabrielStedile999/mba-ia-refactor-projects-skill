# Auditoria de arquitetura · code-smells-project

## Fase 1 — Análise

**Python · Flask 3.1.1 · Flask-CORS 5.0.1** — 4 arquivos, 780 linhas. A loja usa SQLite em loja.db com produtos, usuarios, pedidos e itens_pedido. app.py registra rotas e acessa o banco. controllers.py mistura respostas e validações. models.py acumula SQL e regras comerciais. database.py cria tabelas e exemplos.

Base [6d1ce62](https://github.com/devfullcycle/mba-ia-refactor-projects-skill/tree/6d1ce6248c3e956801010a89d8bdaab48029bf30/code-smells-project). Escopo de código próprio, sem dependências, documentação ou skill. Linhas físicas inclusivas, relativas à raiz do serviço. Contagem por método e caminho, sem rotas automáticas.

## Fase 2 — Auditoria

| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| 4 | 3 | 2 | 2 | 11 |

### 01 · [CRITICAL] A01 · Chave pública no diagnóstico

- **Local** — `app.py:7-9`, `app.py:88`, `controllers.py:285-289`
- **Descrição** — A configuração fixa chave e depuração. O health publica a chave e o caminho local.
- **Impacto** — O diagnóstico divulga material de autenticação e detalhes internos.
- **Recomendação** — Obter configuração do ambiente, desativar debug e projetar apenas campos operacionais.

### 02 · [CRITICAL] A02 · SQL montado com dados do cliente

- **Local** — `models.py:47-50`, `models.py:57-61`, `models.py:109-111`, `models.py:126-129`, `models.py:139-166`, `models.py:289-299`
- **Descrição** — Login, cadastro, busca e pedidos concatenam a entrada na instrução.
- **Impacto** — A consulta pode perder sua semântica e falhar inclusive com nomes legítimos.
- **Recomendação** — Usar parâmetros em todas as consultas e composição apenas de cláusulas fixas.

### 03 · [CRITICAL] A04 · Senha persistida e serializada

- **Local** — `database.py:75-83`, `models.py:83`, `models.py:99`, `models.py:126-129`
- **Descrição** — O cadastro grava a senha original. Listagem e detalhe a devolvem.
- **Impacto** — Uma leitura comum revela credenciais reutilizáveis.
- **Recomendação** — Migrar os valores para hash adaptativo e selecionar só atributos públicos.

### 04 · [CRITICAL] A05 · Administração irrestrita

- **Local** — `app.py:47-78`
- **Descrição** — Rotas públicas limpam as tabelas e executam o texto SQL recebido.
- **Impacto** — Um cliente controla dados de toda a aplicação.
- **Recomendação** — Autenticar o operador, limitar o reset a testes e oferecer consultas predefinidas.

### 05 · [HIGH] A06 · Conexão global compartilhada

- **Local** — `database.py:4-11`
- **Descrição** — Todas as threads usam a mesma conexão sem isolamento por requisição.
- **Impacto** — Um commit pode confirmar trabalho de outra requisição.
- **Recomendação** — Associar a conexão ao contexto e fechá-la no teardown.

### 06 · [HIGH] A08 · Reserva de estoque inconsistente

- **Local** — `models.py:139-168`
- **Descrição** — A primeira passagem compara itens isolados e a segunda desconta sem consolidar quantidades ou verificar sinal.
- **Impacto** — Um pedido repetido pode deixar o estoque negativo.
- **Recomendação** — Consolidar quantidades positivas e reservar sob uma transação com rollback.

### 07 · [HIGH] A09 · Exceção interna na resposta

- **Local** — `controllers.py:10-12`, `controllers.py:60-62`, `controllers.py:218-220`, `app.py:77-78`
- **Descrição** — Cada handler converte o erro do driver em texto público.
- **Impacto** — O cliente recebe detalhes internos e respostas inconsistentes.
- **Recomendação** — Centralizar erros de domínio e ocultar a causa técnica dos erros 500.

### 08 · [MEDIUM] A10 · Leitura por pedido e item

- **Local** — `models.py:177-193`, `models.py:209-225`
- **Descrição** — Dois laços fazem leituras de itens e nomes de produtos.
- **Impacto** — A latência cresce com a quantidade de compras e produtos.
- **Recomendação** — Reutilizar uma leitura com junções e agrupamento por pedido.

### 09 · [MEDIUM] A11 · Regras diferentes em criação e edição

- **Local** — `controllers.py:43-54`, `controllers.py:87-92`
- **Descrição** — O PUT não aplica os limites de nome e a lista de categorias do POST.
- **Impacto** — Um produto pode tornar-se inválido ao ser editado.
- **Recomendação** — Compartilhar um validador de campos, tipos e limites.

### 10 · [LOW] A13 · Faixas de desconto embutidas

- **Local** — `models.py:257-262`
- **Descrição** — Os valores de corte e percentuais aparecem em condicionais.
- **Impacto** — Alterar uma faixa exige editar o algoritmo.
- **Recomendação** — Nomear a tabela de faixas e testar os limites estritos.

### 11 · [LOW] A14 · Identificador ambíguo

- **Local** — `controllers.py:56-58`, `controllers.py:160-162`
- **Descrição** — A variável id representa tanto produto quanto usuário e sombreia o built-in.
- **Impacto** — A origem de cada identificador fica implícita.
- **Recomendação** — Usar produto_id e usuario_id internamente.

## APIs obsoletas

Não há chamada obsoleta confirmada nos quatro módulos. A concatenação de SQL é uso inseguro de uma API atual.

## Plano e validação

Exercitar os 19 contratos por HTTP. São 6 de produtos, 4 de usuários e login, 4 de pedidos, 1 de vendas, 2 de diagnóstico e 2 administrativos. Verificar busca com apóstrofo, login sem senha no retorno, total, estoque e rollback. Exigir token administrativo, impedir SQL livre e testar reset somente em banco descartável. Preservar dados anteriores por migração de senhas.

## Decisão

Posso aplicar a Fase 3 neste projeto e salvar o relatório? [sim/não]
