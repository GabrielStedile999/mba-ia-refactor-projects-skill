# Catálogo de anti-patterns

Use CRITICAL para exposição de dados, falha grave de integridade ou colapso completo das fronteiras. HIGH indica quebra forte de MVC ou SOLID. MEDIUM cobre desempenho, manutenção e validação. LOW indica clareza local. Justifique qualquer ajuste pelo impacto observado. Agrupe ocorrências da mesma causa, com todas as localizações relevantes. Procure contraexemplos antes de concluir.

| ID | Severidade | Padrão e sinal verificável | Confirmação |
|---|---|---|---|
| A01 | CRITICAL | Segredos e dados sensíveis em constantes, serializadores, logs ou respostas de diagnóstico | Siga a variável até o consumidor. Oculte o valor. Diferencie placeholders e credenciais ativas. |
| A02 | CRITICAL | SQL concatenado ou execução arbitrária | Siga a entrada até execute/raw. Verifique os parâmetros do driver. Interpolação em valor já vinculado pelo ORM é diferente de SQL bruto. |
| A03 | CRITICAL | God Class ou God Module | A mesma unidade é dona do transporte, persistência e regras de domínios distintos. Tamanho isolado não prova nada. |
| A04 | CRITICAL | Credenciais em claro, hash impróprio ou sessão previsível | Inspecione cadastro, verificação, token e JSON. Distinga codificação de armazenamento seguro. |
| A05 | CRITICAL | Operação administrativa sem controle de acesso | Confira proteção no router, middleware, gateway e configuração padrão antes de concluir. |
| A06 | HIGH | Estado global mutável ou dependência concreta oculta | Verifique se a conexão ou coleção cruza requisições sem isolamento. Uma extensão sem estado de requisição pode ser segura. |
| A07 | HIGH | Controller ou rota com regra pesada | Acompanhe cálculo, integração e gravação. Pergunte se a regra pode ser testada sem servidor. |
| A08 | HIGH | Escritas não atômicas e registros órfãos | Examine falhas intermediárias, rollback, chaves estrangeiras, concorrência e exclusões. |
| A09 | HIGH | Tratamento de erro inseguro ou disperso | Resposta contém exceção interna, callback ignora erro ou handler pode confirmar sucesso após falha. |
| A10 | MEDIUM | N+1 e leituras redundantes | Conte consultas dentro de loops, acesso lazy e consultas por valor de enum. Verifique joins, caches e pré-carga. |
| A11 | MEDIUM | Validação ausente ou duplicada | Compare POST e PUT, tipo, domínio, valor zero, filtros, referências, listas e valores nulos. |
| A12 | MEDIUM | API deprecated ou legada | Confirme símbolo, import e versão. Python 3.12+ desaconselha datetime.utcnow() em favor de datetime.now(UTC). SQLAlchemy 2 considera Query.get() legado, prefira Session.get(Model, chave). Em Node, substitua new Buffer(texto) por Buffer.from(texto) e new Buffer(tamanho) por Buffer.alloc(tamanho). |
| A13 | LOW | Literais de negócio sem nome | Verifique limites de desconto, status e códigos repetidos. Evite criar constantes sem significado para 0 ou 1. |
| A14 | LOW | Nomes opacos e código morto | Procure aliases de uma letra, nomes que sombreiam built-ins, imports, caches ou exports sem leitores. Verifique uso externo. |
| A15 | LOW | Condicionais redundantes | Compare uma árvore de retornos booleanos com a regra de domínio e os casos nulos. |

## Fontes para A12

Consulte as notas da versão usada. Referências para [datetime](https://docs.python.org/3.12/library/datetime.html#datetime.datetime.utcnow), [Query.get](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html#sqlalchemy.orm.Query.get) e [Buffer](https://nodejs.org/api/deprecations.html#dep0005-buffer-constructor). Se não houver evidência, registre o escopo verificado e a incerteza.
