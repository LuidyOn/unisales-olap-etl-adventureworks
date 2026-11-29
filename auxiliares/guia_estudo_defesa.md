# Guia de estudo e de defesa — OLAP e ETL AdventureWorks

Este guia serve para estudar o projeto e preparar a apresentação de cerca de cinco minutos. Ele é um roteiro: o estudo e o ensaio são seus, e nada aqui registra que eles já aconteceram. Leia com os arquivos abertos ao lado e explique cada parte em voz alta, com as suas palavras.

## 1. O trabalho em uma frase

Um banco de vendas feito para registrar pedidos (AdventureWorks OLTP) é transformado, todos os dias, em um Data Warehouse feito para responder perguntas (Star Schema), por uma carga que só processa o que mudou (ETL incremental no Airflow).

```text
AdventureWorks OLTP        Airflow: DAG adventureworks_sales_dw               Data Warehouse
(nove tabelas, banco   →   prepare_staging → extract_incremental →        →   schema dw: fact_sales
 Adventureworks)           load_dimensions → load_fact_sales →                + quatro dimensões
                           validate_load → update_watermark                   ↓
                           (staging: stg.sales_incremental)                   dez KPIs em sql/03_kpis.sql
```

Tudo roda em Docker: PostgreSQL 16 e Apache Airflow 3.3.1.

## 2. Onde está cada coisa

| Arquivo | O que faz | O que saber dizer |
|---|---|---|
| `docker-compose.yml` e `.env` | Sobem o PostgreSQL e os serviços do Airflow | O `.env` tem senhas e chaves e não vai para o Git; `.env.example` é o modelo |
| `scripts/prepare_adventureworks.py` | Baixa os arquivos públicos da Microsoft e ajusta o formato dos CSVs | Só é usado uma vez, para criar a origem; a carga diária não lê CSV |
| `scripts/configure_airflow_connection.py` | Cadastra a conexão `adventureworks_db` no Airflow | A DAG usa essa conexão; usuário e senha vêm do `.env` |
| `sql/00_validate_source.sql` | Confere as nove tabelas da origem | Roda antes da primeira carga |
| `sql/01_create_dw.sql` | Cria a fato, as quatro dimensões e a tabela de controle | Pode rodar várias vezes sem erro (`IF NOT EXISTS`) |
| `sql/02_create_staging.sql` | Cria e esvazia a staging | A staging guarda só o lote da execução atual |
| `dags/adventureworks_sales_dw.py` | A DAG: os SQLs da carga e uma função por task | Seções 3 e 4 deste guia |
| `sql/03_kpis.sql` | As dez consultas dos indicadores | Seção 6 |
| `sql/04_validation.sql` | Conferências depois da carga | A última consulta compara origem e fato |
| `docs/artigo_olap_etl_adventureworks.docx` | O artigo | É a versão escrita desta mesma explicação |

## 3. A DAG, task por task

| Task | O que faz |
|---|---|
| `prepare_staging` | Garante que as tabelas do DW existem e esvazia a staging |
| `extract_incremental` | Lê a marca em `dw.etl_control` e copia para a staging só os itens novos ou alterados |
| `load_dimensions` | Grava data, produto, cliente e território |
| `load_fact_sales` | Calcula bruto, desconto e líquido, busca as chaves das dimensões e grava a fato |
| `validate_load` | Roda cinco conferências que precisam dar zero; se alguma não der, a task falha |
| `update_watermark` | Avança a marca para a maior data já carregada na fato |

Três ideias que sustentam o código:

- As tasks são encadeadas com `>>`. Se uma falha, as seguintes não rodam e **a marca não avança**.
- Produto, cliente, território e fato gravam com `ON CONFLICT ... DO UPDATE`. A dimensão de data ignora datas já existentes com `DO NOTHING`. A última task atualiza o controle. Repetir a carga não duplica linhas.
- A DAG roda todo dia às 06h de São Paulo (`schedule="0 6 * * *"`), uma execução por vez.

## 4. A carga incremental, passo a passo

**A marca (watermark).** É uma data guardada em `dw.etl_control`: até onde a carga já chegou.

**A data de cada item.** Um item de pedido depende de nove tabelas (item, pedido, produto, subcategoria, categoria, cliente, pessoa, loja e território). A data de modificação do item é a **maior** entre as datas dessas tabelas (`GREATEST`). Assim, se o nome de um produto muda, os itens desse produto voltam a ser processados.

**O problema de comparar só com “maior que”.** Dois casos escapam:

1. um registro alterado com a data **igual** à da marca;
2. uma transação que só foi confirmada depois que a carga já tinha passado.

**Por que não basta trocar por “maior ou igual”.** Nesta base, todos os clientes têm a mesma data de modificação e todas as lojas, outra. Por isso a data dos itens tem só dois valores: 60.398 itens com um e 60.919 com o outro, que é igual à marca. Com “maior ou igual”, toda execução leria de novo 60.919 itens.

**A solução usada.** A extração faz duas coisas:

1. lê itens com data estritamente posterior a **um dia antes da marca**. Um dia é o intervalo previsto entre as cargas.
2. com `EXCEPT`, **tira dessa lista os itens que já estão idênticos no DW**.

Em uma frase: *pego o que mudou há pouco na origem e retiro o que já está igual no DW; o que sobra é o que preciso gravar.*

Detalhes que completam a regra:

- Uma linha da fato com valor calculado errado não conta como “já está igual”; ela é extraída e regravada.
- A marca passa a ser a maior data já carregada na fato e nunca volta para trás.
- Sem marca (primeira carga, ou marca zerada de propósito), a extração compara **toda** a origem com o DW. É a carga inicial e também o procedimento de recuperação.

**As oito execuções do artigo (Tabela 1).** Feitas em 23/11/2026 em uma pilha de teste, não no seu ambiente:

| Execução | O que foi feito | Itens extraídos | O que ela prova |
|---|---|---|---|
| 1 | Carga inicial | 121.317 | Tudo chega ao DW |
| 2 | Nada mudou | 0 | Não reprocessa à toa |
| 3 | Um item alterado com data igual à marca | 1 | O caso que o “maior que” perdia |
| 4 | Um produto renomeado | 5 | Mudança em dimensão reprocessa os itens do produto, sem trocar a chave |
| 5 | Linha da fato adulterada de propósito | 0 | A validação falha e a marca não avança |
| 6 | Marca zerada | 1 | A recuperação regrava só o que estava errado |
| 7 | Três itens alterados | 3 | Um lote normal |
| 8 | Valores originais devolvidos | 9 | Os dez KPIs voltam a ser idênticos aos da carga inicial |

## 5. O modelo dimensional

- **Processo de negócio:** venda.
- **Grão (granularidade):** uma linha da fato = um item de pedido. Por isso o número de pedidos usa `COUNT(DISTINCT sales_order_id)`.
- **Fato `dw.fact_sales`:** quantidade, preço, fração de desconto e os três valores calculados: bruto = quantidade × preço; desconto = bruto × fração; líquido = bruto − desconto.
- **Dimensões:** `dim_date` (quando), `dim_product` (o quê), `dim_customer` (quem), `dim_territory` (onde).
- **Chaves.** Produto, cliente e território têm chaves substitutas (`*_key`) e naturais (`*_id`, únicas). A substituta liga a fato à dimensão. A natural identifica a linha para o UPSERT. Em data, `date_key` deriva de `full_date` no formato AAAAMMDD.
- **Por que estrela:** as dimensões ligam direto na fato; produto, subcategoria e categoria ficam juntos em `dim_product`. Menos junções, consultas mais curtas.
- **`dw.etl_control`:** não é dimensão; é a tabela de controle da carga.

## 6. Os dez KPIs

| KPI | Como é calculado | Resultado |
|---|---|---|
| 01 Receita líquida | soma de `net_amount` | US$ 109.846.381,39 |
| 02 Pedidos | contagem distinta de `sales_order_id` | 31.465 |
| 03 Itens vendidos | soma de `order_qty` | 274.914 |
| 04 Ticket médio | receita ÷ pedidos | US$ 3.491,07 |
| 05 Desconto total | soma de `discount_amount` | US$ 527.507,93 |
| 06 Clientes compradores | contagem distinta de `customer_key` | 19.119 |
| 07 Crescimento anual | receita do ano ÷ receita do ano anterior − 1, só entre anos completos | 38,18% (2024 sobre 2023) |
| 08 Participação da categoria | receita da categoria ÷ receita total | Bikes 86,17% |
| 09 Participação do território | receita do território ÷ receita total | Southwest 22,02% |
| 10 Cinco maiores produtos | receita dos cinco maiores ÷ receita total | 17,28% |

Os seis primeiros dizem **quanto**; os quatro últimos dizem **como mudou e onde está concentrado**. O crescimento só compara 2024 com 2023 porque 2022 começa em maio e 2025 termina em junho. Receita não é lucro: a base não tem custos.

## 7. Roteiro da defesa (cerca de cinco minutos)

| Tempo | O que dizer | O que mostrar |
|---|---|---|
| 0:00–0:30 | O problema: o banco operacional registra bem, mas responde mal a perguntas gerenciais. O objetivo: DW de vendas com carga incremental e dez indicadores | Título do artigo |
| 0:30–1:10 | A arquitetura: origem no PostgreSQL, Airflow orquestrando, staging, DW em estrela, KPIs em SQL. Tudo em Docker | `docker compose ps` ou a seção 3.1 do artigo |
| 1:10–1:50 | O modelo: grão de item de pedido, quatro dimensões, chaves substitutas e naturais | Figura 1 e Quadro 1 |
| 1:50–3:20 | **A carga incremental**: seis tasks; marca; por que “maior que” não basta; janela de um dia com `EXCEPT`; validação antes de avançar a marca | Grafo no Airflow (Figura 2), Quadro 2 e log (Figura 3) |
| 3:20–4:00 | As provas: Tabela 1, em especial as execuções 3, 5, 6 e 8 | Tabela 1 |
| 4:00–4:35 | Os indicadores: quanto, como mudou e onde está concentrado | `sql/03_kpis.sql` no DBeaver ou a Tabela 2 |
| 4:35–5:00 | Os limites e o que faria depois | Seção 4.3 |

Se o tempo apertar, corte os 30 segundos da arquitetura, nunca a carga incremental.

## 8. Preparar a demonstração

Antes do dia:

1. Atualize o seu ambiente com esta branch (ver `checkpoints_olap_etl/pendencias.md`).
2. Suba os serviços e confirme que estão saudáveis:

   ```powershell
   docker compose up -d
   docker compose ps
   ```

3. Abra o Airflow em `http://localhost:8080`, entre na DAG `adventureworks_sales_dw` e veja o grafo e a última execução.
4. Dispare uma execução e leia o log de `extract_incremental`. Sem alterações na origem, ele deve mostrar `0 itens novos ou alterados`:

   ```powershell
   docker compose exec -T airflow-scheduler airflow dags trigger adventureworks_sales_dw
   ```

5. No DBeaver: nova conexão PostgreSQL, `localhost`, porta `5433`, banco `Adventureworks`, usuário e senha do `.env`. Abra `sql/03_kpis.sql` e execute o script inteiro (Alt+X). No schema `dw`, a aba de diagrama mostra a estrela.
6. Rode a conferência:

   ```powershell
   docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d Adventureworks -f /sql/04_validation.sql'
   ```

Durante a apresentação, não altere dados da origem no ambiente real. As execuções com alterações já estão documentadas na Tabela 1 e em `capturas/olap_etl/`. Se o Docker falhar na hora, use essas capturas e o artigo: elas são reais e identificadas.

## 9. Perguntas prováveis sobre o projeto

1. **Por que um DW, se o OLTP já tem os dados?** O OLTP é normalizado para gravar; uma pergunta gerencial exige muitas junções e disputa recursos com a operação. O DW organiza os mesmos dados para leitura e agregação.
2. **Qual é o grão da fato?** Um item de pedido de venda.
3. **Como a carga sabe o que é novo?** Lê os itens modificados depois do limite de um dia antes da marca e descarta os que já estão idênticos no DW.
4. **Por que um dia?** É o intervalo entre duas cargas. Cobre a data igual à da marca e a transação tardia cuja data esteja dentro da janela.
5. **O que é o `EXCEPT`?** Uma operação de conjuntos: devolve as linhas da primeira consulta que não aparecem na segunda. Aqui, origem menos DW.
6. **E se a carga falhar no meio?** A marca não avança. Reexecuta-se a DAG inteira; o UPSERT evita duplicatas.
7. **Como você provou que é incremental?** Execução sem alterações extraiu zero itens; com alterações, extraiu só os afetados (1, 5, 3 e 9), contra 121.317 da carga inicial.
8. **O que a validação confere?** Itens da staging ausentes na fato, valores ou dimensões diferentes, linhas sem dimensão, chaves duplicadas e cálculos incoerentes.
9. **Por que chave substituta e chave natural?** A substituta liga fato e dimensão sem depender da origem; a natural identifica o registro da origem e permite atualizar em vez de duplicar.
10. **O que acontece quando um produto muda de nome?** A data do produto muda, os itens dele entram na extração, a dimensão é atualizada e a chave substituta continua a mesma.
11. **O que a carga não faz?** Não percebe exclusões físicas, nem mudanças que não atualizam `modifieddate`, nem alterações com data igual ou anterior ao limite de um dia antes da marca. A última consulta de `sql/04_validation.sql` acusa itens ausentes, sobrando ou com medidas diferentes.
12. **E como se corrige?** Zera-se a marca e roda-se a DAG: ela compara toda a origem com o DW e regrava o que difere. Linhas excluídas na origem continuam na fato.
13. **As dimensões guardam histórico?** Não. Guardam a versão atual (tipo 1).
14. **Por que o DW está no mesmo banco da origem?** Para manter a extração em SQL simples. Em produção ficaria em outro servidor.
15. **Onde ficam as senhas?** No `.env`, fora do Git. O Airflow guarda a conexão criptografada no banco de metadados.
16. **Esses resultados são do seu ambiente?** As execuções da Tabela 1 foram feitas em um ambiente de teste reconstruído a partir do repositório, e o artigo diz isso.

## 10. Perguntas conceituais da disciplina

- **OLTP × OLAP.** OLTP registra transações do dia a dia: muitas gravações pequenas, dados normalizados e atuais. OLAP analisa: poucas consultas grandes, que leem muito, agregam medidas e olham o histórico.
- **OLAP × Data Warehouse.** O DW é o repositório: dados integrados, orientados a assunto e históricos. OLAP é o modo de consultar esses dados por várias dimensões.
- **Etapas do ETL.** Extração: ler da origem. Transformação: limpar, integrar e calcular. Carga: gravar no destino. O papel do ETL é levar dados da operação para a análise com qualidade e regularidade.
- **A transformação neste projeto.** Junção das nove tabelas, nomes de produto, cliente e território resolvidos, tipo de cliente (Pessoa ou Loja), data do pedido convertida em chave, cálculo de bruto, desconto e líquido e troca das chaves naturais pelas substitutas.
- **Fato × dimensão.** A fato guarda o que se mede (quantidades e valores) no nível do grão. A dimensão guarda o contexto usado para filtrar e agrupar (quando, o quê, quem, onde).
- **Star Schema × Snowflake.** Na estrela, cada dimensão é uma tabela só, desnormalizada, ligada direto à fato. No floco de neve, as dimensões são normalizadas em subtabelas (produto → subcategoria → categoria). A estrela tem menos junções; o floco economiza espaço e repetição.
- **Como montar uma estrela.** Quatro decisões de Kimball: escolher o processo de negócio, declarar o grão, identificar as dimensões e identificar os fatos.
- **Arquitetura Medallion.** Três camadas: bronze (dado bruto), prata (limpo e integrado) e ouro (pronto para o negócio). O projeto não usa esse nome, mas a comparação ajuda: origem ≈ bronze, staging ≈ prata, estrela ≈ ouro.
- **Dados estruturados, semiestruturados e não estruturados.** Estruturados: tabelas com colunas e tipos fixos, como este banco. Semiestruturados: têm marcação, mas formato flexível, como JSON e XML. Não estruturados: texto livre, imagem, áudio.
- **Arquitetura de BI.** Fontes → ETL → Data Warehouse → camada de consumo (consultas SQL, relatórios e dashboards). Aqui o consumo é o conjunto dos dez KPIs e o dashboard do Power BI.

## 11. O que dizer com honestidade

- A Tabela 1 e as imagens de Airflow e DBeaver vêm da pilha isolada. No computador pessoal, a execução manual de 28/11 concluiu as seis tarefas, extraiu zero itens e preservou a marca. Use a referência do [checkpoint 06](checkpoints_olap_etl/checkpoint_06_homologacao_pc_pessoal.md) para apresentar esse caso.
- Para finalizar a Figura 1, renderize o DBML no dbdiagram.io e insira o PNG ou uma captura legível do site.
- A carga não é uma captura completa de mudanças. Os três limites estão no artigo e no README.
- O agendamento diário está configurado; o acompanhamento por vários dias depende de deixar o ambiente ligado.

## 12. Glossário curto

- **DAG:** o fluxo de tarefas com dependências e sem ciclos. **Task:** uma etapa do fluxo.
- **Staging:** área intermediária com o lote da execução.
- **Watermark (marca):** até onde a carga já chegou.
- **UPSERT:** inserir se não existe, atualizar se existe.
- **Idempotente:** pode repetir que o resultado é o mesmo.
- **Chave substituta:** chave criada no DW. **Chave natural:** chave que veio da origem.
- **Grão:** o que uma linha da fato representa.
