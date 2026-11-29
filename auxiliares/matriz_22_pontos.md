# Matriz consolidada dos 22 pontos — Marco 20

Verificação de 28–29/11/2026 na branch `feat/marco18-finalizacao-olap-etl`. As classes e situações anteriores vêm da [auditoria do Marco 14](auditoria_marco14.md). O [checkpoint 06](checkpoints_olap_etl/checkpoint_06_homologacao_pc_pessoal.md) documenta o que foi testado no computador pessoal. O [checkpoint 07](checkpoints_olap_etl/checkpoint_07_refinamento_final_artigo.md) registra a revisão de contato e o formato da arguição.

| Nº | Ponto (classe) | Marco 14 | Estado atual | Evidência | Ressalva |
|---|---|---|---|---|---|
| 1 | Conexão do Airflow (exigência) | Comprovado | Comprovado | Conexão `adventureworks_db` persistida, criptografada e usada na execução real do PC. `scripts/configure_airflow_connection.py` e metadatabase local. | Captura da tela Admin > Connections disponível no teste isolado. |
| 2 | Parâmetros do `.env` (exigência) | Comprovado nos elementos identificados | Comprovado nos nomes identificados | `.env.example`, Compose e ambiente local conferidos. `POSTGRES_USER` usado no login do PostgreSQL. `POSTGRES_DB` atende aos metadados. | Dois nomes citados pelo professor seguem sem identificação. Consultar enunciado ou professor. |
| 3 | Segurança (exigência) | Comprovado no alcance da busca | Comprovado no alcance da busca | `.env` e `data/` ignorados. Valores secretos pesquisados no conjunto de entrega, inclusive no conteúdo dos binários editados. [Auditoria de histórico no Marco 18](checkpoints_olap_etl/checkpoint_05_homologacao.md). | Sem divulgação de credenciais em novas evidências. |
| 4 | Metadatabase do Airflow (exigência) | Comprovado | Comprovado | Metadatabase `airflow` no volume PostgreSQL e `airflow db check` saudável. Execuções e tentativas persistidas no PC. | — |
| 5 | PostgreSQL com separação lógica (exigência) | Comprovado | Comprovado | `Adventureworks` com 68 tabelas OLTP, um objeto de staging e seis tabelas em `dw`. Metadatabase em banco separado no mesmo servidor. | OLTP, staging e DW separados por schemas. |
| 6 | Origem recorrente relacional (exigência) | Comprovado | Comprovado | SQL de extração consulta diretamente nove tabelas do OLTP. Os CSVs do AdventureWorks são usados no bootstrap. | — |
| 7 | Responsabilidades distintas (exigência) | Comprovado | Comprovado | Seis tasks distintas na DAG, com dependência linear por sucesso. Todas concluíram no PC. | — |
| 8 | Inicialização (orientação) | Comprovado para a solução adotada | Comprovado | DDL idempotente reaplicado por `prepare_staging` no PC. Controle inicial com `ON CONFLICT DO NOTHING`. | — |
| 9 | Agendamento (exigência) | Comprovado na configuração e em duas datas | Comprovado na configuração | Cron `0 6 * * *` em `America/Sao_Paulo`, sem catchup e com próxima data nominal consultada. Houve run manual da versão atual bem-sucedida. | A agendada de 28/11 iniciou às 08:53:20, com log da versão anterior. Pontualidade às 06h da versão atual pendente. |
| 10 | Carga incremental (exigência) | **Parcial** | Comprovado no contrato | Execução real do PC extraiu e gravou 0 linhas, sem duplicidade ou avanço da marca. Marco 18 comprovou data igual, commit tardio, falha e recuperação em isolamento. | Janela exclusiva de um dia. Exclusões, mudanças sem `modifieddate` e eventos na fronteira ou anteriores ficam fora do contrato. |
| 11 | Star Schema; dbdiagram.io é orientação (exigência) | Comprovado estruturalmente | Comprovado no modelo | DBML, DDL e catálogo comparados. Uma fato no grão de item, quatro dimensões, 34 colunas, cinco PKs, quatro chaves únicas e quatro FKs. | Figura 1 provisória do PlantUML. O DBML foi reconferido no Marco 20. A imagem do dbdiagram.io depende de acesso ao editor ou de envio da exportação. |
| 12 | Dez KPIs distintos (exigência) | Comprovado | Comprovado | `sql/03_kpis.sql` executado no DW real. Dez KPIs conferidos, incluindo US$ 109.846.381,39 de receita e 38,18% de crescimento anual. | — |
| 13 | Demonstração no DBeaver (preferência) | **Parcial** | Comprovado em teste isolado | DBeaver 26.2.5 e nove capturas autênticas do Marco 18. | SQL do computador pessoal conferido no `psql`. As imagens do DBeaver são de teste isolado. A arguição será sobre o artigo e o código no GitHub. |
| 14 | Artigo no padrão institucional (exigência) | **Parcial** | Comprovado no conteúdo e na renderização | DOCX no modelo existente, 10 páginas visualmente conferidas, quatro figuras incorporadas. Guia institucional consultado. Quadro e tabelas editáveis com fonte XLSX. | Contato corrigido com a nota ¹ preservada. Figura 1 do dbdiagram.io e revisão final do estudante pendentes. |
| 15 | Explicar o conteúdo real (exigência) | Comprovado tecnicamente | Comprovado | Artigo, README e guia explicam a origem, parâmetros, modelo, tarefas, janela, recuperação, dificuldades, resultados e limitações. Números recalculados. | — |
| 16 | Evidências reais (exigência) | **Parcial** | Comprovado com registros locais | Metadados e logs da execução `marco19_pc_pessoal_20261128_222827` e resultados dos três scripts no PC. O Marco 18 fornece as imagens do ambiente isolado. | Capturas gráficas novas de Airflow e DBeaver bloqueadas. |
| 17 | Simplicidade; sem `lambda` e `yield` (orientação) | Comprovado | Comprovado | AST das três fontes Python de execução sem `lambda`, `yield` ou `yield from`. Sem mudança de código necessária na homologação. | — |
| 18 | Comentários (orientação) | Comprovado | Comprovado | Busca de comentários em três fontes Python e seis SQLs de execução, sem comentários dispensáveis. Arquivos de licença preservados. | — |
| 19 | Parâmetros explicáveis (orientação) | Comprovado | Comprovado | `.env.example`, configuração efetiva, limites globais e por DAG, horário nominal, separação de portas e janela documentados. | — |
| 20 | Arguição técnica (exigência) | **Pendente** | Depende do estudante | Estudo do artigo e do código no GitHub, com [guia](guia_estudo_defesa.md) de apoio. | Professor escolhe os trechos a explicar. Roteiro de cinco minutos e demonstração ao vivo ficam fora da avaliação. |
| 21 | Autoria e compreensão (exigência) | Parcial | Depende do estudante | Guia com perguntas, referências e explicação dos arquivos reais. | Compreensão e autoria são avaliadas pelo estudante e pelo professor. |
| 22 | Caminho percorrido verdadeiro (orientação) | Comprovado | Comprovado | Checkpoints 00–07, origem das imagens, ensaios isolados e execução real distinguidos. | — |

## Requisitos escritos

A referência é a síntese dos 14 requisitos registrada no [checkpoint 01](checkpoints_olap_etl/checkpoint_01_diagnostico.md) a partir de `da3971e`. O enunciado original do AVA não foi localizado neste PC. A redação do professor prevalece em caso de divergência.

| Requisito escrito | Pontos e evidência |
|---|---|
| 1. Origem AdventureWorks OLTP | 5–6. Origem relacional oficial portada para PostgreSQL, verificada com `00_validate_source.sql` |
| 2. Análise do modelo operacional | 5–6, 11 e 15. Artigo §§ 3.1–3.2, nove tabelas de origem e grão |
| 3. Dez indicadores relevantes | 12 e 15. Tabela 2 e interpretação no artigo § 4.2 |
| 4. DW em PostgreSQL | 4–5 e 11. Catálogo real, DDL e reconciliação |
| 5. Star Schema | 11. DBML, DDL, catálogo e Figura 1 atual |
| 6. Fatos, dimensões e grão justificados | 11 e 15. Quadro 1 e artigo §§ 3.2 e 4.3 |
| 7. ETL incremental | 7–10 e 19. DAG atual, SQL de extração e testes |
| 8. Orquestração com Airflow | 1–4, 7–9 e 19. Conexão, banco de metadados, tarefas com dependências e cron |
| 9. Novos ou modificados sem recarga integral recorrente | 10. Execução local com 0 gravações e ensaios de mudança do Marco 18 |
| 10. KPIs em SQL | 12. `sql/03_kpis.sql` executado no DW |
| 11. DDL, scripts, diagrama, dicionário e documentação | 11, 15, 17–19 e 22. Arquivos versionados, artigo, README e checkpoint |
| 12. Evidências reais | 13 e 16. Resultados locais e imagens autênticas dos testes isolados |
| 13. Artigo de até dez páginas | 14–15. DOCX e conferência visual de dez páginas |
| 14. Repositório GitHub disponível | 3 e 22. Branch de trabalho autenticada e endereço no artigo. Integração e acesso do professor pendentes |

FTP, cidades, três DAGs, `@once` e cron de dez minutos foram exemplos de aula. As exigências do dashboard pertencem à etapa anterior.

## Resumo

- **14 comprovados sem ressalva de entrega**, **6 comprovados no alcance indicado com ressalva** (2, 9, 11, 13, 14 e 16) e **2 dependentes do estudante** (20 e 21).
- As verificações, resultados da DAG, limites e origem das evidências estão no [checkpoint 06](checkpoints_olap_etl/checkpoint_06_homologacao_pc_pessoal.md). A [lista única de pendências](checkpoints_olap_etl/pendencias.md) registra as ações de entrega e preparação.
