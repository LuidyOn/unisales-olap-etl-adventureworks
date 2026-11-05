# Guia de estudo — como explicar o projeto

Roteiro para entender e defender os dois trabalhos. Ordem sugerida de estudo:

1. este guia;
2. `dags/adventureworks_sales_dw.py`;
3. `sql/01_create_dw.sql` e `sql/03_kpis.sql`;
4. `docs/indicadores.md`;
5. `docs/storytelling.md`.

## 1. O projeto em uma página

1. **Origem (OLTP).** O AdventureWorks é o banco de vendas de exemplo da Microsoft: uma fabricante fictícia de bicicletas. Os dados originais são carregados em um PostgreSQL, no banco `Adventureworks`. Esse banco é normalizado e serve para registrar vendas, não para analisá-las.
2. **Preparação.** `scripts/prepare_adventureworks.py` baixa os CSVs originais da Microsoft e o script de criação das tabelas para PostgreSQL, e ajusta só o formato dos CSVs. O `install.sql` carrega tudo.
3. **ETL incremental (Airflow).** A DAG `adventureworks_sales_dw` executa seis tasks em sequência. Ela copia para a staging só os itens de pedido novos ou alterados desde a última carga, atualiza as dimensões e a fato, valida o resultado e só então avança a marca d'água (watermark).
4. **Data Warehouse.** O schema `dw` guarda o Star Schema: a fato `fact_sales`, com um registro por item de pedido, e quatro dimensões (data, produto, cliente e território).
5. **Indicadores.** `sql/03_kpis.sql` calcula os 10 KPIs sobre o DW (Trabalho A).
6. **Dashboard.** O Power BI importa as tabelas do DW e apresenta os mesmos 10 KPIs em 4 páginas. O arquivo `.pbix` guarda os dados e abre sem o banco (Trabalho B).

## 2. Mapa dos arquivos

| Arquivo | Responsabilidade | O que saber explicar |
|---------|------------------|----------------------|
| `docker-compose.yml` | sobe o PostgreSQL 16 e os serviços do Airflow 3.3.1 (api-server, scheduler, dag-processor, triggerer e o `airflow-init`, que roda uma vez) | veio do ambiente da disciplina; as adaptações estão listadas no topo do arquivo |
| `.env.example` / `.env` | senhas, segredos do Airflow e porta do PostgreSQL (5433) | o `.env` não vai para o Git |
| `docker/postgres-init/01_create_databases.sql` | cria o banco `Adventureworks` na primeira vez que o PostgreSQL sobe | o banco `airflow` (metadados) é criado pela própria imagem |
| `scripts/prepare_adventureworks.py` | `baixar()` busca os arquivos; `ajustar_csv()` corrige o formato dos CSVs para o `COPY` do PostgreSQL; `main()` executa tudo | não altera os dados, só separadores, aspas e codificação |
| `sql/00_validate_source.sql` | confere se as 9 tabelas de origem existem, quantos registros têm e se possuem `modifieddate` | rodar antes do ETL |
| `sql/01_create_dw.sql` | cria o schema `dw`, as 4 dimensões, a fato com 4 chaves estrangeiras e a tabela de controle `etl_control` | é idempotente: pode rodar várias vezes (`IF NOT EXISTS`) |
| `sql/02_create_staging.sql` | cria `stg.sales_incremental` e a esvazia (`TRUNCATE`) | a staging guarda só o lote da execução atual |
| `dags/adventureworks_sales_dw.py` | a DAG: o SQL do ETL em constantes e uma função Python por task | seção 3 |
| `sql/03_kpis.sql` | as 10 consultas dos KPIs | seção 5 |
| `sql/04_validation.sql` | conferências depois da carga: contagens, órfãos, duplicidade, cálculos, watermark e origem × DW | complementa as 5 verificações automáticas da task `validate_load` |
| `docs/star_schema.dbml` | diagrama do Star Schema para o dbdiagram.io | as 4 setas são as chaves estrangeiras da fato |
| `powerbi/gerar_projeto_pbip.py` | escreve o projeto Power BI a partir de listas: tabelas, relacionamentos, medidas e páginas; desenha também os fundos das páginas | seção 3.3 |
| `powerbi/dashboard_adventureworks.pbip` e as pastas `.SemanticModel` e `.Report` | o projeto Power BI gerado (modelo em TMDL, relatório em PBIR, tema, logotipo e fundos) | o `.pbix` de entrega tem o mesmo relatório |
| `powerbi/dashboard_adventureworks.pbix` | o dashboard de entrega, com os dados do DW já importados e a identidade Salesiano | abre sem o banco; o `.pbix` e o projeto PBIP não se sincronizam sozinhos |
| `docs/artigo_olap_etl_adventureworks.docx` | o artigo do Trabalho A, no template do Salesiano | seção 8 deste guia |
| `powerbi/medidas_adventureworks.dax` | as 16 medidas em texto | para ler e citar as fórmulas |
| `powerbi/conferencia_adventureworks.sql` | o valor esperado de cada visual, em SQL | prova de que o dashboard bate com o banco |
| `docs/*.md` | documentação técnica, dicionário, KPIs, evidências, storytelling e requisitos | ver a tabela "Documentação" do README |
| `config/`, `plugins/`, `logs/`, `data/` | pastas que o Compose monta nos containers | `logs/` e `data/` ficam fora do Git |

## 3. O código por dentro

### 3.1 A DAG (`dags/adventureworks_sales_dw.py`)

| Task | O que faz | SQL usado |
|------|-----------|-----------|
| `prepare_staging` | garante que o DW existe e esvazia a staging | arquivos `01_create_dw.sql` e `02_create_staging.sql` |
| `extract_incremental` | lê o watermark e copia para a staging os itens com `source_modified_at` maior que ele; na primeira vez o watermark é vazio e usa-se 01/01/1900 | `SQL_GET_WATERMARK`, `SQL_EXTRACT` |
| `load_dimensions` | insere ou atualiza as 4 dimensões a partir da staging | `SQL_LOAD_DIM_*` |
| `load_fact_sales` | calcula valor bruto, desconto e valor líquido e grava a fato, buscando as chaves das dimensões | `SQL_LOAD_FACT_SALES` |
| `validate_load` | executa 5 consultas que devem dar zero; se alguma não der, a task falha | `SQL_VALIDATIONS` |
| `update_watermark` | grava como novo watermark o maior `source_modified_at` da staging | `SQL_UPDATE_WATERMARK` |

Três pontos centrais do código:

- `source_modified_at` é o `GREATEST` das datas de modificação de todas as tabelas que formam o item: item, pedido, produto, subcategoria, categoria, cliente, pessoa, loja e território. Se qualquer uma mudar, o item volta a ser processado.
- Todas as cargas usam `INSERT ... ON CONFLICT ... DO UPDATE` (UPSERT), então repetir uma execução não duplica linhas.
- As dependências são lineares (`>>`). Se uma task falha, as seguintes não rodam e o watermark não avança.

### 3.2 Os arquivos SQL

- `01_create_dw.sql` usa chaves substitutas (`*_key`, geradas no DW) e guarda a chave natural do OLTP (`*_id`) com `UNIQUE`. É a chave natural que permite o UPSERT.
- `03_kpis.sql`: os KPIs 01 a 06 são somas, contagens e uma divisão. Os KPIs 07 a 10 usam `JOIN` com as dimensões e `SUM(...) OVER ()`, que calcula o total geral para servir de denominador das participações.
- `04_validation.sql` responde: a fato tem o mesmo número de itens da origem? Há linhas sem dimensão? Há duplicidade? Os valores fecham (`bruto = quantidade × preço`, `líquido = bruto − desconto`)?

### 3.3 O gerador do Power BI (`powerbi/gerar_projeto_pbip.py`)

Ele existe para que o dashboard seja reproduzível e revisável em texto. Não é preciso decorar o formato dos arquivos do Power BI, só a organização do script:

- **Listas de definição:** `TABELAS` (colunas e tipos), `RELACIONAMENTOS`, `MEDIDAS` (as fórmulas DAX) e `PARAMETROS` (servidor e banco).
- **`gerar_modelo()`:** escreve o modelo semântico (TMDL).
- **`gerar_relatorio()`:** escreve o tema e as 4 páginas. Cada página é uma função, como `pagina_visao_executiva()`, que posiciona cartões e gráficos. A barra lateral, igual em todas as páginas, vem de `estrutura_comum()`: logotipo, navegação, filtros e botão de limpar. A coluna "O que os dados mostram" vem de `coluna_leitura()`.
- **`desenhar_fundo()`:** desenha o PNG de fundo de cada página com os painéis exatamente nas posições dos visuais. Usa a biblioteca Pillow.
- **`gravar()`:** compara com os arquivos existentes e se recusa a sobrescrever edições feitas no Desktop sem a opção `--sobrescrever`.

## 4. Conceitos que a banca pode pedir

- **OLTP × DW.** O OLTP é normalizado e otimizado para gravar transações (muitas tabelas e junções). O DW é desnormalizado e otimizado para consultar e agregar.
- **Fato × dimensão.** A fato guarda eventos medidos: o item vendido, com quantidade e valores. As dimensões descrevem o contexto: quando, o quê, quem e onde.
- **Granularidade.** É o que uma linha da fato representa; aqui, um item de pedido. Por isso o número de pedidos usa `COUNT(DISTINCT sales_order_id)`.
- **Star Schema.** As dimensões se ligam diretamente à fato. A hierarquia produto → subcategoria → categoria fica toda em `dim_product` (sem snowflake).
- **Staging.** Área intermediária que recebe só o lote da execução e é esvaziada a cada execução. Deixa visível o que foi processado.
- **Watermark.** A marca d'água: a maior data de modificação já carregada com sucesso. A próxima execução busca só o que é mais novo que ela.
- **UPSERT.** Inserir se não existe e atualizar se já existe (`ON CONFLICT ... DO UPDATE`).
- **Idempotência.** Executar de novo com os mesmos dados não muda o resultado.
- **DAG e task.** A DAG é o fluxo com dependências e sem ciclos; cada task é uma etapa, com log e estado próprios no Airflow.
- **Modo Importação (Power BI).** Os dados são copiados para dentro do arquivo `.pbix`; por isso ele abre sem o banco.
- **Medida DAX.** Fórmula calculada no momento da consulta, respeitando os filtros da página (por exemplo, o ano selecionado).

## 5. Os 10 KPIs

| KPI | Lógica | Unidade | Resultado |
|-----|--------|---------|-----------|
| 01 Receita líquida | soma de `net_amount` | dólar | 109.846.381,39 |
| 02 Pedidos | contagem distinta de `sales_order_id` | pedidos | 31.465 |
| 03 Itens vendidos | soma de `order_qty` | unidades | 274.914 |
| 04 Ticket médio | receita ÷ pedidos | dólar por pedido | 3.491,07 |
| 05 Desconto total | soma de `discount_amount` | dólar | 527.507,93 |
| 06 Clientes | contagem distinta de `customer_key` | clientes | 19.119 |
| 07 Crescimento anual | receita do ano ÷ ano anterior − 1, só entre anos completos | % | 2024 × 2023: +38,18% |
| 08 Participação da categoria | receita da categoria ÷ total | % | Bikes 86,17% |
| 09 Participação do território | receita do território ÷ total | % | Southwest 22,02% |
| 10 Participação dos 5 maiores produtos | receita dos 5 maiores ÷ total | % | 17,28% |

Os KPIs 01 a 06 medem "quanto"; os KPIs 07 a 10 medem "como" e "onde". Todos vêm de `fact_sales`, e os KPIs 07 a 10 usam também uma dimensão. As fórmulas DAX e os visuais estão em `docs/indicadores.md`.

## 6. Decisões e limitações para defender

- **Só o domínio de vendas.** É o menor recorte que demonstra Star Schema, granularidade, ETL incremental e indicadores.
- **DW no mesmo banco do OLTP, em outro schema.** A extração fica em SQL puro, sem transferência entre bancos. Em uma empresa, o DW ficaria em outro servidor.
- **Watermark por `GREATEST` de `modifieddate`.** Usa colunas que o AdventureWorks já tem, sem gatilhos. O custo é reprocessar todos os itens de um produto quando o produto muda.
- **Sem histórico nas dimensões (sem SCD tipo 2).** A dimensão guarda a versão atual; ficou fora do escopo.
- **Exclusões na origem não são detectadas.** O watermark só enxerga linhas novas ou alteradas.
- **Crescimento só entre anos completos.** 2022 começa em 30/05 e 2025 termina em 29/06; comparar anos parciais mediria cobertura.
- **Receita não é lucro.** O DW não tem custo dos produtos.
- **Base fictícia.** As decisões do storytelling são hipóteses de gestão.
- **Porta 5433.** Evita conflito com outro PostgreSQL instalado no computador.

## 7. Perguntas prováveis e respostas curtas

1. **Por que um DW, se o OLTP já tem os dados?** Porque o OLTP é normalizado para gravar transações; consultas analíticas exigiriam muitas junções. O DW organiza os mesmos dados para análise.
2. **O que é a granularidade da sua fato?** Um registro por item de pedido de venda (cada linha de `sales.salesorderdetail`).
3. **Como a carga sabe o que é novo?** Compara o `source_modified_at` de cada item com o watermark salvo em `dw.etl_control` e copia só o que é maior.
4. **E se a carga falhar no meio?** A task falha, as seguintes não rodam e o watermark não avança. A próxima execução repete o mesmo lote, e o UPSERT evita duplicatas.
5. **Como você provou que é incremental?** Execuções sem alteração processaram 0 itens. Depois de alterar a origem, a carga processou só os itens afetados: 4 em um teste e 1 em outro, sem duplicar linhas (`docs/evidencias_artigo.md`).
6. **Por que chave substituta e chave natural?** A substituta (`*_key`) liga a fato à dimensão; a natural (`*_id`, única) identifica o registro da origem e permite o UPSERT.
7. **Por que Star Schema e não Snowflake?** Menos junções e consultas mais simples; categoria e subcategoria são apenas atributos do produto.
8. **Por que o crescimento só aparece em 2024?** 2022 e 2025 são incompletos na base; só 2023 e 2024 têm os 12 meses.
9. **Os KPIs 08 e 09 não são a mesma coisa?** Têm a mesma forma (participação), mas medem dimensões diferentes do negócio: mix de produtos e distribuição geográfica.
10. **O dashboard usa outro banco?** Não. O professor autorizou usar o mesmo DW do Trabalho A, e o Power BI importa as tabelas do schema `dw`.
11. **Os números do Power BI batem com o SQL?** Sim: as medidas foram comparadas com o SQL em 66 casos, sem divergência, e `powerbi/conferencia_adventureworks.sql` traz o valor esperado de cada visual.
12. **O `.pbix` precisa do banco ligado?** Não. Em modo Importação os dados ficam no arquivo; o banco só é necessário para atualizar.
13. **Como os dados do Power BI ficam atualizados?** O Airflow atualiza o DW; no Desktop, Atualizar relê o DW e o arquivo é salvo de novo.
14. **Qual a principal limitação do seu ETL?** Não detecta exclusões na origem e não guarda o histórico das dimensões.
15. **O que você faria com mais tempo?** Histórico nas dimensões (SCD tipo 2), detecção de exclusões e o DW em um servidor separado.
16. **Onde está cada KPI no dashboard?** Página 1: KPIs 01, 02, 03 e 06. Página 2: 07 e 04. Página 3: 10, 05 e 08. Página 4: 09. O número do KPI está no título de cada visual.
17. **Por que o cartão do KPI 07 não muda com o filtro de ano?** Porque o crescimento só é válido entre dois anos completos. O cartão fixa 2024 × 2023, e a tabela ao lado mostra os outros anos sem comparação.

## 8. Defesa em cinco minutos

Não é preciso decorar o artigo. Basta saber contar esta sequência com as próprias palavras.

1. **Arquitetura.** AdventureWorks OLTP no PostgreSQL → DAG `adventureworks_sales_dw` no Airflow → DW em Star Schema (schema `dw`) → dez KPIs em SQL → dashboard no Power BI lendo o mesmo DW.
2. **Tasks.** Preparar a staging; extrair só o que mudou desde o watermark; gravar as dimensões; gravar a fato; validar com cinco conferências; avançar o watermark. Se algo falha, o watermark fica onde estava.
3. **Modelo.** Uma fato com um item de pedido por linha e quatro dimensões: data, produto, cliente e território. As medidas (bruto, desconto e líquido) são calculadas na carga e conferidas pela validação.
4. **Prova da incrementalidade.** Carga inicial com 121.317 itens. Execuções sem mudança processaram 0 itens. Depois de alterar a origem, a carga processou só 4 itens e, em outro teste, só 1, sem duplicar nada.
5. **Indicadores.** Seis dizem "quanto": receita, pedidos, itens, ticket médio, desconto e clientes. Quatro dizem "como" e "onde": crescimento anual, mix de categorias, territórios e concentração nos cinco maiores produtos.

Três insights centrais, conferidos em SQL:

- **Crescimento por volume.** A receita cresceu 38,18% em 2024 porque os pedidos subiram de 3.830 para 14.244, enquanto o ticket médio caiu de 8.251,94 para 3.065,98: mais pedidos, de menor valor.
- **Concentração em produto.** Bicicletas geram 86,17% da receita, e os cinco maiores produtos, todos da linha Mountain-200, respondem por 17,28%.
- **Concentração em clientes e região.** 635 lojas (3,32% dos clientes) geram 73,27% da receita, e a América do Norte concentra 72,24% do faturamento. Em 2024, porém, Europa e Pacífico cresceram muito mais.
