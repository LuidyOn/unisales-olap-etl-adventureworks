# Auditoria do Marco 14

Coleta em 22/11/2026, fuso de apresentação America/Sao_Paulo. Base normativa: prompt do Marco 14 fornecido pelo aluno, decisões do professor ali transcritas e registros históricos confrontados com os fontes e serviços atuais. Os enunciados originais não estão versionados neste repositório; não foram criadas obrigações adicionais a partir de exemplos ou falas incompletas.

A publicação inicial foi confirmada por acesso remoto novo. A implementação atende ao fluxo proposto no contrato de timestamps crescentes e visíveis, mas o ponto 10 fica parcial: igualdade de timestamp e commit tardio podem produzir alterações não capturadas. Cinco pontos permanecem parciais e um depende de preparação do aluno. O Marco 14 não encerra o projeto.

## A GitHub e preservação

- Branch inicial: `main`; HEAD e `origin/main`: `c4058f09fdb58cac902c855b7f9e744bb9fb77d2`; `git status --porcelain` vazio; divergência `0 0` após fetch.
- Um novo `git clone` HTTPS do remoto, usando a autenticação Git existente, recuperou os 130 arquivos. Todos foram comparados por SHA-256 com o checkout inicial. Os 113 auxiliares estavam presentes, incluindo os 95 arquivos do PBIP, DBML e recursos. O clone não trouxe `.env` nem `data/`.
- API GitHub autenticada: `private=true`, `visibility=private`, branch padrão `main`, repositório não arquivado/desabilitado. A consulta não alterou permissões. Acesso HTTP anônimo à URL: 404. Publicação correta e acesso do professor são questões distintas; o acesso dele não foi comprovado.
- O conector GitHub retornou 404 e o leitor web retornou cache miss. O Git autenticado e, depois, a API oficial usando a credencial Git em memória funcionaram. Credenciais não foram exibidas ou copiadas para este relatório.
- Segurança inicial: 130 arquivos e 432 blobs únicos alcançáveis do histórico examinados; busca dos cinco valores secretos locais e de padrões de tokens/chaves privadas sem ocorrências. ZIPs internos a PBIX/DOCX também foram lidos. O alcance dessa busca não é uma garantia universal de ausência de qualquer segredo possível. `.env` está ignorado e permanece privado.
- Árvore prevista após este marco: 131 arquivos, 17 principais e 114 auxiliares. Há somente um novo relatório de auditoria, este arquivo. O README dos auxiliares lista a árvore completa atualizada.
- PBIX: 2.932.339 bytes; SHA-256 `8c5485f8923b35c928254469830630dcddb9c2a34c8ace6c94696492aa1c29dc`. ZIP íntegro; `DataModel` de 2.839.514 bytes, SHA-256 `8853f3da2bd2064ab4e346899f5178f3757e2dd767d45ba683e55f08d0111eaa`.
- DOCX: SHA-256 `9bc934df683a6bb67e867e84525ae70ef83ea42812ed2a0e5140288123da4501`; ZIP/XML íntegros, três tabelas nativas e três imagens incorporadas. Apenas texto e estrutura foram inspecionados; sem renderização, paginação ou avaliação visual.
- PBIX, PBIP, DBML, SQL, DAG, scripts de execução, Compose e `.env` não foram alterados. Os 312 originais externos não foram movimentados ou apagados neste marco.

O SHA do commit deste relatório e a comprovação posterior ao push constam da resposta final, obtidos por `git rev-parse HEAD`, `git rev-list --left-right --count origin/main...HEAD` e `git ls-remote origin refs/heads/main`. O texto não contém um SHA autorreferente inventado.

## B Matriz dos 22 pontos

Estados: **comprovado** significa implementado e verificado no alcance indicado, não domínio do aluno ou demonstração visual. **Parcial** identifica explicitamente a parte ainda aberta. Referências de código são relativas à raiz, com linha atual; parágrafos do DOCX são identificados pela seção e posição no corpo de `word/document.xml`, sem atribuir página.

| Nº | Categoria principal e objeto | Estado | Evidência direta | Teste e resultado neste marco | Correção e pendência |
|---|---|---|---|---|---|
| 1 | Exigência — conexão Airflow | Comprovado | `scripts/configure_airflow_connection.py:9` e `:17`; `dags/adventureworks_sales_dw.py:18`. Metadatabase: uma `connection` com `conn_id=adventureworks_db`, tipo postgres, host postgres, porta interna 5432, banco Adventureworks. | ORM em transação de leitura confirmou usuário/senha correspondentes ao ambiente e senha criptografada; psycopg2 conectou com a configuração persistida. Histórico de seis runs e 36 tasks em sucesso. | Sem correção. Não houve captura nem clique em Admin/Connections; o prompt aceita metadatabase/CLI/API. |
| 2 | Exigência — parâmetros do `.env` | Comprovado quanto aos elementos identificados | `.env.example:9`; `docker-compose.yml:13`; `scripts/configure_airflow_connection.py:17`; `README.md:31`. | Conferidos nomes e usos: usuário, senha, banco, portas e chaves; valores reais não foram publicados. | Sem correção. Os outros dois elementos não identificados na fala do professor permanecem ambíguos; não foram inventados. |
| 3 | Exigência — segurança | Comprovado no alcance da busca | `.gitignore:1`, `:10`, `:11`; `.env.example` com placeholders; ausência de `.env` nos arquivos rastreados e no clone. | Busca em arquivos/432 blobs e conteúdo ZIP; cinco segredos locais e padrões de chaves/tokens: zero ocorrências. Nenhum log bruto novo publicado. | Sem correção. Valores exemplificativos de usuário não foram confundidos com senhas reais; verificação não é prova universal. |
| 4 | Exigência — metadatabase Airflow | Comprovado | `docker-compose.yml:13`; consulta `current_database()` no metadatabase retornou airflow; tabelas `dag_run`, `task_instance` e `connection`. | Seis runs em sucesso, seis tasks em cada run, total 36; zero runs queued/running na coleta. Comparação antes/depois: nenhum run ou task criado pelo ensaio. | Sem correção. `dw.etl_control` permanece controle da carga, não substitui histórico do Airflow. |
| 5 | Exigência — PostgreSQL com separação lógica | Comprovado | `sql/01_create_dw.sql:1`; `sql/02_create_staging.sql:1`; `docker-compose.yml:37`. | PostgreSQL 16.16: origem nas tabelas OLTP, seis tabelas em dw e uma em stg no banco Adventureworks; metadados no banco airflow. Host acadêmico em 127.0.0.1:5433. | Sem correção. Não se exigiram servidores separados. Nenhum acesso ao PostgreSQL vizinho/porta 5432 do host. |
| 6 | Exigência — origem recorrente relacional | Comprovado | `dags/adventureworks_sales_dw.py:37`, `:61`, `:84`; `scripts/prepare_adventureworks.py:101`; `README.md:66`. | AST/SQL e execução das funções no banco isolado confirmaram leitura das nove tabelas. Os nove objetos de origem foram consultados novamente via SQL 00. | Sem correção. CSV/ZIP/install.sql são somente bootstrap. Evidência de reconstrução pública do Marco 13 foi reexaminada, não reexecutada. |
| 7 | Exigência — responsabilidades distintas | Comprovado | `dags/adventureworks_sales_dw.py:254` e encadeamento em `:325`. | DagBag importou uma DAG sem erros: preparação → extração → dimensões → fato → validação → watermark; seis tasks com regra all_success e cinco dependências entre elas. Funções reais exercitadas no isolamento. | Sem correção. Três DAGs eram exemplo; manteve-se uma DAG com seis tasks. |
| 8 | Orientação — inicialização; `@once` é exemplo | Comprovado para a solução adotada | `docker-compose.yml:58`; `sql/01_create_dw.sql`; `sql/02_create_staging.sql:30`; task em `dags/adventureworks_sales_dw.py:254`. | DDL reaplicado repetidamente na cópia isolada sem erro; log real de hoje contém execução de 01/02. Inicialização da origem permanece exclusiva de banco vazio. | Sem correção. Nenhuma DAG @once adicional foi criada. A idempotência não significa migração automática de qualquer esquema antigo. |
| 9 | Exigência — agendamento | Comprovado na configuração e em duas datas observadas | `dags/adventureworks_sales_dw.py:243`; metadatabase `dag`: cron `0 6 * * *`, ativa, sem erro de importação, CronTriggerTimetable; São Paulo, catchup false, limites 1/1. | Dois runs TIMETABLE em sucesso: início local 21/11 às 22:58:28, referente ao horário elegível 06h daquele dia; e 22/11 às 06:00:00. Próxima criação registrada: 23/11 às 06h. | Sem correção. O primeiro iniciou atrasado; só o segundo comprova pontualidade às 06h. Não se alegam vários dias pontuais ou teste de estresse. Dez minutos era exemplo. |
| 10 | Exigência — incremental | Parcial | `dags/adventureworks_sales_dw.py:84`, `:132`, `:170`, `:219`; `README.md`, seção Limites; DOCX §3.3/P50 e P56, §4.3/P84. | Cópia isolada: zero inicial; um item novo + um alterado + produto de dois itens = quatro extraídos; fato 121.318; replay sem duplicatas; falha financeira rejeitada sem avanço da marca; recuperação extraiu um; próxima carga zero. Também reproduzidos timestamp igual e commit tardio não capturados. | README esclarecido. Algoritmo não alterado: atende timestamps crescentes/visíveis, mas não garante captura de transações tardias. Decidir se esse cenário integra o escopo; nesse caso é necessária estratégia adicional de reconciliação/captura. Não foi presumida exigência de CDC completo. |
| 11 | Exigência — Star Schema; dbdiagram é orientação | Comprovado estruturalmente | `sql/01_create_dw.sql:44`, `:58`, `:59`; `auxiliares/fontes_de_edicao/star_schema.dbml`; catálogo pg_constraint. | PK do item `sales_order_detail_id`, quatro FKs válidas, quatro dimensões com chaves naturais/substitutas, zero órfãos/duplicatas e 121.317 linhas na produção. | Sem correção. etl_control é controle. Desenho/exportação final do dbdiagram.io ficam para refinamento. |
| 12 | Exigência — dez KPIs distintos | Comprovado no alcance SQL e documental | `sql/03_kpis.sql:1`, `:4`, `:7`, `:10`, `:13`, `:16`, `:19`, `:43`, `:51`, `:61`; 16 medidas nos TMDL preservados. | Executadas as dez consultas: totais, ticket, descontos, clientes, crescimento de anos completos, participações e concentração. 2022 tem oito meses, 2025 seis; crescimento 2024/2023 = 38,18%. | Sem correção. Nenhum cartão visual ou DAX dinâmico foi testado neste marco. A equivalência dinâmica SQL/DAX de Marco 13 é histórica e está identificada como tal. |
| 13 | Preferência — demonstração no DBeaver | Parcial | `README.md:92`; `sql/00_validate_source.sql`, `sql/03_kpis.sql`, `sql/04_validation.sql`. | Consultas preparadas e executadas por driver PostgreSQL; parâmetros da conexão documentados para DBeaver em localhost:5433. | Sem alteração. Instalação, conexão e demonstração visual do DBeaver não foram feitas; preparar na etapa adequada. Não usar pgAdmin como substituto da preferência expressa. |
| 14 | Exigência — artigo OLAP no padrão institucional | Parcial | `docs/artigo_olap_etl_adventureworks.docx`; texto §3.1/P27, §3.3/P43–56, §4.3/P83–84. | ZIP/XML íntegros; conteúdo técnico confrontado com código, parâmetros e oito consultas adicionais de leitura. DOCX preservado byte a byte. | Não houve mudança técnica que tornasse o conteúdo objetivamente falso. Nenhuma edição ou renderização; conferência institucional/paginação/acabamento adiados. Dashboard não exige artigo nem defesa. |
| 15 | Exigência — explicar conteúdo real | Comprovado tecnicamente | `README.md:25`, `:31`, `:94`, `:125`; DAG/SQL; DOCX §§3.1–3.4 e 4.3. | Conferidos arquitetura, 17 variáveis do exemplo, conexão, grão, KPIs, incremental e limites. Valores dos parágrafos P70/P78/P79 reproduzidos por consultas de leitura. | Sem edição do DOCX. Oito execuções antigas descritas no artigo são histórico de 2026; não foram confundidas com os seis runs do metadatabase atual. |
| 16 | Exigência — evidências reais | Parcial | Nove capturas históricas em auxiliares/capturas; registros Marco 11/13; logs do run `scheduled__2026-11-22T09:00:00+00:00`; SQL 00/03/04 e ensaio isolado atual. | Lidos os seis logs reais de hoje e eventos de carga/validação/watermark; consultas atuais confirmaram staging vazia, DW e KPIs; novos resultados isolados resumidos abaixo. | Sem novas capturas de UI. Evidências visuais de staging/DW/KPIs no DBeaver e conferência final da legibilidade permanecem futuras. Escrita de roteiro não foi tratada como demonstração. |
| 17 | Orientação — simplicidade; evitar lambda/yield é preferência | Comprovado nos fontes atuais | DAG e dois scripts Python de execução. | AST de três módulos: zero lambda, yield ou yield from; funções nomeadas; SQL e bootstrap inspecionados. | Sem refatoração cosmética. A adaptação dos CSVs tem atribuição/licença e não é uma abstração adicional da ETL. |
| 18 | Orientação — comentários necessários | Comprovado nos fontes atuais | DAG/scripts sem comentários Python segundo tokenize; DDL/SQL e Compose inspecionados. | Busca textual e leitura: flags `--username`/`--password` do CLI não foram confundidas com comentários SQL. Descrições operacionais, metadados e licenças preservados. | Nenhuma remoção estética adicional; nenhum script danificado para reduzir texto. |
| 19 | Orientação — parâmetros explicáveis | Comprovado documental e tecnicamente | `docker-compose.yml:8`, `:9`, `:10`, `:19`; `README.md:31`; DAG :243–247. | Runtime: LocalExecutor; paralelismo global 4; padrão max_active_tasks_per_dag 2; DAG específica runs/tasks 1/1; timezone São Paulo; exemplos false; novas DAGs pausadas na criação, DAG atual ativa. | Sem correção. Configuração não equivale a teste de saturação/concorrência do executor. |
| 20 | Exigência futura — defesa OLAP ~5 minutos | Pendente | Prazo/escopo e orientação fornecidos no prompt do Marco 14. | Nenhum ensaio de defesa realizado, conforme escopo. | Aluno deverá preparar exposição e perguntas sobre todas as etapas. Dashboard permanece dispensado de defesa. |
| 21 | Exigência — autoria/compreensão | Parcial | Código nomeado, fontes preservados e decisões/limites neste relatório; identidade Git existente preservada. | Revisão técnica não encontrou abstração sem finalidade operacional; nenhum teste automático confirma compreensão do aluno. | Estudo e arguição pessoal pendentes; não foi atribuída autoria/compreensão por mera aprovação dos testes. |
| 22 | Orientação — caminho percorrido verdadeiro | Comprovado no registro técnico | Histórico Git; `auxiliares/verificacoes_marco11.json`, `verificacoes_marco13.json` e este relatório. | Distintos dados históricos, consultas atuais, ensaios isolados, falhas do verificador e ações não executadas. Relatado o limite de commit tardio em vez de alegar captura universal. | Sem narrativa inventada. Relatórios e evidências continuam somente em auxiliares; refinamento e defesa não foram antecipados. |

Resumo da matriz: 16 comprovados, cinco parciais (10, 13, 14, 16, 21), um pendente (20). Nenhum item foi transformado em não aplicável para ocultar pendência. Exemplos de FTP, cidades, dez minutos, três DAGs e @once não viraram obrigações adicionais.

## C Alterações e justificativa

1. **README.md, seção Limites:** explicitado o caso confirmado de commit tardio e o alcance da validação por lote. Essa é uma correção factual da documentação; não implementa uma reconciliação nem encerra o ponto 10.
2. **auxiliares/auditoria_marco14.md:** único novo relatório, com matriz atual, resultados e pendências. Registros anteriores permanecem históricos.
3. **auxiliares/README.md:** link para este relatório e árvore atualizada para 131 arquivos/114 auxiliares.

Não houve correção funcional em Python, SQL, modelo, agendamento ou arquitetura: não foi encontrado defeito obrigatório pontual dentro do contrato temporal documentado. A limitação reproduzida de commit tardio precisa de decisão de escopo, não de uma alteração que prometa garantias inexistentes. Sem requisito inequívoco de CDC, manteve-se a implementação e a pendência foi exposta.

O artigo já explicita o predicado estrito (P50), transações separadas (P56) e datas iguais/anteriores (P84). As consultas numéricas abaixo não encontraram afirmação objetiva a corrigir. O DOCX foi preservado integralmente; não foi registrada uma revisão visual como concluída. PBIX/PBIP também ficaram intactos.

## D Validações executadas

### Git e artefatos

Comandos: `git rev-parse --show-toplevel`, `git branch -vv`, `git rev-parse HEAD`, `git status --porcelain`, `git remote -v`, `git fetch origin`, `git ls-remote --heads origin main`, `git rev-list --left-right --count origin/main...HEAD`, `git ls-files`, `git diff HEAD^ HEAD --stat`; novo `git clone --no-hardlinks` HTTPS, com core.longpaths habilitado no comando do clone.

Resultado inicial: remoto e local coincidentes, 130 arquivos idênticos no clone e nenhum arquivo privado/local transportado. A busca de segredos incluiu 432 blobs únicos do histórico alcançável, além do conteúdo corrente. Integridade de PBIX/DOCX verificada com zipfile e SHA-256; os fontes PBIP foram comparados byte a byte, sem abrir o Power BI.

### Serviços e leitura da produção

- `docker compose config --quiet`: passou.
- `docker compose ps`: PostgreSQL, API e scheduler running/healthy; dag-processor e triggerer running, sem healthcheck declarado para estes dois serviços.
- `Get-Content -Raw $verificador | docker compose exec -T airflow-scheduler python -B -`: importação real pelo DagBag, ORM Airflow em transação de leitura, configuração de conexão e psycopg2 com conexão armazenada, também em leitura. Nenhum valor secreto foi emitido.
- `sql/00_validate_source.sql`: nove tabelas existentes, tipos modifieddate e contagens coerentes; 31.465 pedidos, 121.317 itens; período 30/05/2022–29/06/2025.
- `sql/03_kpis.sql`: dez consultas executadas; resultados resumidos abaixo.
- `sql/04_validation.sql`: 121.317 linhas na fato; dimensões data 1.124, produto 266, cliente 19.119 e território 10; zero órfãos, duplicatas ou cálculos incoerentes; staging vazia; origem/fato 121.317/121.317.
- Catálogo pg_constraint: PK no item, quatro FKs validadas e chaves únicas das dimensões. etl_control é tabela auxiliar.
- Cinco SQL_VALIDATIONS da DAG retornaram zero; com staging vazia isso não comprova captura de todas as mudanças da origem. O lote alterado foi testado separadamente no isolamento.
- Metadatabase: seis runs/36 tasks em sucesso; quatro manuais e dois TIMETABLE. Os logs das seis tasks do agendado de 22/11 foram lidos: extração zero, UPSERTs zero, cinco validações zero, fato 121.317 e watermark preservado.

| KPI | Resultado atual |
|---|---|
| 01 Receita líquida | US$ 109.846.381,39 |
| 02 Pedidos | 31.465 |
| 03 Unidades | 274.914 |
| 04 Ticket por pedido | US$ 3.491,07 |
| 05 Descontos | US$ 527.507,93 |
| 06 Clientes compradores | 19.119 |
| 07 Crescimento de anos completos | 38,18%, 2024/2023 |
| 08 Participação por categoria | Bikes 86,17%; demais categorias retornadas pela consulta |
| 09 Participação por território | Southwest 22,02%; demais territórios retornados pela consulta |
| 10 Concentração nos cinco produtos | 17,28%, acumulado da consulta dos cinco maiores |

Inícios agendados, convertidos para São Paulo: 21/11/2026 22:58:28 (atrasado em relação ao horário elegível das 06h) e 22/11/2026 06:00:00. O segundo encerrou às 06:00:10. Próximo horário cadastrado na coleta: 23/11/2026 06h. Nenhuma nova run foi criada pelo Marco 14.

### Ensaio isolado novo, sem downloads repetidos

Usado `pg_dump -Fc` somente de Adventureworks, snapshot de 20.646.836 bytes. Restaurado por `pg_restore --no-owner --no-privileges --exit-on-error` em PostgreSQL 16 descartável, com usuário/senha novos, rede e volume exclusivos, identificados com o rótulo Marco 14 e sem portas publicadas. O PostgreSQL de produção e seus volumes não foram recarregados.

As funções Python reais das seis tasks foram chamadas em ordem, usando PostgresHook e conexão de ambiente da cópia isolada. Isso não é uma nova execução pelo scheduler/Executor do Airflow; regra all_success foi inspecionada no grafo real. Ao falhar a validação, o harness interrompeu a sequência e não chamou update_watermark.

| Cenário | Resultado observado |
|---|---|
| Sem mudanças no snapshot | 0 extraídos; 121.317 na fato; marca preservada |
| Um item novo, um alterado e produto com dois itens renomeado | 4 extraídos; 121.318 na fato; dimensões/fato validadas |
| Replay do mesmo lote antes da marca | Fato permaneceu 121.318, sem duplicatas; marca ainda antiga até a chamada final |
| Próxima carga sem mudanças | 0 extraídos |
| Desconto da fato corrompido intencionalmente após carga | ValueError por um cálculo incoerente; watermark anterior mantido |
| Reexecução completa após a falha | 1 item reextraído; correção por UPSERT; validação passou e marca avançou |
| Próxima carga após recuperação | 0 extraídos |
| Quantidade alterada com modifieddate igual à marca | 0 extraídos; uma divergência origem/fato permaneceu: limite confirmado |
| Transação A não confirmada durante extração; B com timestamp posterior já visível | B foi extraída e elevou a marca; A confirmou depois e não foi capturada na carga seguinte: limite confirmado |

O último cenário usa duas transações reais na cópia: A recebe timestamp menor, fica aberta; B confirma, a ETL processa B e avança a marca; A confirma depois. Isso distingue atraso de confirmação de mero nome de cenário. Não se alegou que as validações da DAG detectem itens que não chegaram à staging.

As 16 tabelas de produção foram comparadas antes/depois por contagem e assinatura de multiconjunto de hashes de linhas: nove origens, quatro dimensões, fato, staging e controle. Todas iguais; mesmos KPIs e mesmo histórico de runs/tasks. Os recursos Docker exclusivos e credenciais descartáveis foram removidos; volumes originais preservados.

### Conferência factual do artigo

Somente texto/XML e oito consultas SQL de leitura. Valores citados conferidos: subtotal OLTP US$ 109.846.381,40, diferença de US$ 0,01 para a fato; pedidos/ticket de 2023 = 3.830/US$ 8.251,94 e 2024 = 14.244/US$ 3.065,98; crescimento Europe 172,10%, Pacific 100,87%, North America 13,92%; América do Norte 67,31% em 2024 e 72,24% no período; vestuário/acessórios em 74,82% dos pedidos; 635 lojas, 3,32% dos compradores e 73,27% da receita; taxa de desconto 0,48%.

Essas consultas não revisam apresentação gráfica. As oito execuções antigas da Tabela 1 continuam histórico; não foram substituídas pelos seis runs da instalação atual nem pelos cenários isolados deste marco.

### Erros dos verificadores, limitações e skips

- Primeira extração AST tentou interpretar SQL_DIR, que é Path calculado: ajustado o verificador para selecionar somente constantes SQL. Não era erro da DAG.
- Comparação inicial tratou o enum TriggerRule como string literal all_success; ajustada para a representação real TriggerRule.ALL_SUCCESS. Grafo confirmado.
- Timetable instalado não oferece serialize no objeto retornado pelo SDK; cron confirmado no fonte e em dag.timetable_summary do metadatabase. Nenhuma mudança de schedule foi necessária.
- Na revisão final, corrigida a descrição para seis tasks e cinco dependências. A repetição do verificador após o primeiro commit também precisou deduplicar o relatório na lista de arquivos: a árvore efetiva permaneceu com 131 arquivos, não 132.
- Conector GitHub 404 e leitor web cache miss foram distinguidos do clone autenticado bem-sucedido. API autenticada confirmou privacidade; HTTP anônimo 404 é uma limitação de acesso do professor.
- Não repetidos downloads/instalação OLTP do Marco 13: ensaio público anterior foi reexaminado em auxiliares/verificacoes_marco13.json:31; os testes de alteração/falha acima são novos.
- Não executados Power BI Desktop, ADOMD, cliques, filtros, drills, navegação, fundos, renderização/paginação do artigo, DBeaver visual, dbdiagram.io, defesa ou stress de concorrência do executor. A corrida de transações da origem foi ensaiada apenas na cópia.
- Não houve instalação de ferramentas, modificação de agendamento do Windows, alteração da .env real ou de identidade/visibilidade Git.

## E Pendências separadas

### Exigências técnicas e decisão de escopo

- **Ponto 10 parcial:** o watermark estrito pode perder transações tardias ou datas iguais/anteriores. A rotina testada funciona para alterações visíveis com modifieddate posterior à marca. Se a entrega precisar garantir aqueles casos, discutir estratégia de reconciliação/captura antes de afirmar cobertura completa. Não foi implementada uma garantia incompleta sob o nome de CDC.
- Os dois nomes adicionais da fala sobre .env não foram identificados; os parâmetros conhecidos foram implementados/conferidos. Qualquer obrigação adicional depende de esclarecimento do enunciado.
- Nenhuma outra violação obrigatória foi comprovada nas verificações técnicas executadas. Esta afirmação não encerra as pendências documentais, de acesso ou de compreensão.

### Evidências e acesso futuros

- Garantir acesso do professor ao repositório privado antes da entrega OLAP. A URL está no artigo, mas acesso anônimo retorna 404. Pode ser necessário conceder acesso ou decidir a visibilidade; nada foi alterado automaticamente.
- Demonstrar staging, DW, chaves, KPIs e conexão no DBeaver; novas capturas só na etapa final.
- Foram observadas duas datas de runs agendados, uma atrasada e uma pontual. Manter ambiente ligado e observar os próximos dias; não se alegou funcionamento diário prolongado.
- Compreensão/autoria exigem estudo e arguição do aluno; não são resultado de teste automatizado.

### Refinamento final adiado

PBIX visual/interações/fundos; desenho/exportação dbdiagram.io; Quadro 1, Tabelas 1/2 e normalização/paginação do artigo; confirmação do template; ensaio de aproximadamente cinco minutos da defesa OLAP. Nenhuma dessas ações foi iniciada ou considerada concluída por documentação.

Prazos fornecidos no prompt, em São Paulo: Dashboard Analítico em **25/11/2026 às 18h**, PBIX com dados, sem artigo ou defesa exigidos; OLAP/ETL em **01/12/2026 às 18h**, com artigo e repositório acessível ao professor. Não foram criados lembretes ou agendamentos.

## F Estado para a próxima conversa

A estrutura permanece enxuta, fontes editáveis continuam no Git e os artefatos entregáveis foram preservados. O aluno pode discutir as próximas modificações do PBIX e do artigo, incluindo a decisão sobre robustez incremental, antes do refinamento final conjunto. Não foi criado roteiro de defesa nem antecipado redesenho dos artefatos.
