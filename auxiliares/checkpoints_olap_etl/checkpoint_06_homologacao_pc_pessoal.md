# Checkpoint 06 — Homologação no computador pessoal

Execução local em **28/11/2026**, com revisão e registro em 29/11/2026, no fuso de São Paulo. **GO técnico** para ETL, DW e KPIs. **GO acadêmico condicionado** à revisão do estudante, à evidência gráfica complementar e à disponibilização da entrega ao professor.

## Ambiente e escopo

- Branch `feat/marco18-finalizacao-olap-etl`, checkout inicial limpo em `41a671dfd4083e5674d7706ccd4dbd167dafe814`, sincronizado com o upstream após fetch. A `main` local e a remota estavam em `ec5c4755121ba7ed05b95dbd6b5f9cebcdce3602`.
- Pilha Docker Compose existente `unisales-etl` validada com `docker compose config --quiet`. PostgreSQL 16.16, API e scheduler saudáveis. Processador da DAG e triggerer em execução. Inicialização anterior com saída 0. Portas do host ligadas a `127.0.0.1` em 5433 (PostgreSQL) e 8080 (Airflow). Não havia listener em 5432 no recorte verificado. Outros serviços e projetos permaneceram intactos.
- PostgreSQL com 68 tabelas OLTP nos cinco schemas de negócio, `stg` com uma tabela e `dw` com seis. O metadatabase `airflow` estava saudável, com 71 tabelas base e a conexão persistida `adventureworks_db` do tipo PostgreSQL, criptografada, apontando para `postgres:5432/Adventureworks`. Volumes `unisales-etl_postgres-db-volume` e `unisales-etl_airflow-logs` preservados. Nenhum bootstrap ou ensaio de alteração na origem.
- Airflow 3.3.1, provider PostgreSQL 7.0.1, nenhum erro de importação. O SHA-256 da DAG montada no processador coincide com o checkout (`d6736df6f3e8595d302d67599e94cf7b07e43e42cba8b348f52a59e07d9644df`). DAG ativa, `0 6 * * *`, `America/Sao_Paulo`, `catchup=False`, um run e uma tarefa ativa por DAG. Limites globais verificados de paralelismo 4 e 2 tarefas por DAG como padrão, com limite 1 nesta DAG.

## Execução do Airflow nesta máquina

Execução manual `marco19_pc_pessoal_20261128_222827`, em `adventureworks_sales_dw`. Começou às **22:28:35,935** e terminou às **22:28:59,268** do dia 28 (São Paulo), com **23,33 s** entre início e fim registrados no metadatabase. As seis tarefas terminaram em `success`, na primeira tentativa.

| Tarefa | Intervalo em São Paulo | Resultado verificado nos logs |
|---|---|---|
| `prepare_staging` | 22:28:36,570–22:28:40,550 | DDL de DW e staging reaplicados |
| `extract_incremental` | 22:28:41,497–22:28:50,044 | 0 itens novos ou alterados. Limite exclusivo em `2025-09-10 11:15:07.497` |
| `load_dimensions` | 22:28:50,468–22:28:51,851 | 0 linhas gravadas em cada dimensão |
| `load_fact_sales` | 22:28:52,738–22:28:54,300 | 0 linhas gravadas na fato |
| `validate_load` | 22:28:55,390–22:28:56,857 | Cinco verificações com resultado 0. Fato com 121.317 linhas |
| `update_watermark` | 22:28:57,692–22:28:59,020 | Marca igual antes e depois |

`last_successful_modified_at` permaneceu em `2025-09-11 11:15:07.497`, `last_rows_processed` e a staging ficaram em 0. Somente o horário de registro da última carga foi atualizado para `2026-11-29 01:28:58.975692` UTC (22:28:58,975692 do dia 28 em São Paulo). A extração da versão atual registrou a janela e o filtro de conteúdo. Os 121.317 itens persistiram sem duplicatas. O teste comprova o comportamento sem alterações no ambiente de entrega. Os casos com alterações, incluindo timestamp igual, commit tardio, falha, recuperação e restauração, estão nos **32 verificações e 14 execuções isoladas do Marco 18**. A Tabela 1 do artigo usa oito dessas execuções.

O metadatabase contém uma execução agendada bem-sucedida de 28/11 (`scheduled__2026-11-28T09:00:00+00:00`), que começou às **08:53:20 BRT**, depois do horário nominal das 06h. O texto do log de extração corresponde à versão anterior. A próxima data nominal da configuração atual, verificada no momento do teste, era 29/11 às 06h. A pontualidade dessa versão segue pendente de observação. Em 27/11 uma execução agendada anterior falhou em `prepare_staging` e as outras cinco tarefas ficaram `upstream_failed`. O arquivo da tentativa contém só um registro informativo, insuficiente para atribuir uma causa. O problema não se repetiu na execução manual validada.

## PostgreSQL e indicadores

Executados com `psql -X -v ON_ERROR_STOP=1` e transações somente leitura, no banco `Adventureworks`: `sql/00_validate_source.sql`, `sql/03_kpis.sql` e `sql/04_validation.sql`. Todos concluíram com saída 0. As contagens conferem com a origem. Datas de venda entre 30/05/2022 e 29/06/2025.

| Verificação | Resultado |
|---|---|
| Contagens do DW | Fato 121.317, data 1.124, produto 266, cliente 19.119, território 10 |
| Grão e integridade | 1 linha por item do pedido, 0 duplicatas, 0 órfãos nas quatro relações, 0 linhas com cálculo financeiro divergente |
| Reconciliação origem × fato | 0 itens faltantes, 0 sobrando e 0 com medidas divergentes |
| Medidas de origem e fato | OLTP com 31.465 pedidos e 121.317 itens. Subtotal OLTP de US$ 109.846.381,4039 e líquido da fato de US$ 109.846.381,3872. A diferença arredondada em cada total é de US$ 0,01 |
| Fronteira da janela | 60.398 itens em `2025-09-11 11:15:07.263` e 60.919 em `2025-09-11 11:15:07.497` na fato. A seleção usa `>` para a fronteira e `EXCEPT` para descartar linhas idênticas |
| DBML comparado ao DDL e a `pg_catalog` | 5 tabelas, 34 colunas, 5 PKs, 4 chaves únicas e 4 FKs, sem divergências de tipo, nulabilidade, sequência `SERIAL` ou chave. `etl_control` está fora da estrela |

| KPI | Resultado em 28/11/2026 |
|---|---|
| 01 Receita líquida | US$ 109.846.381,39 |
| 02 Pedidos distintos | 31.465 |
| 03 Unidades vendidas | 274.914 |
| 04 Ticket médio | US$ 3.491,07 |
| 05 Desconto | US$ 527.507,93 |
| 06 Clientes compradores | 19.119 |
| 07 Crescimento anual | 38,18% entre 2023 (US$ 31.604.921,94) e 2024 (US$ 43.671.889,49). 2022 e 2025 com cobertura parcial |
| 08 Categoria | Bikes à frente com 86,17% (US$ 94.651.172,70) |
| 09 Território | Southwest à frente com 22,02% (US$ 24.184.609,60) |
| 10 Cinco maiores produtos | Cinco versões Mountain-200 somam 17,28% |

Também conferidos por consultas de leitura os pedidos, ticket e receita por ano e grupo geográfico, a fatia de vestuário e acessórios, a concentração em lojas e a proporção de desconto. A origem contém `production.product.standardcost`. O DW não carrega custos.

## Evidências gráficas e artigo

- A autorização de origem da ferramenta de navegação recusou `http://127.0.0.1:8080/`. A execução, o grafo definido no código e a conexão foram conferidos por metadados e logs. As imagens da pilha isolada continuam identificadas no artigo. A sessão não gerou capturas novas do Airflow.
- DBeaver Community portátil 26.2.5 obtido da distribuição oficial e validado pelo SHA-256 do pacote. A instância isolada iniciou o workbench sem disponibilizar janela. A ferramenta de controle de aplicativos recusou a abertura direta. O processo temporário da sessão foi encerrado. As consultas do computador pessoal foram homologadas no `psql`, e as capturas autênticas do DBeaver no Marco 18 ficaram preservadas. A demonstração no PC depende de abrir o cliente, conectar ao banco e executar os scripts. [Distribuição oficial](https://github.com/dbeaver/dbeaver/releases/tag/26.2.5)
- A autorização de origem também recusou `https://dbdiagram.io/home`. A Figura 1 existente, gerada com PlantUML, foi preservada com fonte explícita. O [DBML conferido](../fontes_de_edicao/star_schema.dbml) está pronto para colar no editor, com `fact_sales` central e as quatro dimensões ao redor. Use a exportação PNG se a conta permitir ou uma captura legível do site. Depois substitua a imagem no DOCX e confira as páginas.
- O [artigo](../../docs/artigo_olap_etl_adventureworks.docx) separa os ensaios isolados da execução manual deste PC. A seção 4.1 registra a carga real, a seção 4.2 usa resultados conferidos no banco local e a seção 4.3 explica o limite exclusivo e a ausência de custos no DW. Título, autoria, nota de rodapé e figuras incorporadas preservados. O endereço do GitHub aparece por escrito e vinculado na última página. O remoto respondeu ao Git autenticado. A tentativa anônima ao endereço retornou HTTP 404.
- O Quadro 1 e as Tabelas 1 e 2 ficaram nativos e editáveis no DOCX, com cabeçalho discreto, grade fechada no quadro e três linhas horizontais sem bordas laterais nas tabelas. A [fonte editável XLSX](../fontes_de_edicao/tabelas_artigo_olap_etl.xlsx) contém três abas com os mesmos dados, tipos numéricos e datas onde aplicáveis. O atalho do Excel existia, apontando para um executável ausente. O XLSX foi produzido pelo runtime de planilhas, renderizado por aba, relido célula a célula e aberto em cópia pelo Calc. Falta a conferência nativa no Excel.
- O DOCX foi renderizado no LibreOffice Writer em PDF de conferência com fontes incorporadas e revisado visualmente nas **10 páginas**, incluindo a página 5 completa. Resumo com 147 palavras, dentro do máximo de 150 do template. Confirmados A4, margens 3 cm superior/esquerda e 2 cm inferior/direita, Arial 12 e espaçamento simples no corpo, Arial 10 nos dados de tabela, quadro e notas. O DOCX pré-existente manteve o template aplicado no Marco 18. O arquivo separado do template e o enunciado original não foram localizados neste PC. A comparação usou o guia público e o resumo dos 14 requisitos no [checkpoint 01](checkpoint_01_diagnostico.md). [Guia de normalização UniSales, 6ª edição](https://unisales.br/wp-content/uploads/2024/07/NOVO-GUIA-DE-ELABORACAO-E-NORMALIZACAO-DE-TRABALHOS-ACADEMICOS-E-DE-PESQUISA-29.05.pdf)

## Entrega e retomada

- A estrutura de execução e os 17 arquivos essenciais foram preservados. O PBIX, suas fontes PBIP, os materiais do Marco 17 e os dez KPIs permaneceram intactos. SHA-256 do PBIX antes e depois: `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c`.
- Variações de estado e rastreio dos requisitos estão na [matriz de 22 pontos](../matriz_22_pontos.md). O [guia de estudo](../guia_estudo_defesa.md) cobre o roteiro e separa as execuções atuais dos ensaios anteriores.
- A integração na `main`, a concessão de acesso e o envio ao AVA pertencem ao estudante. Antes da defesa, consulte a [lista de pendências](pendencias.md) e ensaie a demonstração.
