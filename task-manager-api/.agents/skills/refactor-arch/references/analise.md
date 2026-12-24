# Como identificar o projeto

1. Delimite o serviço e registre revisão e estado de trabalho. Em monorepos percorra cada raiz de execução. Conte arquivos e linhas físicas por extensão, incluindo inicializadores e seeds. Separe testes, migrations e código gerado da contagem da aplicação. Ignore dependências e a própria skill. Registre exclusões diferentes.
2. Confirme a linguagem por extensões, imports e comandos. Compare manifests e lockfiles com o que o processo importa. Exemplos incluem requirements/pyproject + Flask/Blueprint, package.json + express/Router, pom.xml + Spring, go.mod + net/http e Gemfile + Rails. Dê preferência ao código alcançável. Um nome de pasta pode enganar.
3. Parta de main, scripts, fábrica ou módulo WSGI. Resolva prefixos, grupos, middlewares, decorators, verbos padrão e caminhos parametrizados. Conte pares únicos de verbo e rota, sem HEAD ou OPTIONS implícitos e sem arquivos estáticos automáticos. Registre corpo, filtros, validação, status, campos públicos, tipo da resposta, autenticação e efeitos por par. Compare com testes e exemplos HTTP.
4. Siga uma escrita e uma consulta do transporte até o armazenamento. Localize driver, URI sem credenciais, schema, chaves e transações. Distinga memória de arquivo. Confirme o domínio por entidades e ações. Por exemplo, cursos e matrículas indicam educação, ainda que haja checkout.
5. Desenhe as dependências reais. Uma pasta models com SQL na rota indica separação parcial. Uma unidade que cria schema, processa pagamentos e responde a HTTP concentra responsabilidades. Preserve padrões equivalentes ao MVC já presentes. Se houver apenas biblioteca ou worker, delimite a fronteira de entrada e explicite a ausência de HTTP.

## Ficha obrigatória

- Projeto, revisão e limites analisados
- Linguagens e contagem de arquivos e linhas por linguagem
- Framework, versão e dependências relevantes
- Domínio e evidências
- Entrada, fluxo real, organização e acoplamentos
- Persistência e entidades
- Contratos por recurso e lacunas a verificar

O inventário auxiliar fornece contagens e pistas. Acrescente extensões ausentes e confirme manualmente cada inferência. Não importe nem execute os módulos do alvo durante a leitura.
