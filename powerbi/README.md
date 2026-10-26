# Power BI — dashboard AdventureWorks

Esta pasta contém o dashboard do Trabalho B como **projeto Power BI (PBIP)**: o modelo semântico em TMDL e o relatório em PBIR, formatos oficiais que o Power BI Desktop abre diretamente. O projeto é produzido por `gerar_projeto_pbip.py` a partir de definições em Python, o que deixa tabelas, medidas e visuais revisáveis em texto.

**Situação em 26/10/2026:**

- O projeto abre no Power BI Desktop 2.157 e o modelo carrega sem erros.
- As 16 medidas foram conferidas contra o SQL: 66 comparações, nenhuma divergência.
- As quatro páginas foram renderizadas com os dados do DW (seção 6).
- **Pendente:** abrir o projeto com a conexão ao PostgreSQL, que exige digitar usuário e senha no Desktop, e salvar o arquivo `dashboard_adventureworks.pbix` de entrega.

## 1. Estrutura

```
powerbi/
|-- dashboard_adventureworks.pbip                # abrir este arquivo no Power BI Desktop
|-- dashboard_adventureworks.SemanticModel/      # modelo semântico (TMDL)
|   |-- definition.pbism
|   `-- definition/ database, model, expressions, relationships, cultures/, tables/*.tmdl
|-- dashboard_adventureworks.Report/             # relatório (PBIR)
|   |-- definition.pbir
|   |-- definition/ report.json, version.json, pages/ (4 páginas, 37 visuais)
|   `-- StaticResources/ RegisteredResources/TemaAdventureWorks.json (tema próprio)
|                        SharedResources/BaseThemes/CY26SU08.json (tema base do Power BI)
|-- gerar_projeto_pbip.py                        # gerador do projeto
|-- medidas_adventureworks.dax                   # medidas em texto (gerado pelo mesmo script)
`-- conferencia_adventureworks.sql               # valores esperados de cada visual, em SQL
```

## 2. Modelo semântico

**Fonte.** O modelo importa as tabelas do schema `dw` do banco `Adventureworks`, que é o Data Warehouse carregado pela DAG `adventureworks_sales_dw`. A discussão sobre essa escolha e o requisito "AdventureWorks Data Warehouse" está em `docs/conformidade_academica.md`, seção 3.

| Item | Conteúdo |
|------|----------|
| Parâmetros | `PostgresServidor` = `localhost:5432` e `PostgresBanco` = `Adventureworks`; cada tabela é lida com `PostgreSQL.Database(PostgresServidor, PostgresBanco)`. **Nenhuma credencial** fica no projeto |
| Tabelas | `dim_date`, `dim_product`, `dim_customer`, `dim_territory`, `fact_sales` e `etl_control`, em modo Importação, com os mesmos nomes e colunas do DW (40 colunas no total) |
| Colunas calculadas | `dim_date[AnoMes]` (`aaaa-mm`, eixo da receita mensal) e `dim_date[NomeMes]` (`jan` a `dez`, ordenado pelo número do mês) |
| Relacionamentos | 4, muitos-para-um, filtro em direção única da dimensão para `fact_sales` |
| Tabela de datas | `dim_date`, marcada pela coluna `full_date`; data/hora automática desativada |
| Medidas | 16: os 10 KPIs (pasta "1. KPIs"), 5 de apoio ("2. Apoio") e a data da última carga ("3. Controle") |

As medidas, suas fórmulas e a correspondência com o SQL estão em `docs/indicadores.md`. Chaves e colunas numéricas da fato ficam ocultas na lista de campos, para que os visuais usem as medidas.

## 3. Relatório

Tela de 1280 × 720. Todas as páginas seguem o mesmo layout:

- título e uma linha de contexto no topo;
- os segmentadores **Ano**, **Grupo de territórios** e **Tipo de cliente** na mesma posição, sincronizados entre as páginas;
- conteúdo abaixo, com o número do KPI no título de cada visual.

| Página | Pergunta | Visuais |
|--------|----------|---------|
| 1. Visão executiva | Qual é o tamanho do negócio e como ele evoluiu? | cartões dos KPIs 01 a 06, receita líquida por mês, última carga do DW |
| 2. Evolução das vendas | Quanto e como as vendas cresceram? | tabela do KPI 07, colunas de pedidos com linha de ticket médio por ano, sazonalidade (receita por mês em cada ano) |
| 3. Produtos e categorias | Onde está a receita? | barras do KPI 08, cartão do KPI 10, taxa de desconto, os 5 produtos de maior receita, matriz de categorias e subcategorias (com segmentador de categoria) |
| 4. Territórios e clientes | Onde e para quem a empresa vende? | barras do KPI 09, tabela de territórios, pizza e tabela por tipo de cliente |

**Identidade visual.** O tema próprio `TemaAdventureWorks.json` define:

- azul-marinho como cor principal e laranja como destaque;
- fonte Segoe UI;
- fundo de página cinza-claro e visuais brancos com borda arredondada.

Formatos: valores monetários com separador de milhar e 2 casas; percentuais com 2 casas; contagens sem casas decimais. Os rótulos dos campos aparecem em português (por exemplo, "Categoria" em vez de `category_name`) sem alterar os nomes do modelo.

**Interatividade:**

- segmentadores sincronizados;
- filtragem cruzada ao clicar em barras e linhas;
- matriz que expande categoria em subcategoria;
- dicas de ferramenta com os valores.

## 4. Como abrir, atualizar e gerar o `.pbix`

1. Suba o ambiente (`docker compose up -d`) e confirme que a DAG já carregou o DW.
2. Abra `powerbi/dashboard_adventureworks.pbip` no Power BI Desktop. Use a versão 2.157 ou superior; nas versões em que PBIP, TMDL e PBIR ainda aparecem em "Recursos em versão prévia", habilite-os.
3. Se o PostgreSQL não estiver em `localhost:5432` (por exemplo, quando `POSTGRES_PORT=5433` no `.env`), ajuste o servidor em Página Inicial > Transformar dados > Editar parâmetros > `PostgresServidor`.
4. Página Inicial > Atualizar. Na primeira vez, informe o usuário e a senha do PostgreSQL (`POSTGRES_USER` e `POSTGRES_PASSWORD` do `.env`) para `localhost` e escolha o nível de privacidade "Organizacional". Se aparecer erro de criptografia, desmarque "Criptografar conexões" na mesma caixa de diálogo, porque o PostgreSQL do Docker não usa SSL.
5. Confira os visuais com `conferencia_adventureworks.sql` (seção 7).
6. Arquivo > Salvar como > `powerbi/dashboard_adventureworks.pbix`. Esse é o arquivo de entrega.

**Caminho curto.** O Windows limita caminhos a 260 caracteres e o Desktop não abre o projeto se algum arquivo passar disso. Neste repositório o caminho mais longo fica perto de 200 caracteres a partir de `C:\Users\<usuário>\Workspace\Códigos\Github\`. Clones em pastas muito profundas podem passar do limite.

**Atualização dos dados.** O Airflow atualiza o PostgreSQL, não o arquivo do Power BI. Para ver uma carga nova no dashboard, use Página Inicial > Atualizar no Desktop.

## 5. Como alterar o dashboard

Há dois caminhos. Use um ou outro:

- **Pelo gerador.** Altere tabelas, medidas ou visuais em `gerar_projeto_pbip.py` e execute `python powerbi/gerar_projeto_pbip.py`. O resultado é determinístico: gerar duas vezes produz os mesmos arquivos.
- **Pelo Desktop.** Edite no Power BI Desktop e salve. O Desktop regrava os arquivos do projeto.

O gerador protege as edições feitas no Desktop. Antes de gravar, ele compara os arquivos existentes com o que produziria. Se encontrar diferenças, lista os arquivos "alterados" e "extras" e termina sem mudar nada. Para substituir mesmo assim, descartando as edições, execute `python powerbi/gerar_projeto_pbip.py --sobrescrever`. O cache local do Desktop (pastas `.pbi`, ignoradas pelo Git) e o tema base nunca são alterados pelo gerador.

## 6. Validações realizadas

Validação estrutural (sem abrir o Desktop):

- Os 49 arquivos JSON do projeto (`.pbip`, `.pbir`, `.pbism`, `report.json`, `version.json`, `pages.json`, 4 `page.json` e 37 `visual.json`) foram validados contra os esquemas oficiais publicados pela Microsoft em `github.com/microsoft/json-schemas`: 0 erros. Os esquemas usados foram pbipProperties 1.0.0, report 3.1.0, page 2.1.0, visualContainer 2.5.0, pagesMetadata 1.0.0, versionMetadata 1.0.0 e as definitionProperties do relatório e do modelo semântico.
- O tema próprio foi validado contra o esquema oficial de temas do Power BI (`reportThemeSchema-2.159`, repositório `microsoft/powerbi-desktop-samples`): 0 erros.
- O modelo TMDL foi desserializado e serializado de volta pela biblioteca Microsoft.AnalysisServices.Tabular (TOM 19.118). O resultado foi compat 1567, 6 tabelas, 4 relacionamentos muitos-para-um de direção única, 2 parâmetros, 16 medidas e 40 colunas.
- Cruzamento de referências: todas as colunas e medidas usadas nos 37 visuais e nas medidas existem no modelo, e todas as colunas de ordenação existem.
- O projeto não contém referências a outros bancos além de `Adventureworks`.

Validação no Power BI Desktop 2.157.1354 (26/10/2026):

- **Carga do modelo.** O projeto foi aberto no Desktop e o modelo foi inspecionado, somente leitura, no motor Analysis Services local do Desktop pela biblioteca TOM. Resultado: 6 tabelas, 4 relacionamentos ativos e 16 medidas em estado Ready, 0 erros.
- **Dados.** O Desktop só atualiza a conexão ao PostgreSQL depois que usuário e senha são digitados na interface. Por isso foi usada uma cópia de validação do projeto, idêntica ao projeto real exceto nas consultas de origem: elas foram trocadas pelos mesmos dados do DW incorporados ao arquivo. A atualização dessa cópia pelo motor do Desktop deixou todas as partições e as 40 colunas prontas (incluindo as duas calculadas), sem erros.
- **Medidas × SQL.** As medidas foram consultadas no motor pela biblioteca ADOMD.NET e comparadas com o mesmo cálculo em SQL no DW. Foram 66 comparações sem divergência, cobrindo os 10 KPIs, as medidas de apoio e casos com filtro (crescimento de 2024 por grupo de territórios, participação das categorias em 2024, concentração dos 5 maiores produtos dentro de Bikes e totais por tipo de cliente). Os nomes de mês saíram em português (`jan` a `dez`).
- **Renderização.** As quatro páginas foram exibidas no Desktop com os dados e capturadas: `docs/prints/dashboard_1_visao_executiva.png` a `docs/prints/dashboard_4_territorios_clientes.png`. Os valores exibidos coincidem com os do SQL (por exemplo, 109,85 Mi de receita, 38,18% de crescimento em 2024, 86,17% de participação de Bikes e 17,28% dos cinco maiores produtos).

Não validado:

- abrir o projeto real com a conexão ao PostgreSQL;
- salvar o `.pbix`;
- os cliques de interação (seleção em segmentadores e filtragem cruzada). Eles não foram exercitados porque a validação não usou automação de interface.

## 7. Conferência SQL × DAX no arquivo final

Depois de atualizar o projeto conectado ao PostgreSQL, execute:

```bash
# Git Bash
docker compose exec -T postgres psql -U airflow -d Adventureworks < powerbi/conferencia_adventureworks.sql
# PowerShell
Get-Content powerbi/conferencia_adventureworks.sql | docker compose exec -T postgres psql -U airflow -d Adventureworks
```

Cada consulta corresponde a um visual e traz, em comentário, o valor esperado. Se um visual divergir do SQL, a definição SQL prevalece. Revise primeiro os filtros ativos (segmentadores e seleção cruzada) antes de alterar qualquer medida.
