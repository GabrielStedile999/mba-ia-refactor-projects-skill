# Fronteiras do MVC

Use a linguagem, o framework e as convenções locais. Nomes equivalentes são válidos. Siga o fluxo **rota → controller → caso de uso → model ou repositório** e a volta pelo apresentador JSON. Em fluxos simples, o controller pode chamar o model diretamente.

| Camada | Responsabilidade | Limite |
|---|---|---|
| Configuração | Ler ambiente, validar parâmetros e fornecer padrões locais seguros | Debug desligado. Não registre segredos. Falhe fechado para privilégios. |
| Entrada | Compor dependências, registrar rotas e erros, inicializar recursos antes de escutar | Sem regras de negócio. Separe importação de inicialização quando possível. |
| Views ou routes | Vincular verbo e caminho, middleware, apresentação, projeções públicas e códigos HTTP | Sem SQL, regra de preço ou estado de sessão compartilhado. |
| Controllers | Traduzir a requisição validada em uma ação, coordenar casos de uso e devolver a resposta | Delegar agregações, I/O e transações. |
| Serviços | Regras reutilizáveis, efeitos de negócio, integrações e limites transacionais | Sem dependência de request ou response. Injete portas externas. |
| Models ou repositories | Entidades, consultas parametrizadas, persistência, invariantes e relacionamentos | Sem HTTP. Evite consultas por elemento e commit parcial. |
| Erros | Mapear exceções conhecidas, preservar 4xx e cabeçalhos e sanitizar 500 | Reverta a unidade de trabalho. Evite duplicar handlers. |

Conserve URLs, verbos, nomes de campos e regras válidas. Não preserve exposição de senhas, SQL livre ou apagamento irrestrito em nome da compatibilidade. Documente privilégios e substituições. Faça mudanças de schema de maneira compatível e planeje migração e reversão para bases existentes. Não apague dados para passar testes.

## Verificação

Use ambiente de teste isolado, sem credenciais ou integrações reais. Para cada rota, registre entrada, estado inicial, status esperado, campos e efeito posterior. Teste pelo menos um caminho inválido por domínio, credenciais omitidas em respostas, duplicatas e falha intermediária em fluxos transacionais. Confirme que as rotas continuam registradas após reinício. Descreva divergências intencionais e o que ainda pertence ao ambiente de produção.
