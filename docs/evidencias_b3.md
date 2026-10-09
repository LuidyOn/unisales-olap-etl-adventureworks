# Evidências das Execuções Reais — Domínio B3 (análise adicional do Trabalho B)

Este documento registra as evidências produzidas em execuções reais do domínio financeiro (empresas brasileiras da B3). Os valores vêm dos logs do Airflow, de consultas ao PostgreSQL e de capturas de tela da interface; nada foi estimado.

**Ambiente da coleta (09/10/2026):** Windows 11, Docker Desktop 29.8.1, `docker-compose.yml` deste repositório (imagem `unisales-etl-airflow:3.3.1` = Apache Airflow 3.3.1 + yfinance 1.7.0, LocalExecutor; PostgreSQL 16-alpine). Os horários dos logs estão em UTC; a interface e as colunas `data_coleta`/`last_run_at` usam America/Sao_Paulo (UTC-3). Computador corporativo sem privilégios administrativos; a conectividade de saída dos containers foi verificada antes das cargas (CVM, Yahoo Finance e PyPI responderam HTTP 200).

## 1. Modelo e fontes

- Star Schema financeiro: `docs/star_schema_b3.puml`, renderizado em `docs/prints/b3_00_star_schema.png` (duas fatos de granularidades distintas compartilhando `dim_empresa` e `dim_data`).
- Fontes reais: Portal de Dados Abertos da CVM (arquivos `dfp_cia_aberta_AAAA.zip`, demonstrações consolidadas) e Yahoo Finance via yfinance (fechamento ajustado, `auto_adjust=True`).

## 2. Testes das funções de extração dentro do container (fontes reais)

| Teste | Resultado observado |
|-------|---------------------|
| HEAD do arquivo DFP 2024 na CVM | `Last-Modified: Sun, 04 Oct 2026 10:25:39 GMT`, `ETag 6ac229a3-cc6991`, 13.396.369 bytes |
| HEAD do arquivo DFP 2026 | existe, com 243.348 bytes (ainda sem DFP de 31/12 das cinco empresas) |
| HEAD de um ano inexistente (2030) | HTTP 404 tratado como "não publicado" |
| Download e extração da DFP 2024 | 2,9 s de download; as sete contas das cinco empresas iguais aos valores coletados pelo P1 em 03/09/2026; VALE3 na versão 3 da DFP; pico de memória do processo 199 MB |
| yfinance VALE3, 01/09 a 09/10/2026 | 28 pregões; último fechamento 67,82 em 09/10/2026 |
| yfinance MGLU3, 02 a 05/01/2023 | 22,188885 / 21,760527 / 21,846197 / 22,788584, iguais aos valores do P1 (diferença de 0,000002 em um dia, arredondamento da fonte) |

## 3. DAG `b3_financeiro_incremental` (DFP/CVM)

Ao ser despausada, a DAG recebeu do scheduler a execução agendada mais recente (segunda-feira 07h), que realizou a carga inicial. As demais execuções foram disparadas manualmente.

| Execução | `run_id` | Início (UTC) | Duração | Arquivos processados | Demonstrações inseridas / atualizadas / inalteradas | Estado |
|----------|----------|--------------|---------|----------------------|------------------------------------------------------|--------|
| 1 — carga inicial (agendada) | `scheduled__2026-10-05T10:00:00+00:00` | 19:56:48 | 94 s | 4 (2023, 2024, 2025, 2026) | 15 / 0 / 0 | sucesso |
| 2 — sem alterações | `manual__2026-10-09T19:56:57.013263+00:00` | 19:58:23 | 11 s | 0 | 0 / 0 / 0 | sucesso |
| 3 — sem alterações | `manual__2026-10-09T19:59:19.333809+00:00` | 19:59:20 | 30 s | 0 | 0 / 0 / 0 | sucesso |
| 4 — retificação simulada, `forcar_reprocessamento=true` | `manual__2026-10-09T20:09:09.014499+00:00` | 20:09:09 | 27 s | 4 (reprocessamento forçado) | 0 / 1 / 14 | sucesso |
| 5 — falha de validação, `forcar_reprocessamento=true` | `manual__2026-10-09T20:09:46.165670+00:00` | 20:09:46 | 15 s | 4 | 0 / 0 / 15 | **falhou** em `validate_load` |
| 6 — recuperação | `manual__2026-10-09T20:10:17.586858+00:00` | 20:10:17 | 9 s | 0 | 0 / 0 / 0 | sucesso |

Trechos do log da execução 1:

```
check_cvm_updates   DFP 2023: arquivo novo (versão publicada: Sun, 04 Oct 2026 10:31:02 GMT|6ac22ae6-cef5f0|13563376).
                    DFP 2024: arquivo novo (... 13396369). DFP 2025: arquivo novo (... 12784140). DFP 2026: arquivo novo (... 243348).
                    4 arquivo(s) da CVM a processar.
extract_financeiro  VALE3 2023: DFP versão 1 | PETR4 2023: DFP versão 2 | VIVT3 2023: versão 1 | SMFT3 2023: versão 1 | MGLU3 2023: versão 1
                    DFP 2023: 5 empresa(s) com demonstração do exercício (dfp_cia_aberta_2023.zip, 13563376 bytes).
                    VALE3 2024: DFP versão 3 | demais 2024: versão 1 | VALE3 2025: DFP versão 2 | demais 2025: versão 1
                    VALE3: DFP do exercício 2026 ainda não consta em dfp_cia_aberta_2026.zip; ignorada. (idem para as outras quatro)
                    15 demonstração(ões) extraída(s) no total.
load_financeiro     fact_financeiro_anual: 15 inseridas, 0 atualizadas, 0 inalteradas (15 linhas afetadas pelo UPSERT).
validate_load       cinco validações com resultado 0; "Carga validada. fact_financeiro_anual possui 15 registros."
update_control      Controle DFP 2023/2024/2025: versão registrada; 5 demonstração(ões) processada(s). Controle DFP 2026: 0 demonstração(ões).
```

Execução 4 (retificação simulada): o valor de `lucro_liquido` de VIVT3 2024 foi alterado no DW (+1) e a DAG foi disparada com `forcar_reprocessamento=true`; os quatro arquivos foram baixados de novo e o UPSERT restaurou o valor publicado pela CVM (5.557,332), tocando apenas essa linha (0 inseridas, 1 atualizada, 14 inalteradas).

Execução 5 (falha): `dt_refer` de SMFT3 2024 foi alterado para 2024-12-30 no DW; a validação "exercicios com data de referencia fora de 31/12 ou futuros" devolveu 1, a task `validate_load` falhou, `update_control` não executou e os quatro registros de `dw.etl_control` mantiveram `last_run_at = 2026-10-09 17:09:36` (conferido antes e depois). Após a correção manual, a execução 6 concluiu com sucesso e 0 arquivos a processar.

Estado final de `dw.fact_financeiro_anual` (15 linhas = 5 empresas × exercícios 2023, 2024 e 2025):

| Ticker | Exercício | Versão DFP | Arquivo de origem | Ticker | Exercício | Versão DFP | Arquivo de origem |
|--------|-----------|-----------:|-------------------|--------|-----------|-----------:|-------------------|
| MGLU3 | 2023 | 1 | dfp_cia_aberta_2023.zip | SMFT3 | 2025 | 1 | dfp_cia_aberta_2025.zip |
| MGLU3 | 2024 | 1 | dfp_cia_aberta_2024.zip | VALE3 | 2023 | 1 | dfp_cia_aberta_2023.zip |
| MGLU3 | 2025 | 1 | dfp_cia_aberta_2025.zip | VALE3 | 2024 | 3 | dfp_cia_aberta_2024.zip |
| PETR4 | 2023 | 2 | dfp_cia_aberta_2023.zip | VALE3 | 2025 | 2 | dfp_cia_aberta_2025.zip |
| PETR4 | 2024 | 1 | dfp_cia_aberta_2024.zip | VIVT3 | 2023 | 1 | dfp_cia_aberta_2023.zip |
| PETR4 | 2025 | 1 | dfp_cia_aberta_2025.zip | VIVT3 | 2024 | 1 | dfp_cia_aberta_2024.zip |
| SMFT3 | 2023 | 1 | dfp_cia_aberta_2023.zip | VIVT3 | 2025 | 1 | dfp_cia_aberta_2025.zip |
| SMFT3 | 2024 | 1 | dfp_cia_aberta_2024.zip | | | | |

Controle incremental (`dw.etl_control`, processo `b3_financeiro_incremental`): uma linha por ano de arquivo (2023 a 2026) com a versão publicada (Last-Modified, ETag e tamanho) e a quantidade processada (5, 5, 5 e 0).

## 4. DAG `b3_cotacoes_incremental` (Yahoo Finance)

| Execução | `run_id` | Início (UTC) | Duração | Cotações consultadas | Inseridas / atualizadas / inalteradas | Estado |
|----------|----------|--------------|---------|---------------------:|---------------------------------------|--------|
| 1 — carga inicial (agendada) | `scheduled__2026-10-08T22:00:00+00:00` | 20:00:49 | 18 s | 4.715 (943 por ticker, 02/01/2023 a 09/10/2026) | 4.715 / 0 / 0 | sucesso |
| 2 — sem alterações | `manual__2026-10-09T20:01:33.873110+00:00` | 20:01:34 | 15 s | 115 (23 por ticker, janela 09/09 a 09/10/2026) | 0 / 5 / 110 | sucesso |
| 3 — teste incremental | `manual__2026-10-09T20:03:51.198800+00:00` | 20:03:51 | 15 s | 115 | 1 / 3 / 111 | sucesso |
| 4 — falha de validação | `manual__2026-10-09T20:04:28.832665+00:00` | 20:04:28 | 12 s | 115 | 0 / 4 / 111 | **falhou** em `validate_load` |
| 5 — recuperação | `manual__2026-10-09T20:04:47.937907+00:00` | 20:04:47 | 10 s | 115 | 0 / 5 / 110 | sucesso |

Observação sobre as linhas "atualizadas" nas execuções 2 a 5: as coletas ocorreram entre 17h01 e 17h05 (horário de Brasília) de uma sexta-feira, com o pregão de 09/10/2026 ainda em andamento; o Yahoo Finance devolve o preço corrente do dia, que muda a cada consulta, e o UPSERT registra a revisão (uma linha por ticker). É exatamente o motivo do agendamento às 19h, após o fechamento, e da janela de reconferência de 30 dias.

Execução 3 (teste incremental): antes do disparo, a linha de VALE3 de 09/10/2026 foi removida do DW e o fechamento de PETR4 em 01/10/2026 foi alterado para 1,0. A execução inseriu a linha removida (1 inserida), corrigiu a cotação alterada para 49,900002 (entre as 3 atualizadas, junto com revisões intradiárias) e manteve 111 inalteradas; a fato voltou a 4.715 linhas.

Execução 4 (falha): foi inserida no DW uma linha de VALE3 para o sábado 10/10/2026; a validação "cotacoes nao positivas, futuras ou em fim de semana" devolveu 1, a task falhou e as cinco linhas de controle mantiveram `last_run_at = 2026-10-09 17:04:06`. Após remover a linha, a execução 5 concluiu com sucesso.

Cobertura final por empresa (`sql/b3/04_validation.sql`, consulta 6):

| Ticker | Primeiro pregão | Último pregão | Pregões |
|--------|-----------------|---------------|--------:|
| MGLU3 | 2023-01-02 | 2026-10-09 | 943 |
| PETR4 | 2023-01-02 | 2026-10-09 | 943 |
| SMFT3 | 2023-01-02 | 2026-10-09 | 943 |
| VALE3 | 2023-01-02 | 2026-10-09 | 943 |
| VIVT3 | 2023-01-02 | 2026-10-09 | 943 |

`dw.dim_data` terminou com 946 datas (943 pregões e as três datas de referência 31/12).

## 5. Capturas de tela da interface do Airflow

| Print | Conteúdo |
|-------|----------|
| `docs/prints/b3_01_lista_dags.png` | As três DAGs do projeto (AdventureWorks e as duas do domínio B3) |
| `docs/prints/b3_02_financeiro_visao_geral.png`, `b3_02_financeiro_grafo.png` | Visão geral e grafo da DAG financeira (seis tasks) |
| `docs/prints/b3_03_financeiro_execucoes.png` | Execuções da DAG financeira, incluindo a agendada e a que falhou na validação |
| `docs/prints/b3_04_financeiro_log_check_inicial.png` | Log de `check_cvm_updates` na carga inicial (quatro arquivos novos) |
| `docs/prints/b3_05_financeiro_log_extract_inicial.png` | Log de `extract_financeiro` na carga inicial (versões das DFPs, 15 demonstrações) |
| `docs/prints/b3_06_financeiro_log_load_inicial.png` | Log de `load_financeiro`: 15 inseridas |
| `docs/prints/b3_07_financeiro_log_load_retificacao.png` | Log de `load_financeiro` na retificação simulada: 1 atualizada, 14 inalteradas |
| `docs/prints/b3_08_financeiro_log_falha_validacao.png` | Log de `validate_load` com a falha (data de referência fora de 31/12) |
| `docs/prints/b3_09_cotacoes_visao_geral.png`, `b3_09_cotacoes_grafo.png` | Visão geral e grafo da DAG de cotações (cinco tasks) |
| `docs/prints/b3_10_cotacoes_execucoes.png` | Execuções da DAG de cotações |
| `docs/prints/b3_11_cotacoes_log_extract_inicial.png` | Log de `extract_cotacoes` na carga inicial (4.715 cotações) |
| `docs/prints/b3_12_cotacoes_log_load_inicial.png` | Log de `load_cotacoes` na carga inicial (4.715 inseridas) |
| `docs/prints/b3_13_cotacoes_log_load_teste_incremental.png` | Log de `load_cotacoes` no teste incremental (1 inserida, 3 atualizadas, 111 inalteradas) |
| `docs/prints/b3_14_cotacoes_log_falha_validacao.png` | Log de `validate_load` com a falha (pregão em fim de semana) |

## 6. Resultado dos dez indicadores (`sql/b3/03_kpis.sql`)

Executados com `docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/03_kpis.sql` após as cargas. Indicadores 1 a 5 e 8 a 10 em percentual; 6 e 7 em R$ milhões.

| Ticker | Exercício | ROE | ROA | Margem líquida | Margem operacional | Endividamento geral | Receita líquida (R$ mi) | Lucro líquido (R$ mi) | Cresc. receita | Cresc. lucro | Variação da cotação no ano |
|--------|-----------|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|-----:|
| MGLU3 | 2023 | -10,19 | -2,61 | -2,66 | -1,01 | 74,34 | 36.768,15 | -979,10 | — | — | -16,60 |
| MGLU3 | 2024 | 3,96 | 1,20 | 1,18 | 4,11 | 69,66 | 38.038,07 | 448,72 | 3,45 | — (base negativa; variação +1.427,82) | -66,10 |
| MGLU3 | 2025 | 1,81 | 0,54 | 0,53 | 4,96 | 70,25 | 38.703,39 | 204,60 | 1,75 | -54,40 | 50,38 |
| PETR4 | 2023 | 32,74 | 11,91 | 24,45 | 36,98 | 63,62 | 511.994,00 | 125.166,00 | — | — | 110,38 |
| PETR4 | 2024 | 10,07 | 3,29 | 7,54 | 27,95 | 67,33 | 490.829,00 | 37.009,00 | -4,13 | -70,43 | 17,38 |
| PETR4 | 2025 | 26,49 | 9,04 | 22,23 | 29,27 | 65,87 | 497.549,00 | 110.605,00 | 1,37 | 198,86 | -6,66 |
| SMFT3 | 2023 | 20,49 | 7,34 | 24,60 | 24,62 | 64,19 | 4.244,74 | 1.044,18 | — | — | 108,62 |
| SMFT3 | 2024 | 8,05 | 2,40 | 7,90 | 22,64 | 70,18 | 5.580,30 | 440,58 | 31,46 | -57,81 | -29,77 |
| SMFT3 | 2025 | 11,31 | 2,98 | 8,85 | 23,45 | 73,66 | 7.241,69 | 640,53 | 29,77 | 45,39 | 46,27 |
| VALE3 | 2023 | 20,45 | 8,89 | 19,49 | 31,37 | 56,51 | 208.066,00 | 40.554,00 | — | — | -6,28 |
| VALE3 | 2024 | 14,24 | 6,13 | 14,77 | 26,92 | 56,94 | 206.005,00 | 30.431,00 | -0,99 | -24,96 | -22,65 |
| VALE3 | 2025 | 6,25 | 2,48 | 5,53 | 14,97 | 60,32 | 213.595,00 | 11.811,00 | 3,68 | -61,19 | 50,13 |
| VIVT3 | 2023 | 7,24 | 4,17 | 9,67 | 15,20 | 42,33 | 52.100,15 | 5.039,98 | — | — | 53,97 |
| VIVT3 | 2024 | 7,96 | 4,45 | 9,95 | 15,53 | 44,13 | 55.845,05 | 5.557,33 | 7,19 | 10,27 | -5,93 |
| VIVT3 | 2025 | 8,95 | 4,82 | 10,37 | 16,54 | 46,12 | 59.595,00 | 6.177,54 | 6,71 | 11,16 | 49,02 |

"—" indica indicador não calculável: sem exercício anterior (2023) ou base de lucro negativa (MGLU3 2024, cujo lucro saiu de -979,10 para 448,72; a variação absoluta é informada). KPI 10 por ano-calendário (primeiro e último pregão do ano); em 2026, até 09/10: MGLU3 +40,04%, PETR4 +94,18%, SMFT3 +10,84%, VALE3 -3,61%, VIVT3 -0,89%. No período completo (02/01/2023 a 09/10/2026): MGLU3 -44,79%, PETR4 +359,73%, SMFT3 +119,12%, VALE3 +4,72%, VIVT3 +109,64%.

Conferência com o projeto P1: os cinco indicadores que já existiam (ROE, ROA, margens e endividamento, 2023 a 2025) reproduzem os valores de `dados_saida/indicadores.csv` do P1 com duas casas decimais, e a variação de 50,38% da MGLU3 em 2025 é a mesma registrada no README daquele projeto.

## 7. Validação (`sql/b3/04_validation.sql`)

| Verificação | Resultado | Esperado |
|-------------|-----------|----------|
| Tamanho das tabelas | dim_empresa 5; dim_data 946; fact_financeiro_anual 15; fact_cotacao_diaria 4.715 | — |
| Cinco empresas com código CVM de seis dígitos | 5 linhas, `cd_cvm_valido = true` | 5 |
| Fato financeira sem empresa / sem data / fora de 31/12 / zerada | 0 / 0 / 0 / 0 | 0 |
| Fato de cotações sem empresa / sem data / não positiva / futura / fim de semana | 0 / 0 / 0 / 0 / 0 | 0 |
| Duplicidade nas duas fatos | nenhuma linha | nenhuma |
| View `dw.vw_indicadores_anuais` | 15 linhas com os dez indicadores | 15 |

## 8. Pendências desta seção

- Observar as execuções agendadas em dias diferentes (19h em dias úteis e segunda-feira às 7h) no computador pessoal; nesta máquina só ocorreram as execuções agendadas criadas no momento em que as DAGs foram despausadas.
- Repetir a carga inicial no computador pessoal (volume novo) para confirmar o ambiente definitivo.
