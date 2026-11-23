# Checkpoint 02 — incrementalidade corrigida e ensaiada

- Data: 23/11/2026, 19h40 (America/Sao_Paulo, UTC−3).
- Branch: `feat/marco18-finalizacao-olap-etl`. Base integrada: `7f73d11`. Commit técnico anterior: `8d86dce`.
- Commit deste checkpoint: `git log -1 -- auxiliares/checkpoints_olap_etl/checkpoint_02_incremental.md`.

## Objetivo

Fechar o ponto 10 com uma decisão técnica testada: capturar registros com data igual à marca e transações confirmadas com atraso, sem perder a extração incremental nem alterar os dez KPIs.

## Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `dags/adventureworks_sales_dw.py` | Extração com janela de um dia e `EXCEPT` contra o DW; marca monotônica pela maior data da fato; mensagens de log; linhas em branco órfãs removidas |
| `sql/04_validation.sql` | Nova consulta final de reconciliação entre origem e fato |
| `README.md` | Explicação da extração, limites e procedimento de recuperação |
| `auxiliares/testes_olap_etl/` | Roteiro de testes, resultados e instruções |

O PBIX, as fontes do Power BI e os materiais do Marco 17 não foram tocados; os identificadores continuam os do checkpoint 00.

## A mudança

1. `RECHECK_WINDOW = timedelta(days=1)`: a extração lê os itens com data de modificação posterior a *marca menos um dia*. Um dia é o intervalo do agendamento.
2. `EXCEPT`: desses itens, são descartados os que já têm cópia idêntica no DW, comparando as 18 colunas da staging com a fato e suas dimensões. Só entra na staging o que é novo ou diferente.
3. Uma linha da fato com valor calculado incoerente não conta como já carregada: é extraída de novo e regravada.
4. A marca passa a ser `GREATEST(marca atual, maior source_modified_at da fato)`. Avança mesmo quando a execução anterior carregou a fato e falhou depois, e nunca regride.
5. Sem marca (carga inicial ou marca zerada), toda a origem é comparada com o DW.

As seis tasks, o agendamento, o UPSERT e as cinco validações são os mesmos. O código continua sem `lambda`, `yield` e comentários.

## Contrato da carga

| Situação | Comportamento |
|---|---|
| Item novo ou alterado com data posterior à marca | Capturado |
| Item alterado com data igual à marca | Capturado |
| Transação confirmada depois da carga, com data até um dia anterior à marca | Capturada na execução seguinte |
| Alteração em produto, subcategoria, categoria, pessoa, loja ou território | Capturada; a dimensão é atualizada e a chave substituta preservada |
| Execução sem mudanças | Zero itens na staging e nenhuma gravação |
| Falha de validação ou interrupção | A marca não avança; a reexecução completa corrige sem duplicar |
| Alteração com data mais de um dia anterior à marca | **Não capturada.** A reconciliação de `sql/04_validation.sql` acusa; a marca zerada recupera |
| Exclusão física na origem | **Não tratada.** A reconciliação mostra a linha sobrando na fato |
| Mudança sem atualizar `modifieddate` | **Não capturada** enquanto a data composta ficar fora da janela |
| Histórico de dimensões (tipo 2) | Não mantido; dimensões guardam a versão atual |

## Ambiente de teste

Clone autenticado da branch em pasta temporária, projeto Docker `aw-m18-iso`, portas 5544 e 8181, volumes e rede próprios e `.env` de teste gerado a partir de `.env.example`. O bootstrap baixou da rede o ZIP da Microsoft e o `install.sql`, com os SHA-256 fixados no preparador; 68 tabelas carregadas, 31.465 pedidos e 121.317 itens. Nenhum volume, porta ou dado do ambiente real foi usado. A mudança foi desenvolvida nesse clone e só depois aplicada à branch; os dois arquivos da branch são idênticos byte a byte aos testados.

## Execuções pelo Airflow real, na pilha de teste

| Execução | Situação | Resultado |
|---|---|---|
| `scheduled__2026-11-23T09:00:00+00:00` | Carga inicial, criada pelo scheduler ao ativar a DAG às 19:17 (horário elegível das 06h, executado com atraso) | Seis tasks em sucesso; 121.317 itens; dimensões 1.124, 266, 19.119 e 10; cinco validações zeradas; marca `2025-09-11 11:15:07.497` |
| Manual | Sem alteração | 0 itens; marca inalterada; a comparação dos 121.317 itens da janela com o DW levou cerca de 3 s |
| Manual | Dois itens com quantidade alterada | 2 itens extraídos e gravados; marca avança |
| Manual | Linha antiga da fato adulterada | `validate_load` falha, `update_watermark` fica `upstream_failed`, run `failed`; marca inalterada |
| Manual | Marca zerada | Toda a origem comparada; 1 item regravado; run em sucesso; marca restabelecida |
| Manual | Sem alteração | 0 itens |

`airflow dags list-import-errors` não retornou erros e a conexão `adventureworks_db` estava cadastrada e criptografada no metadatabase da pilha de teste.

## Bateria de cenários

32 de 32 verificações aprovadas, com o banco restaurado a cada cenário. A tabela completa, os comandos e os resultados estão em [auxiliares/testes_olap_etl](../testes_olap_etl/README.md). Destaques:

- Os dois limites confirmados no Marco 14 foram reproduzidos com a DAG anterior (C06a e C07a) e deixam de ocorrer com a nova (C06b e C07b).
- O commit tardio usa duas sessões reais: A altera e fica aberta, B altera e confirma, a carga roda, A confirma.
- Na carga inicial, os dez KPIs de `sql/03_kpis.sql` reproduzem a referência: US$ 109.846.381,39; 31.465; 274.914; US$ 3.491,07; US$ 527.507,93; 19.119; 38,18%; Bikes 86,17%; Southwest 22,02%; cinco produtos 17,28%. Meses com venda 8, 12, 12 e 6; North America 72,24% como grupo.
- A bateria chama as funções das tasks diretamente; não substitui as execuções pelo scheduler listadas acima.

## Estado dos 22 pontos

Ponto 10: **comprovado no contrato declarado acima**, com três limites expostos e um procedimento de recuperação testado. Não é captura de mudanças completa e não é apresentado como tal. Os pontos 13, 14, 16, 20 e 21 continuam como no checkpoint 01.

## Ambiente ao final deste checkpoint

A pilha de teste `aw-m18-iso` continua ligada para as evidências do checkpoint 03. Para removê-la, na pasta do clone de teste: `docker compose -p aw-m18-iso down -v`. O ambiente real continua parado.

## Próximos passos

1. Checkpoint 03: evidências reais (Airflow, cliente SQL), validação do DBML contra o catálogo e diagrama.
2. Atualizar o artigo com a nova descrição da extração (checkpoint 04).

## Riscos e critério de avanço

- O ambiente real do aluno ainda roda a DAG anterior até ele atualizar a branch. A primeira execução com a DAG nova não regrava nada se o DW estiver íntegro.
- A comparação lê os itens da janela a cada execução. Nesta base a janela inicial é a base inteira e custa cerca de 3 s; depois da primeira alteração real, a janela encolhe para um dia.
- Critério: bateria completa aprovada, execuções reais coerentes, KPIs iguais e arquivos protegidos inalterados. **GO** para o checkpoint 03.
