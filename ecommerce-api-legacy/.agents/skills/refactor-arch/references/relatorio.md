# Modelo de relatório

Substitua os campos entre sinais de menor e maior. Numere os achados, um por causa. Ordene por CRITICAL, HIGH, MEDIUM e LOW. Use linhas físicas inclusivas, iniciando em 1. Confira as linhas no arquivo original com um leitor numerado. Cada total deve corresponder ao número de entradas. Nunca preencha uma cota com suposições.

```md
# Auditoria de arquitetura · <projeto>

## Fase 1 — Análise

<revisão, escopo, stack e versões, arquivos e linhas, domínio, fluxo, entrada, banco e rotas>

## Fase 2 — Auditoria

| CRITICAL | HIGH | MEDIUM | LOW | Total |
|---:|---:|---:|---:|---:|
| <c> | <h> | <m> | <l> | <total> |

### 01 · [<severidade>] <ID do catálogo> · <título>

- **Local** — `arquivo:linha-fim`
- **Descrição** — <o que o código faz>
- **Impacto** — <consequência observável>
- **Recomendação** — <mudança concreta>

## APIs obsoletas

<símbolos, versões, alternativas e limites>

## Plano e validação

<alterações de contrato, matriz de rotas por recurso, riscos e como verificar>

## Decisão

Posso aplicar a Fase 3 neste projeto e salvar o relatório? [sim/não]
```

Faça a pergunta na conversa e espere a decisão. O arquivo é uma fotografia anterior à refatoração. Registre a execução e o resultado dos testes separadamente.
