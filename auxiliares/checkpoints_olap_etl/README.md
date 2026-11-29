# Checkpoints de finalização do OLAP e ETL

Esta pasta permite retomar o trabalho em outro computador ou por outra pessoa sem depender de memória de sessão. Cada checkpoint descreve o estado real verificado no momento em que foi escrito, não um plano.

## Como retomar

1. `git fetch origin` e `git switch feat/marco18-finalizacao-olap-etl` (ou `git clone` seguido do mesmo `switch`).
2. `git log --oneline -15` e `git status --short --branch`: o último commit de checkpoint indica onde o trabalho parou.
3. Ler o checkpoint de maior número listado abaixo e depois [pendencias.md](pendencias.md).
4. Conferir o dashboard congelado antes de qualquer alteração: `sha256sum powerbi/dashboard_adventureworks.pbix` deve retornar `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c`.
5. Copiar `.env.example` para `.env` e preencher os valores locais; `.env` e `data/` não acompanham o Git. O preparo do ambiente está no [README principal](../../README.md).

## Regras desta etapa

- Todo o desenvolvimento acontece em `feat/marco18-finalizacao-olap-etl`. A integração na `main` depende da revisão do estudante.
- `powerbi/dashboard_adventureworks.pbix`, as fontes em `auxiliares/fontes_de_edicao/powerbi/` e os materiais do Marco 17 estão congelados.
- Testes que alteram dados usam somente bancos e volumes Docker descartáveis, com nome de projeto próprio. O banco e os volumes do ambiente real não são modificados.

## Ordem dos checkpoints

| Nº | Arquivo | Assunto | Estado |
|---|---|---|---|
| 00 | [checkpoint_00_integracao.md](checkpoint_00_integracao.md) | Integração do Marco 17 na `main` local e criação da branch | Concluído |
| 01 | [checkpoint_01_diagnostico.md](checkpoint_01_diagnostico.md) | Leitura do projeto, lacunas e plano técnico | Concluído |
| 02 | [checkpoint_02_incremental.md](checkpoint_02_incremental.md) | Incrementalidade e testes em isolamento | Concluído |
| 03 | [checkpoint_03_evidencias.md](checkpoint_03_evidencias.md) | Evidências reais, DBeaver e diagrama | Concluído |
| 04 | [checkpoint_04_artigo.md](checkpoint_04_artigo.md) | Artigo e normalização institucional | Concluído |
| 05 | [checkpoint_05_homologacao.md](checkpoint_05_homologacao.md) | Guia de estudo, regressão e homologação | Concluído |
| 06 | [checkpoint_06_homologacao_pc_pessoal.md](checkpoint_06_homologacao_pc_pessoal.md) | Execução real no computador pessoal, revisão do artigo e matriz final | GO técnico, entrega acadêmica condicionada |
| 07 | [checkpoint_07_refinamento_final_artigo.md](checkpoint_07_refinamento_final_artigo.md) | Contato, verificação do artigo e orientação para arguição | Figura 1 pendente |

O checkpoint mais recente é o **07**. Consulte [pendencias.md](pendencias.md) antes da revisão, integração e defesa.

## Árvore mínima

```text
dags/ sql/ scripts/ docker/ docker-compose.yml .env.example   execução da ETL
docs/artigo_olap_etl_adventureworks.docx                       artigo (única versão)
powerbi/dashboard_adventureworks.pbix                          dashboard congelado
auxiliares/                                                    fontes editáveis, evidências e estes checkpoints
```

`auxiliares/` não participa da execução e pode ser retirada da entrega final sem quebrar instalação, ETL ou artigo.
