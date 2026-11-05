# Power BI — dashboard AdventureWorks (Trabalho B)

**Entrega no AVA:** o arquivo `dashboard_adventureworks.pbix`, com os dados já importados, mais a apresentação individual, até 25/11/2026, 18h. O `.pbix` precisa abrir com os dados mesmo sem acesso ao banco. Não há artigo nem link do GitHub no `.pbix`.

Esta pasta contém o dashboard como **projeto Power BI (PBIP)**: o modelo semântico em TMDL e o relatório em PBIR, formatos oficiais que o Power BI Desktop abre diretamente. O `.pbix` de entrega, nesta mesma pasta, foi gerado a partir dele no Desktop (seção 4).

**Situação em 05/11/2026:**

- O modelo carrega no Power BI Desktop 2.157 sem erros.
- As medidas batem com o SQL: 66 comparações, nenhuma divergência.
- As quatro páginas já foram exibidas com os dados do DW (seção 6).
- **`.pbix` salvo em 05/11/2026**, com as 6 tabelas importadas. Com o PostgreSQL do projeto desligado, ele abre com os dados e os 10 KPIs iguais ao SQL (seção 6).

## 1. Estrutura

```
powerbi/
|-- dashboard_adventureworks.pbix                # entrega: o dashboard com os dados importados (abre sem o banco)
|-- dashboard_adventureworks.pbip                # projeto: abrir no Power BI Desktop para atualizar e gerar o .pbix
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

**Fonte.** O modelo importa as tabelas do schema `dw` do banco `Adventureworks`, o Data Warehouse carregado pela DAG `adventureworks_sales_dw`. O professor autorizou usar este DW e os mesmos 10 KPIs do Trabalho A (`docs/conformidade_academica.md`).

| Item | Conteúdo |
|------|----------|
| Parâmetros | `PostgresServidor` = `localhost:5433` (a porta `POSTGRES_PORT` do `.env`) e `PostgresBanco` = `Adventureworks`. Cada tabela é lida com `PostgreSQL.Database(PostgresServidor, PostgresBanco)`. **Nenhuma credencial** fica no projeto |
| Tabelas | `dim_date`, `dim_product`, `dim_customer`, `dim_territory`, `fact_sales` e `etl_control`, em modo **Importação**, com os mesmos nomes e colunas do DW (40 colunas no total) |
| Colunas calculadas | `dim_date[AnoMes]` (`aaaa-mm`, eixo da receita mensal) e `dim_date[NomeMes]` (`jan` a `dez`, ordenado pelo número do mês) |
| Relacionamentos | 4, muitos-para-um, filtro em direção única da dimensão para `fact_sales` |
| Tabela de datas | `dim_date`, marcada pela coluna `full_date`; data/hora automática desativada |
| Medidas | 16: os 10 KPIs (pasta "1. KPIs"), 5 de apoio ("2. Apoio") e a data da última carga ("3. Controle") |

As fórmulas e a correspondência com o SQL estão em `docs/indicadores.md`. Chaves e colunas numéricas da fato ficam ocultas na lista de campos, para que os visuais usem as medidas.

## 3. Relatório

Tela de 1280 × 720. Todas as páginas seguem o mesmo layout:

- título e uma linha de contexto no topo;
- os segmentadores **Ano**, **Grupo de territórios** e **Tipo de cliente** na mesma posição, sincronizados entre as páginas;
- conteúdo abaixo, com o número do KPI no título de cada visual.

| Página | Pergunta | Visuais |
|--------|----------|---------|
| 1. Visão executiva | Qual é o tamanho do negócio e como ele evoluiu? | cartões dos KPIs 01 a 06, receita líquida por mês, última carga do DW |
| 2. Evolução das vendas | Quanto e como as vendas cresceram? | tabela do KPI 07, colunas de pedidos com linha de ticket médio por ano, sazonalidade |
| 3. Produtos e categorias | Onde está a receita? | barras do KPI 08, cartão do KPI 10, taxa de desconto, os 5 produtos de maior receita, matriz de categorias e subcategorias, segmentador de categoria |
| 4. Territórios e clientes | Onde e para quem a empresa vende? | barras do KPI 09, tabela de territórios, pizza e tabela por tipo de cliente |

**Identidade visual.** O tema próprio usa azul-marinho como cor principal e laranja como destaque, fonte Segoe UI, fundo cinza-claro e visuais brancos com borda arredondada. Os rótulos dos campos aparecem em português sem alterar os nomes do modelo.

## 4. Como gerar o `.pbix` de entrega

Conexão conferida neste computador em 05/11/2026:

| Item | Valor |
|------|-------|
| Arquivo a abrir | `powerbi/dashboard_adventureworks.pbip` |
| Servidor | `localhost:5433`; é a porta `POSTGRES_PORT` do `.env` e o PostgreSQL do Docker (o PostgreSQL na 5432 é de outro projeto) |
| Banco | `Adventureworks` |
| Autenticação | **Banco de dados**, com o usuário `POSTGRES_USER` e a senha `POSTGRES_PASSWORD` do arquivo `.env` |
| Tabelas importadas | 6: `dim_date`, `dim_product`, `dim_customer`, `dim_territory`, `fact_sales`, `etl_control` |

**Preparar**

1. Abra o Docker Desktop e, na pasta do projeto, execute `docker compose up -d`. Espere `docker compose ps` mostrar o `postgres` como "healthy" em `127.0.0.1:5433->5432/tcp`. O DW já está carregado no volume do Docker; não é preciso executar a DAG de novo.
2. Dê dois cliques em `powerbi/dashboard_adventureworks.pbip`.

Se o servidor do PostgreSQL mudar, ajuste em Página Inicial > Transformar dados > Editar parâmetros > `PostgresServidor`.

**Importar os dados**

3. Página Inicial > **Atualizar**.
4. Se o Desktop pedir credenciais, escolha **Banco de dados** e informe `POSTGRES_USER` e `POSTGRES_PASSWORD` do `.env`. A senha fica guardada só nas configurações do Power BI deste computador; ela não vai para o `.pbix` nem para o Git.
5. Na janela **"Suporte a Criptografia"** ("Não foi possível conectar-se à fonte de dados usando uma conexão criptografada..."), clique em **OK**. O PostgreSQL local do Docker não tem SSL; essa confirmação vale só para a fonte `localhost:5433`. Não desative a criptografia de outras fontes.
6. Espere a janela de atualização terminar as 6 tabelas.

Se aparecer "Nenhuma conexão pôde ser feita porque a máquina de destino as recusou ativamente", o PostgreSQL não está rodando na porta 5433. Volte ao passo 1.

**Conferir**

7. Página 1, sem filtros: 109,85 Mi; 31.465; 274.914; 3.491,07; 527,51 Mil; 19.119.
8. Percorra as 4 páginas e teste a interatividade com os valores esperados, todos calculados em SQL:

| Ação | Resultado esperado |
|------|--------------------|
| Página 1, Ano = 2024 | receita 43,67 Mi, pedidos 14.244, itens 131.936, ticket 3.065,98, desconto 299,57 Mil, clientes 11.145 |
| Página 2, mantendo Ano = 2024 (segmentador sincronizado) | tabela do KPI 07 só com 2024 e crescimento de 38,18% |
| Página 2, Ano = 2024 e Grupo = Europe | crescimento de 172,10% |
| Página 3, com os segmentadores em "Todos", clicar em "Bikes" no KPI 08 | matriz e taxa de desconto (0,52%) passam a considerar só bicicletas; cartão do KPI 10 = 20,05% |
| Página 4, Grupo = Europe | KPI 09: United Kingdom 38,67%, France 36,55%, Germany 24,78% |

Volte todos os segmentadores para "Todos" antes de salvar.

**Salvar**

9. Arquivo > **Salvar como** > tipo "Arquivos do Power BI (*.pbix)" > `powerbi/dashboard_adventureworks.pbix`. Confira o tipo: salvo como projeto (`*.pbip`), o Desktop cria as pastas `dashboard_adventureworks.pbix.Report` e `dashboard_adventureworks.pbix.SemanticModel`, uma segunda cópia do projeto que não deve ir para o Git.

**Testar sem conexão**

10. Feche o Desktop. Pare o ambiente do projeto com `docker compose stop`; outros bancos do computador não são afetados.
11. Abra o `.pbix` **sem clicar em Atualizar**. Percorra as 4 páginas e os segmentadores: números, gráficos e interações devem funcionar, porque os dados estão dentro do arquivo. Só uma nova atualização precisaria do PostgreSQL.
12. Confira o arquivo no PowerShell. O tamanho deve ser maior que zero, na casa de poucos megabytes, e a data deve ser a do salvamento.

    ```powershell
    Get-Item powerbi\dashboard_adventureworks.pbix | Select-Object Name, Length, LastWriteTime
    ```

13. Volte o ambiente com `docker compose start`.

**Enviar ao GitHub**

O `.pbix` não é enviado sozinho; ele não está no `.gitignore`.

```bash
git add powerbi/dashboard_adventureworks.pbix
git commit -m "Adiciona o dashboard Power BI com os dados importados"
git push
```

O GitHub recusa arquivos acima de 100 MB e avisa acima de 50 MB. Se o arquivo passar disso, use Git LFS ou entregue o `.pbix` só pelo AVA. O `.pbix` leva os dados importados (AdventureWorks, fictícios) e o endereço `localhost:5433`, mas nenhuma senha.

**Em outro computador.** Para apresentar ou editar o `.pbix` basta o Power BI Desktop; não é preciso Docker. Para atualizar os dados, é preciso subir o PostgreSQL e o DW nesse computador (README principal, "Como executar") e informar as credenciais na primeira atualização.

**Caminho curto.** O Windows limita caminhos a 260 caracteres. Neste repositório o caminho mais longo fica perto de 200 caracteres a partir de `C:\Users\<usuário>\Workspace\Códigos\Github\`.

**Cargas novas.** O Airflow atualiza o PostgreSQL, não o `.pbix`. Uma carga nova só aparece depois de Atualizar no Desktop e salvar de novo.

## 5. Como alterar o dashboard

Há dois caminhos; use um ou outro:

- **Pelo gerador.** Altere tabelas, medidas ou visuais em `gerar_projeto_pbip.py` e execute `python powerbi/gerar_projeto_pbip.py`. O resultado é determinístico: gerar duas vezes produz os mesmos arquivos.
- **Pelo Desktop.** Edite no Power BI Desktop e salve. O Desktop regrava os arquivos do projeto.

O gerador protege as edições feitas no Desktop. Antes de gravar, ele compara os arquivos existentes com o que produziria. Se encontrar diferenças, lista os arquivos "alterados" e "extras" e termina sem mudar nada. Para substituir mesmo assim, descartando as edições, use `--sobrescrever`. O cache local do Desktop (pastas `.pbi`, ignoradas pelo Git) e o tema base nunca são alterados pelo gerador.

**O `.pbix` e o projeto PBIP não se sincronizam.** Salvar o `.pbix` (passo 9) não altera os arquivos do projeto, e uma edição feita depois no `.pbix` também não. Se você editar o projeto no Desktop, salve de novo como `.pbix` para que a entrega reflita a edição.

## 6. Validações realizadas

Validação estrutural, sem abrir o Desktop (26/10/2026; refeita em 04/11/2026 depois da troca da porta):

- **Esquemas oficiais.** Os 49 arquivos JSON do projeto foram validados contra os esquemas da Microsoft em `github.com/microsoft/json-schemas`, com 0 erros: `.pbip`, `.pbir`, `.pbism`, `report.json`, `version.json`, `pages.json`, 4 `page.json` e 37 `visual.json`.
- **Tema.** O tema próprio foi validado contra o esquema oficial de temas do Power BI, com 0 erros.
- **Modelo.** O modelo TMDL foi lido e regravado pela biblioteca Microsoft.AnalysisServices.Tabular (TOM): 6 tabelas, 4 relacionamentos, 2 parâmetros, 16 medidas e 40 colunas.
- **Referências.** Todas as colunas e medidas usadas nos visuais e nas medidas existem no modelo.

Validação no Power BI Desktop 2.157 (26/10/2026):

- **Carga do modelo.** O modelo carregou no motor local do Desktop com 16 medidas e 40 colunas em estado Ready e 0 erros.
- **Dados e medidas.** Como a importação pelo PostgreSQL exige a senha digitada na interface, foi usada uma cópia de validação, idêntica ao projeto exceto nas consultas de origem, que traziam os mesmos dados do DW embutidos. Nela, as medidas consultadas pela biblioteca ADOMD.NET bateram com o SQL nas 66 comparações, inclusive em casos com filtro.
- **Renderização.** As quatro páginas foram exibidas com dados e capturadas em `docs/prints/dashboard_1_visao_executiva.png` a `docs/prints/dashboard_4_territorios_clientes.png`.

Conexão (04/11/2026): o Windows conecta ao PostgreSQL acadêmico em `127.0.0.1:5433` com o usuário do `.env`, e o servidor informa SSL desligado. Isso confirma o que a janela de credenciais do passo 4 vai precisar.

Desktop com o projeto real (05/11/2026): o Docker estava desligado quando o aluno recebeu "conexão recusada". Com o PostgreSQL de volta em `localhost:5433`, a importação de `dim_territory` disparada pelo motor do Desktop passou pelas credenciais e chegou ao servidor. Ela parou na janela "Suporte a Criptografia"; o Desktop foi fechado sem salvar.

`.pbix` de entrega (05/11/2026): `dashboard_adventureworks.pbix`, com 2.876.712 bytes, é um pacote PBIX íntegro, com o relatório em PBIR e o modelo com os dados. Uma cópia foi aberta no Desktop com o PostgreSQL do projeto desligado e a porta 5433 fechada. As 6 tabelas estavam em modo Importação com dados (121.317 itens na fato) e as 16 medidas estavam sem erro. Os 10 KPIs saíram iguais ao SQL, e a página aberta exibiu os dados. Nenhuma senha do `.env` aparece no arquivo. O aluno também abriu o `.pbix` sem o banco e viu os dados.

Não validado no `.pbix`: os cliques de interação do passo 8 da seção 4.

## 7. Conferência SQL × DAX no arquivo final

Para comparar qualquer visual com o SQL:

```bash
# Git Bash
docker compose exec -T postgres psql -U airflow -d Adventureworks < powerbi/conferencia_adventureworks.sql
# PowerShell
Get-Content powerbi/conferencia_adventureworks.sql | docker compose exec -T postgres psql -U airflow -d Adventureworks
```

Cada consulta corresponde a um visual e traz, em comentário, o valor esperado. Se um visual divergir do SQL, a definição SQL prevalece. Revise primeiro os filtros ativos (segmentadores e seleção cruzada) antes de alterar qualquer medida.
