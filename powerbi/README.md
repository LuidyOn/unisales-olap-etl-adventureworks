# Power BI — dashboard AdventureWorks (Trabalho B)

**Entrega no AVA:** o arquivo `dashboard_adventureworks.pbix`, com os dados já importados, mais a apresentação individual, até 25/11/2026, 18h. O `.pbix` precisa abrir com os dados mesmo sem acesso ao banco. Não há artigo nem link do GitHub no `.pbix`.

Esta pasta contém o dashboard como **projeto Power BI (PBIP)**: o modelo semântico em TMDL e o relatório em PBIR, formatos oficiais que o Power BI Desktop abre diretamente. O `.pbix` de entrega fica nesta mesma pasta.

**Situação em 05/11/2026 (revisão visual com a identidade Salesiano):**

- O relatório foi refeito: logotipo do Salesiano, barra lateral com navegação e filtros, fundos de página, no máximo quatro cartões por página, KPI 10 em destaque na página 3 e barras no lugar da pizza (seção 3).
- O modelo não mudou: as mesmas 6 tabelas, 4 relacionamentos e 16 medidas.
- **O `.pbix` e o projeto PBIP estão sincronizados**: o `.pbix` traz o mesmo relatório do projeto e os dados importados em 05/11/2026 (seção 4).
- Com o PostgreSQL do projeto desligado, o `.pbix` abre com os dados, os 10 KPIs iguais ao SQL e as quatro páginas exibidas (seção 6).
- Os cliques ainda não foram testados: drill-down, filtros, navegação e o botão "Limpar todos os filtros".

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
|   |-- definition/ report.json, version.json, pages/ (4 páginas, 67 visuais)
|   `-- StaticResources/ RegisteredResources/   TemaSalesiano.json (tema), logo_salesiano_dom_bosco.png,
|                                               fundo_1 a fundo_4 (fundos das páginas, PNG)
|                        SharedResources/BaseThemes/CY26SU08.json (tema base do Power BI)
|-- gerar_projeto_pbip.py                        # gerador do projeto (usa a biblioteca Pillow para os fundos)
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

Tela de 1280 × 720 (16:9). Todas as páginas têm a mesma grade:

- **barra lateral à esquerda:** logotipo, navegação entre as páginas (a página atual fica em azul com um acento vermelho), filtros que valem para todas as páginas (**Ano**, **Grupo de territórios** e **Tipo de cliente**, sincronizados), o botão **Limpar todos os filtros**, a data da última carga do DW e a fonte dos dados;
- **topo:** título da página e a pergunta que ela responde;
- **centro:** no máximo quatro cartões de KPI e os gráficos, com o número do KPI no título de cada visual;
- **coluna da direita, "O que os dados mostram":** três leituras com o período completo e sem filtros, uma decisão possível, o limite da análise e como interagir.

| Página | Pergunta | Cartões (KPI) | Gráficos e tabelas |
|--------|----------|---------------|--------------------|
| 1. Visão executiva | Qual é o tamanho do negócio e como a receita evoluiu? | 01 receita, 02 pedidos, 03 itens, 06 clientes | receita líquida por mês; receita por ano com drill-down ano → trimestre → mês |
| 2. Evolução das vendas | Como as vendas evoluíram e o que mudou em 2024? | 07 crescimento 2024 × 2023, 04 ticket médio | tabela ano a ano do KPI 07; pedidos e ticket médio por ano (drill-down); sazonalidade por mês em cada ano |
| 3. Produtos e categorias | Quais produtos e categorias concentram a receita? | 10 cinco maiores produtos, 05 desconto total, taxa de desconto | barras do KPI 08 com drill-down categoria → subcategoria → produto; os 5 produtos de maior receita; matriz de categorias e subcategorias; filtro de categoria só desta página |
| 4. Territórios e clientes | Onde e para quem a empresa vende? | — | barras do KPI 09 com drill-down grupo → território; barras de receita por tipo de cliente (no lugar da pizza); tabela de lojas e pessoas físicas; tabela dos dez territórios |

**Decisões de layout.**

- **KPI 10.** Ele já existia, mas ficava num cartão pequeno. Agora é o primeiro cartão da página 3, com o título "KPI 10 · 5 maiores produtos", ao lado das barras dos cinco produtos.
- **Pizza.** O gráfico de pizza por tipo de cliente virou barras horizontais com o valor em milhões. A disciplina não aceita pizza e rosca, e comparar comprimentos é mais preciso que comparar ângulos.
- **Cartão do KPI 07.** O crescimento só existe entre dois anos completos. Por isso o cartão fixa 2024 × 2023 com um filtro do próprio visual e ignora o filtro de ano da barra lateral (interação "sem filtro"). Os filtros de grupo e de tipo de cliente continuam valendo: com Grupo = Europe, o cartão mostra +172,10%.
- **Tabelas.** As colunas crescem até ocupar a largura do visual, sem tabelas pequenas isoladas em áreas grandes.
- **Estado inicial.** O arquivo abre na página 1, com todos os filtros em "Todos".

**Identidade visual Salesiano.** O tema `TemaSalesiano.json` usa o azul `#2857A4` e o vermelho `#ED3239`, amostrados do logotipo fornecido pelo aluno. O azul é a cor dos dados. O vermelho aparece só como acento (linhas finas e a página atual na navegação), para não ser lido como "resultado ruim".

O logotipo (`logo_salesiano_dom_bosco.png`) é o arquivo original, recortado só nas margens transparentes, sem redimensionar. Ele entra num visual de imagem com dimensionamento "Ajustar", que não distorce.

**Fundos das páginas.** Cada página tem um fundo PNG de 2560 × 1440 com os painéis brancos, a barra lateral e a coluna de leitura. O gerador desenha esses painéis a partir das mesmas coordenadas dos visuais, então o fundo sempre coincide com os gráficos.

O fundo entra na propriedade **plano de fundo da página (canvas)**, não no papel de parede externo. Ele vai junto com a cor de fundo e é esticado para ocupar a página inteira. Como a imagem tem a mesma proporção 16:9 da página, nada é distorcido. Os visuais ficam com fundo transparente e sem borda.

## 4. Como gerar o `.pbix` de entrega

**Como o `.pbix` atual foi feito (05/11/2026).** A revisão visual não mudou o modelo nem os dados, só o relatório. Por isso o `.pbix` atual foi montado a partir do `.pbix` validado anterior, que o aluno salvou no Desktop: trocou-se apenas a parte `Report/` pelo relatório deste projeto. O modelo com os dados (`DataModel`) foi copiado byte a byte.

A parte `SecurityBindings`, criptografada pelo Windows para o usuário que salvou o arquivo, ficou de fora. Ela está atrelada ao conteúdo anterior, e com ela o Desktop recusava o arquivo. Sem ela, o arquivo abre normalmente e o Desktop a recria no próximo salvamento.

O resultado foi aberto sem o banco e conferido (seção 6). O caminho padrão para gerar o `.pbix` do zero continua sendo o do Desktop, descrito abaixo.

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

7. Página 1, sem filtros: 109,85 Mi; 31.465; 274.914; 19.119. Página 2: 38,18% e 3.491,07. Página 3: 17,28%, 527,51 Mil e 0,48%.
8. Percorra as 4 páginas e teste a interatividade com os valores esperados, todos calculados em SQL:

| Ação | Resultado esperado |
|------|--------------------|
| Página 1, Ano = 2024 | receita 43,67 Mi, pedidos 14.244, itens 131.936, clientes 11.145 |
| Página 2, mantendo Ano = 2024 (filtro sincronizado) | tabela do KPI 07 só com 2024 e crescimento de 38,18%; ticket médio 3.065,98; o cartão do KPI 07 continua em 38,18% com qualquer ano |
| Página 2, Ano = 2024 e Grupo = Europe | crescimento de 172,10% (cartão e tabela) |
| Página 1, gráfico por ano, seta ↓ do cabeçalho e depois ↑ | desce de ano para trimestre e mês e volta (drill-down e drill-up) |
| Página 3, com os filtros em "Todos", clicar em "Bikes" no KPI 08 | matriz e taxa de desconto (0,52%) passam a considerar só bicicletas; cartão do KPI 10 = 20,05% |
| Página 3, desconto com Ano = 2024 | desconto total 299,57 Mil |
| Página 4, Grupo = Europe | tabela dos territórios: United Kingdom 38,67%, France 36,55%, Germany 24,78%; o KPI 09 mostra o mesmo depois de descer ao nível território |
| Qualquer página, **Limpar todos os filtros** (no modo de edição do Desktop, Ctrl+clique) | os filtros voltam a "Todos" em todas as páginas |
| Navegação da barra lateral (Ctrl+clique no modo de edição) | abre a página escolhida, que fica destacada em azul |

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

- **Pelo gerador.** Altere tabelas, medidas ou visuais em `gerar_projeto_pbip.py` e execute `python powerbi/gerar_projeto_pbip.py`. O resultado é determinístico: gerar duas vezes produz os mesmos arquivos. Os fundos das páginas são desenhados pelo próprio gerador com a biblioteca Pillow (`python -m pip install pillow`), a partir das posições dos visuais. Ao mudar um visual de lugar, o fundo acompanha.
- **Pelo Desktop.** Edite no Power BI Desktop e salve. O Desktop regrava os arquivos do projeto.

O gerador protege as edições feitas no Desktop. Antes de gravar, ele compara os arquivos existentes com o que produziria. Se encontrar diferenças, lista os arquivos "alterados" e "extras" e termina sem mudar nada. Para substituir mesmo assim, descartando as edições, use `--sobrescrever`. O cache local do Desktop (pastas `.pbi`, ignoradas pelo Git), o tema base e o logotipo nunca são alterados pelo gerador.

**O `.pbix` e o projeto PBIP não se sincronizam sozinhos.** Em 05/11/2026 eles têm o mesmo relatório e o mesmo modelo. Mas salvar o `.pbix` não altera os arquivos do projeto, e uma edição feita depois no `.pbix` também não. Se você editar o projeto, gere de novo o `.pbix` (passos 1 a 9) para que a entrega reflita a edição.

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

Revisão visual (05/11/2026):

- **Esquemas.** Os 79 arquivos JSON do projeto passaram, com 0 erros, nos esquemas oficiais da Microsoft. Os arquivos do relatório também passaram nos esquemas que o próprio Power BI Desktop 2.157 traz embutidos (`visualContainer` 2.12.0, `report` 3.3.0). O tema passou no esquema de temas do Desktop, também com 0 erros.
- **Modelo.** O gerador produziu o modelo (TMDL) e as medidas sem nenhuma diferença em relação à versão anterior.
- **`.pbix` final** (2.932.339 bytes). Foi aberto no Desktop com o PostgreSQL do projeto parado e a porta 5433 fechada. As 6 tabelas estavam em Importação, com as mesmas contagens do DW (121.317 itens na fato) e as 16 medidas sem erro. Pela ADOMD.NET, os 10 KPIs saíram iguais ao SQL: 109.846.381,39; 31.465; 274.914; 3.491,07; 527.507,93; 19.119; 38,18% (2024); Bikes 86,17%; Southwest 22,02%; 17,28%.
- **Páginas.** As quatro páginas foram exibidas com os dados e capturadas em `docs/prints/dashboard_1_visao_executiva.png` a `dashboard_4_territorios_clientes.png`. A página 1 veio do `.pbix` final; as outras, de cópias de teste com o mesmo relatório e os mesmos dados, abertas na página correspondente.
- **Segredos.** Nenhum dos segredos do `.env` aparece no `.pbix`, no relatório nem no gerador.

Com a janela do Desktop pequena (a página a cerca de 77% do tamanho), a receita mensal e a tabela dos dez territórios mostram barra de rolagem. Na tela inteira, cabem sem rolagem.

Não validado: os cliques do passo 8 da seção 4. Isso inclui drill-down e drill-up, os filtros cruzados, a navegação, o botão de limpar filtros e o cartão do KPI 07 ignorando o filtro de ano. Eles estão definidos no relatório, mas não foram acionados, porque não há automação de interface.

## 7. Conferência SQL × DAX no arquivo final

Para comparar qualquer visual com o SQL:

```bash
# Git Bash
docker compose exec -T postgres psql -U airflow -d Adventureworks < powerbi/conferencia_adventureworks.sql
# PowerShell
Get-Content powerbi/conferencia_adventureworks.sql | docker compose exec -T postgres psql -U airflow -d Adventureworks
```

Cada consulta corresponde a um visual e traz, em comentário, o valor esperado. Se um visual divergir do SQL, a definição SQL prevalece. Revise primeiro os filtros ativos (segmentadores e seleção cruzada) antes de alterar qualquer medida.
