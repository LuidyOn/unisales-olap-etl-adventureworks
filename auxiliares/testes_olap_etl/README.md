# Testes da carga incremental em banco descartável

`testar_incremental.py` chama as funções reais das seis tasks da DAG, na ordem do grafo, contra um PostgreSQL de teste. Quando uma task falha, as seguintes não são chamadas, como na regra `all_success` do Airflow. Não é uma execução pelo scheduler; as execuções feitas pelo Airflow real estão descritas no [checkpoint 02](../checkpoints_olap_etl/checkpoint_02_incremental.md).

**O roteiro apaga e recria o banco `Adventureworks` da pilha em que roda.** Ele só executa com `BANCO_DESCARTAVEL=sim` e se o banco e o instantâneo `aw_base` tiverem a tabela `public.teste_descartavel`. Nunca use no ambiente real.

Resultado atual: [resultados_incremental.json](resultados_incremental.json), 32 de 32 verificações aprovadas em 23/11/2026.

## O que é verificado

| Código | Cenário | Resultado esperado e observado |
|---|---|---|
| C01 | Carga inicial | 121.317 itens na origem e na fato; dimensões 1.124, 266, 19.119 e 10; dez KPIs de `sql/03_kpis.sql` iguais à referência; sem duplicatas |
| C02 | Sem alteração na origem | 0 itens extraídos; fato idêntica; marca inalterada |
| C03 | Pedido novo com dois itens e item novo em pedido existente | 3 extraídos; fato com 121.320; nova data na dimensão |
| C04 | Quantidade, preço e desconto alterados | 3 extraídos; valores e receita recalculados; fato com 121.317 |
| C05a–C05j | Produto, subcategoria, categoria, pessoa, loja e território renomeados; pedido transferido para cliente novo; produto sem subcategoria e de volta | Só os itens afetados são extraídos; dimensões iguais à origem; chaves substitutas preservadas; nulos tratados |
| C06a / C06b | Item alterado com data igual à marca e item novo com data anterior | Código anterior: 0 extraídos, 1 item ausente e 1 diferente. Código novo: 2 extraídos, sem divergência |
| C07a / C07b | Transação A confirma depois de B já ter sido carregada (duas sessões reais) | Código anterior: A nunca é carregada. Código novo: A é carregada na execução seguinte; a marca não regride |
| C08a–C08c | Alteração com data dois dias anterior à marca | Não é capturada (limite declarado); a reconciliação acusa 1 divergência; com a marca zerada, a carga regrava só esse item |
| C09a / C09b | Execução interrompida depois da carga da fato | A marca não avança; a reexecução não duplica nada e leva a marca à maior data validada |
| C10a–C10d | Valor financeiro adulterado na fato | A validação falha e a marca não avança; a reexecução regrava a linha; linha antiga é recuperada com a marca zerada |
| C11 | A maior data da fato diminui | A marca permanece |
| C12 | Datas na fronteira da janela | Exatamente um dia antes da marca fica fora; um microssegundo depois entra |
| C13 | Item excluído fisicamente da origem | Não é removido da fato (fora do contrato); a reconciliação mostra a sobra |
| C14 | Fuso horário | Origem, staging, fato e controle usam `timestamp without time zone`; a marca é lida igual em três fusos |

## Como repetir

Use um clone separado, um nome de projeto Docker próprio e portas diferentes das do ambiente real. Os comandos abaixo são PowerShell, na pasta do clone de teste.

~~~powershell
git clone --branch feat/marco18-finalizacao-olap-etl https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git teste-etl
cd teste-etl
Copy-Item .env.example .env
~~~

No `.env` de teste, preencha as senhas e chaves com valores aleatórios e use `POSTGRES_PORT=5544` e `AIRFLOW_PORT=8181`.

~~~powershell
docker compose -p aw-teste up airflow-init
docker compose -p aw-teste run --rm --no-deps --entrypoint python airflow-init /opt/airflow/scripts/prepare_adventureworks.py
docker compose -p aw-teste exec -T postgres sh -c 'cd /data/adventureworks && psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f install.sql'
docker compose -p aw-teste up -d airflow-apiserver airflow-scheduler airflow-dag-processor
docker compose -p aw-teste exec -T airflow-scheduler airflow dags unpause adventureworks_sales_dw
~~~

Ao ativar a DAG, o scheduler executa o horário elegível mais recente: é a carga inicial. Depois que ela terminar com sucesso, marque o banco como descartável e guarde o instantâneo:

~~~powershell
'CREATE TABLE public.teste_descartavel AS SELECT now() AS criado_em;' | docker compose -p aw-teste exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d Adventureworks'
'CREATE DATABASE aw_base TEMPLATE "Adventureworks";' | docker compose -p aw-teste exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d postgres'
~~~

Os cenários C06a e C07a comparam com a DAG anterior à mudança. Extraia essa versão para fora do repositório; `cmd` preserva a codificação do arquivo, o redirecionamento do PowerShell 5.1 não:

~~~powershell
New-Item -ItemType Directory -Force "$env:TEMP\dag_anterior" | Out-Null
cmd /c "git show 7f73d11:dags/adventureworks_sales_dw.py > `"$env:TEMP\dag_anterior\adventureworks_sales_dw.py`""
docker compose -p aw-teste run --rm --no-deps -e BANCO_DESCARTAVEL=sim -v "${PWD}/auxiliares/testes_olap_etl:/opt/airflow/testes" -v "${env:TEMP}\dag_anterior:/opt/airflow/dag_anterior:ro" --entrypoint python airflow-init /opt/airflow/testes/testar_incremental.py /opt/airflow/dags/adventureworks_sales_dw.py /opt/airflow/dag_anterior/adventureworks_sales_dw.py /opt/airflow/testes/resultados_incremental.json
~~~

A bateria leva cerca de dois minutos. Para remover a pilha de teste e seus volumes, que não têm relação com o ambiente real:

~~~powershell
docker compose -p aw-teste down -v
~~~
