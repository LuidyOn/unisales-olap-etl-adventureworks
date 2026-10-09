# Power BI — projeto PBIP, artefatos e roteiro

**Situação em 09/10/2026 (Marco 3.1):** o dashboard existe como **projeto Power BI (PBIP) implementado em arquivos**: modelo semântico em TMDL e relatório em PBIR, gerados por `gerar_projeto_pbip.py`, validados contra os esquemas oficiais da Microsoft e pela biblioteca TOM, e **carregados pelo Power BI Desktop 2.157**: ao abrir o `.pbip`, o Desktop iniciou seu motor Analysis Services local e carregou as 12 tabelas, os 9 relacionamentos e as 41 medidas sem nenhum erro (detalhes em "Validações já realizadas", abaixo). O que ainda **não** foi verificado é a parte visual: a sessão do Windows estava bloqueada durante o teste, portanto a renderização das 7 páginas, os segmentadores e os números dos visuais não foram inspecionados, e os dados ainda não foram atualizados (exige usuário e senha do PostgreSQL). O arquivo `.pbix` ainda não existe: ele é produzido ao abrir o projeto no Desktop, atualizar os dados e salvar como `.pbix`. Estado, portanto: **implementado em arquivos, modelo carregado pelo Desktop, visuais e dados pendentes de validação no Power BI Desktop**.

## 0. Projeto PBIP

```
powerbi/
|-- dashboard_adventureworks_b3.pbip               # abrir este arquivo no Power BI Desktop
|-- dashboard_adventureworks_b3.SemanticModel/     # modelo semântico (TMDL)
|   |-- definition.pbism
|   `-- definition/ (database, model, expressions, relationships, cultures, tables/*.tmdl)
|-- dashboard_adventureworks_b3.Report/            # relatório (PBIR)
|   |-- definition.pbir
|   |-- definition/ (report.json, version.json, pages/pages.json, pages/<pagina>/page.json, visuals/<visual>/visual.json)
|   `-- StaticResources/SharedResources/BaseThemes/CY24SU10.json
`-- gerar_projeto_pbip.py                          # gerador (fonte de verdade das definições)
```

| Componente | Conteúdo implementado |
|------------|-----------------------|
| Modelo (TMDL) | 12 tabelas em modo Importação: `dim_date` (+ coluna calculada `AnoMes`), `dim_product`, `dim_customer`, `dim_territory`, `fact_sales`, `etl_control_aw`, `dim_empresa`, `dim_data`, `fact_financeiro_anual`, `fact_cotacao_diaria`, `vw_indicadores_anuais`, `etl_control_b3`; 90 colunas tipadas; `dim_date` e `dim_data` marcadas como tabelas de datas; nomes de mês ordenados pelo número do mês; chaves ocultas |
| Parâmetros M | `PostgresServidor` (`localhost:5432`), `PostgresBancoAdventureWorks` (`Adventureworks`), `PostgresBancoB3` (`b3`); cada partição é `PostgreSQL.Database(PostgresServidor, <banco>)` + navegação ao objeto `dw.<tabela>` + tipos explícitos. **Nenhuma credencial** fica no projeto: o Desktop pede usuário e senha na primeira atualização |
| Relacionamentos | 9, todos muitos-para-um e filtro em direção única: `fact_sales` → 4 dimensões; `fact_financeiro_anual` e `fact_cotacao_diaria` → `dim_empresa` e `dim_data`; `vw_indicadores_anuais` → `dim_empresa` (por `ticker`) |
| Medidas DAX | 41 (16 AdventureWorks, 25 B3), com descrição, pasta de exibição (`01 Indicadores`, `02 Apoio`, `03 Controle`) e formato; mesmas fórmulas dos arquivos `medidas_*.dax` |
| Páginas (PBIR) | 7 páginas e 49 visuais: cartões, gráficos de linha/colunas/barras, rosca, matrizes, tabelas e segmentadores, com títulos, conforme a seção 4 deste documento |

### Os dez KPIs do AdventureWorks no dashboard

O enunciado do Trabalho B penaliza indicadores redundantes. Os dez KPIs em SQL (`sql/03_kpis.sql`) continuam inalterados; no dashboard, os quatro últimos (que em SQL são a receita segmentada por período, categoria, território e produto) ganharam **medidas próprias e distintas**, sem alterar nenhuma definição existente: KPI 07 → `Crescimento Anual da Receita` (sobre a série mensal/anual), KPI 08 → `Participação na Receita (Categoria)`, KPI 09 → `Participação na Receita (Território)`, KPI 10 → `Receita Top 5 Produtos` e `Participação dos Top 5 Produtos`. Com as seis medidas básicas, são dez indicadores comerciais distintos, todos conferíveis em `conferencia_adventureworks.sql`.

### Como abrir e concluir

1. Containers no ar (`docker compose up -d`).
2. Abrir `powerbi/dashboard_adventureworks_b3.pbip` no Power BI Desktop (versão 2.157 ou superior; em Opções > Recursos em versão prévia, mantenha habilitados "Power BI Project (.pbip)", "TMDL" e "PBIR", se a versão ainda os listar como prévia).
3. Página Inicial > Atualizar: informar usuário e senha do PostgreSQL (`POSTGRES_USER`/`POSTGRES_PASSWORD` do `.env`) com nível de privacidade "Organizacional" ou "Público" para as duas fontes; se houver erro de SSL, desmarcar "Criptografar conexões" na caixa de diálogo de credenciais.
4. Conferir os visuais com as consultas de `conferencia_*.sql` (seção 5).
5. Salvar (`Ctrl+S`) para que o Desktop grave o projeto no formato dele e, em seguida, Arquivo > Salvar como > `powerbi/dashboard_adventureworks_b3.pbix` para a entrega.
6. Para alterar o servidor ou os bancos: Transformar dados > Editar parâmetros.

Depois de editar no Desktop, não execute `gerar_projeto_pbip.py` de novo sem transportar as alterações para ele: o gerador sobrescreve os arquivos.

### Validações já realizadas

- Esquemas oficiais: todos os arquivos JSON (`.pbip`, `.pbir`, `.pbism`, `report.json`, `version.json`, `pages.json`, 7 `page.json`, 49 `visual.json`) validados contra os esquemas de `github.com/microsoft/json-schemas` (pbipProperties 1.0.0, report 3.1.0, page 2.1.0, visualContainer 2.5.0, pagesMetadata 1.0.0, versionMetadata 1.0.0, semanticModel definitionProperties 1.0.0): 0 erros.
- Biblioteca TOM (Microsoft.AnalysisServices.Tabular 19.118): modelo TMDL desserializado com 12 tabelas, 9 relacionamentos, 3 expressões, 41 medidas e 90 colunas; serialização de ida e volta sem erros.
- Cruzamento das 49 definições de visual com o modelo: todas as colunas e medidas referenciadas existem.
- Power BI Desktop 2.157.1354 (Microsoft Store), em 09/10/2026 às 18h38: o `.pbip` foi aberto por linha de comando; o processo permaneceu ativo, com a janela principal intitulada `dashboard_adventureworks_b3` e sem nenhuma caixa de diálogo de erro; o Desktop iniciou o motor Analysis Services local (`msmdsrv.exe` 17.0.83.18) e carregou o modelo. A inspeção do motor, somente leitura, feita com a biblioteca TOM pela porta local, retornou:

  ```
  Banco: e5c828db-5f05-425a-aec0-a8fc3d397787 | compat=1606 | cultura=pt-BR | tabelas=12 | relacionamentos=9 | expressoes=3
  coluna calculada AnoMes: estado=Ready tipo=String expr=FORMAT ( [full_date], "yyyy-MM" )
  estados das medidas: Ready=41
  estados das colunas: Ready=90
  TOTAIS: colunas=90 medidas=41 erros=0
  ```

  Os 9 relacionamentos apareceram como `Many:One`, filtro em direção única e ativos; o Desktop eleva o nível de compatibilidade de 1567 para 1606 em memória; as partições ficam em `NoData` até a primeira atualização. O Desktop foi fechado em seguida sem pedir para salvar e sem alterar os arquivos do projeto.
- Não validado: renderização das páginas e dos visuais, comportamento dos segmentadores, atualização dos dados e conferência numérica DAX × SQL. A sessão do Windows estava bloqueada durante o teste; essas verificações dependem de abrir o Desktop com a tela visível e informar as credenciais.

| Arquivo | Conteúdo |
|---------|----------|
| `powerbi/medidas_adventureworks.dax` | Medidas DAX do domínio 1 (KPIs 01 a 10 e apoio ao storytelling) |
| `powerbi/medidas_b3.dax` | Medidas DAX do domínio 2 (dez indicadores financeiros e cotações) |
| `powerbi/conferencia_adventureworks.sql` | Consultas SQL com os valores que as medidas devem reproduzir (domínio 1) |
| `powerbi/conferencia_b3.sql` | Consultas SQL com os valores que as medidas devem reproduzir (domínio 2) |
| `docs/powerbi_preparacao.md` | Conexão, tabelas, relacionamentos e limitações (visão geral) |
| `docs/storytelling.md` | Perguntas de negócio, resultados reais, interpretação e decisões para a apresentação |

Nome sugerido do arquivo final: `powerbi/dashboard_adventureworks_b3.pbix`.

## 1. Pré-requisitos

1. Containers no ar: `docker compose up -d` (PostgreSQL publicado em `localhost:5432`, somente para o próprio computador).
2. Usuário e senha do PostgreSQL: `POSTGRES_USER` e `POSTGRES_PASSWORD` do arquivo `.env` (não versionado).
3. Power BI Desktop com o conector "Banco de dados PostgreSQL" (incluído nas versões recentes). Se a conexão falhar por SSL, em Arquivo > Opções e configurações > Configurações da fonte de dados > Editar permissões, desmarque "Criptografar conexões".
4. Modo de conexão: **Importação** nas duas fontes (volumes pequenos; sem gateway).

## 2. Importação das tabelas (Página Inicial > Obter dados > Banco de dados PostgreSQL)

**Fonte 1 — servidor `localhost:5432`, banco `Adventureworks`:** marcar `dw.dim_date`, `dw.dim_product`, `dw.dim_customer`, `dw.dim_territory`, `dw.fact_sales`, `dw.etl_control`.

**Fonte 2 — servidor `localhost:5432`, banco `b3`:** marcar `dw.dim_empresa`, `dw.dim_data`, `dw.fact_financeiro_anual`, `dw.fact_cotacao_diaria`, `dw.vw_indicadores_anuais`, `dw.etl_control`.

Como as duas fontes têm tabelas com nomes repetidos (`etl_control`) e as dimensões de data têm nomes parecidos, renomeie no Power Query (clique direito > Renomear) antes de carregar: `etl_control` do banco b3 para `etl_control_b3` e, se preferir, prefixe as tabelas B3 com `b3_` (os arquivos `.dax` usam os nomes originais; ajuste os nomes nas medidas se renomear). Não importar as tabelas `stg.*`.

No Power Query, confira os tipos: `date_key`/`data_key` como número inteiro, `full_date`/`data` como data, valores monetários como número decimal fixo (AdventureWorks) ou decimal (B3), percentuais da view como decimal.

## 3. Modelagem (exibição de modelo)

### Relacionamentos (todos 1:N, direção única, da dimensão para a fato)

| Lado 1 | Lado N |
|--------|--------|
| `dim_date[date_key]` | `fact_sales[date_key]` |
| `dim_product[product_key]` | `fact_sales[product_key]` |
| `dim_customer[customer_key]` | `fact_sales[customer_key]` |
| `dim_territory[territory_key]` | `fact_sales[territory_key]` |
| `dim_empresa[empresa_key]` | `fact_financeiro_anual[empresa_key]` |
| `dim_empresa[empresa_key]` | `fact_cotacao_diaria[empresa_key]` |
| `dim_data[data_key]` | `fact_financeiro_anual[data_key]` |
| `dim_data[data_key]` | `fact_cotacao_diaria[data_key]` |
| `dim_empresa[ticker]` | `vw_indicadores_anuais[ticker]` |

Não crie relacionamentos entre os dois domínios nem entre as duas fatos do B3. As tabelas `etl_control` ficam sem relacionamento (só alimentam cartões de "última carga").

### Configurações

- Marcar `dim_date` como tabela de datas pela coluna `full_date` e `dim_data` pela coluna `data`; desativar "Data/hora automática" (Opções > Carregamento de dados).
- Ordenar `dim_date[month_name]` por `dim_date[month]` e `dim_data[nome_mes]` por `dim_data[mes]` (Ferramentas de coluna > Classificar por coluna).
- Ocultar as colunas `*_key` das fatos e das dimensões (não são usadas em visuais).
- Formatar: `net_amount`, `gross_amount`, `discount_amount`, `unit_price` como moeda com 2 casas; colunas `*_mi` e medidas "(R$ mi)" como número com separador de milhar e 2 casas; medidas percentuais como porcentagem com 2 casas; `fechamento_ajustado` como número com 2 casas.

### Medidas

Modelagem > Nova medida; colar uma medida por vez a partir de `powerbi/medidas_adventureworks.dax` (criar na tabela `fact_sales`) e `powerbi/medidas_b3.dax` (criar na tabela `fact_financeiro_anual`; as de cotação podem ficar em `fact_cotacao_diaria`). Cada bloco do arquivo traz nome, fórmula, unidade, descrição, tabelas envolvidas e comportamento com filtros. Formate as medidas "(%)"/razões como porcentagem (elas devolvem frações).

## 4. Páginas, visuais e segmentadores

Identidade visual sugerida: tema padrão do Power BI com uma cor por domínio (azul para AdventureWorks, verde para B3), títulos curtos no topo de cada página, cartões na faixa superior e segmentadores à esquerda. Evitar gráficos redundantes: um visual por pergunta.

| Página | Pergunta | Visuais (campos) | Segmentadores |
|--------|----------|------------------|---------------|
| 1. Visão comercial (AW) | Como evoluíram as vendas? | Cartões: Receita Líquida, Total de Pedidos, Itens Vendidos, Ticket Médio, Desconto Total, Clientes Distintos (KPIs 01 a 06). Gráfico de linhas: Receita Líquida por `dim_date[year]` > `month_name` (KPI 07). Gráfico de colunas: Total de Pedidos por `year`. Cartão: Última Carga do DW | `dim_date[year]`, `dim_territory[territory_group]`, `dim_customer[customer_type]` |
| 2. Produtos e categorias (AW) | Quais produtos e categorias geram mais receita? | Gráfico de barras: Receita Líquida por `dim_product[category_name]` com rótulo Participação na Receita (Categoria) (KPI 08). Gráfico de barras: Receita Líquida por `dim_product[product_name]` com filtro de visual "N principais = 5 por Receita Líquida" (KPI 10). Matriz: `category_name` > `subcategory_name` com Receita Líquida, Itens Vendidos, Taxa de Desconto | `dim_date[year]`, `dim_product[category_name]` |
| 3. Territórios e clientes (AW) | Há diferenças entre territórios e tipos de cliente? | Gráfico de barras: Receita Líquida por `dim_territory[territory_name]` com Participação na Receita (Território) (KPI 09). Mapa ou matriz: `territory_group` × `year` com Receita Líquida. Gráfico de rosca: Receita Líquida por `dim_customer[customer_type]`. Tabela: `customer_type` com Total de Pedidos, Clientes Distintos, Ticket Médio | `dim_date[year]`, `dim_territory[territory_group]` |
| 4. Panorama financeiro (B3) | Qual empresa é mais rentável e endividada no exercício? | Segmentador de exercício (seleção única). Matriz: `dim_empresa[ticker]` nas linhas e as colunas `roe_pct`, `roa_pct`, `margem_liquida_pct`, `margem_operacional_pct`, `endividamento_geral_pct`, `receita_liquida_mi`, `lucro_liquido_mi` da view. Gráfico de barras: ROE por ticker. Gráfico de barras: Endividamento Geral por ticker. Gráfico de barras agrupadas: Margem Líquida e Margem Operacional por ticker | `vw_indicadores_anuais[exercicio]` (único), `dim_empresa[setor]` |
| 5. Evolução financeira (B3) | Como receita, lucro e indicadores de uma empresa evoluíram? | Segmentador de empresa (seleção única). Gráfico de colunas agrupadas: Receita Líquida (R$ mi) e Lucro Líquido (R$ mi) por `fact_financeiro_anual[exercicio]`. Gráfico de colunas: Crescimento da Receita e Crescimento do Lucro por exercício. Tabela: exercício com ROE, ROA, Margem Líquida, Margem Operacional, Endividamento Geral, Variação do Lucro (R$ mi) | `dim_empresa[ticker]` (único) |
| 6. Cotações (B3) | Como o preço ajustado se comportou no período? | Segmentador de empresa (seleção única) e de intervalo de datas em `dim_data[data]`. Gráfico de linhas: Fechamento Ajustado (R$) por `dim_data[data]` (hierarquia ano > mês > dia). Cartões: Primeiro Fechamento, Último Fechamento, Variação da Cotação, Pregões. Tabela: `dim_data[ano]` com Primeiro Fechamento, Último Fechamento e Variação da Cotação (KPI 10 por ano) | `dim_empresa[ticker]` (único), `dim_data[data]` (intervalo) |
| 7. Sobre os dados | De onde vêm os dados e quando foram atualizados? | Cartões: Última Carga do DW (AdventureWorks), Última Carga do DW e Último Pregão Carregado (B3). Caixa de texto com fontes (AdventureWorks, CVM, Yahoo Finance), granularidades e limitações (seção 4 de `docs/powerbi_preparacao.md`) | nenhum |

Interações: nas páginas 5 e 6 o segmentador de empresa deve ser de seleção única (as razões e a variação da cotação exigem uma empresa); sincronize o segmentador de empresa entre as páginas 4, 5 e 6 (Exibição > Sincronizar segmentações). Nas páginas 1 a 3, mantenha a interação padrão (realce cruzado) e sincronize o segmentador de ano. O filtro "N principais" do KPI 10 deve ficar no nível do visual, para não afetar os demais.

## 5. Conferência SQL × DAX

Depois de carregar o modelo, execute as consultas de `powerbi/conferencia_adventureworks.sql` e `powerbi/conferencia_b3.sql` (com `docker compose exec postgres psql -U airflow -d <banco> -f /powerbi/...` após montar a pasta, ou colando as consultas em qualquer cliente SQL) e compare com cartões e tabelas sem filtros. Valores obtidos na carga real de 09/10/2026:

| Medida (sem filtros) | Valor esperado |
|----------------------|----------------|
| Receita Líquida (AW) | 109.846.381,39 |
| Total de Pedidos (AW) | 31.465 |
| Itens Vendidos (AW) | 274.914 |
| Ticket Médio (AW) | 3.491,07 |
| Desconto Total (AW) | 527.507,93 |
| Clientes Distintos (AW) | 19.119 |
| Crescimento Anual da Receita (AW), ano 2024 selecionado | 38,18% |
| ROE PETR4 2025 (B3) | 26,49% |
| Endividamento Geral SMFT3 2025 (B3) | 73,66% |
| Crescimento da Receita SMFT3 2025 (B3) | 29,77% |
| Variação da Cotação MGLU3, ano 2025 (B3) | 50,38% |
| Variação da Cotação PETR4, 02/01/2023 a 09/10/2026 (B3) | 359,73% |

Se uma medida divergir do SQL, a definição SQL prevalece: revise o contexto de filtro da medida (segmentadores ativos, tabela de datas, seleção única) antes de alterar qualquer fórmula.

## 6. Atualização dos dados

As DAGs do Airflow atualizam o PostgreSQL automaticamente (cotações nos dias úteis às 19h; demonstrações às segundas às 7h; AdventureWorks por disparo manual). **Isso não atualiza o modelo importado**: no Power BI Desktop use Página Inicial > Atualizar com os containers no ar. Atualização agendada exigiria publicar no serviço Power BI com um gateway, o que está fora do escopo.

## 7. Roteiro de apresentação

A ordem das páginas acompanha `docs/storytelling.md`: visão comercial (evolução), produtos, territórios e clientes, panorama financeiro por exercício, evolução de uma empresa, cotações e, por fim, a página sobre os dados.
