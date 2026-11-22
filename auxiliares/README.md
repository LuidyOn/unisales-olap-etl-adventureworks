# Auxiliares transportaveis

Esta pasta acompanha o Git e permite continuar a edicao em outro PC. Nenhum servico, DAG, SQL ou script de bootstrap depende dela. Pode ser removida da entrega; a remocao futura nao apaga o historico publico do Git.

- `fontes_de_edicao/powerbi/`: projeto PBIP completo (96 arquivos), com Report, SemanticModel, recursos e temas. Abra `dashboard_adventureworks.pbip` no Power BI Desktop. O PBIP nao leva o cache de dados: para repovoar o modelo, reconstrua o banco conforme o [README principal](../README.md) e atualize usando suas credenciais locais. O PBIX principal ja contem os dados.
- `fontes_de_edicao/star_schema.dbml`: fonte editavel do diagrama incorporado ao artigo.
- `capturas/`: nove evidencias historicas selecionadas e cinco capturas reais do PBIX final em `marco15/`. As capturas Marco 15 registram as quatro paginas e Accessories, em copia reaberta com PostgreSQL parado; as Marco 10 continuam historicas.
- `documentacao/`: dicionario, indicadores e matriz historica do Marco 11. Sua preservacao nao constitui nova revisao dos 22 requisitos.
- `dados_bootstrap.json`: fontes publicas, hashes e lista dos 69 CSVs/68 cargas do instalador.
- `verificacoes_marco11.json` e `verificacoes_marco13.json`: resultados datados e limites de verificacao, sem credenciais ou caminhos de sessoes locais.
- [Auditoria do Marco 14](auditoria_marco14.md): matriz atual dos 22 pontos, publicacao, testes e pendencias; registros anteriores permanecem historicos.
- [Auditoria do Marco 15](auditoria_marco15.md) e `verificacoes_marco15.json`: KPIs, narrativa, alteracoes efetivas, 338 comparacoes, desempenho medido e homologacao offline do PBIX.
- `inventario_portabilidade.json`: decisao, motivo e alternativa transportavel para cada um dos 312 originais externos. Todos continuam preservados no backup externo. Os hashes desse inventario sao historicos do Marco 13; os fontes Power BI evoluiram no Marco 15.

Os assets Salesiano e os temas fazem parte do projeto de relatorio existente e foram mantidos para a reproducao academica, sem ampliacao de direitos sobre marcas. Nao foi localizado um template institucional separado entre os originais: o DOCX principal preserva o artigo editavel e a formatacao usada.

DLLs, executaveis, caches, logs brutos, bundles, ZIPs de backups e copias repetidas nao foram versionados. Para recuperar versoes antigas, use o historico Git. Os insumos do bootstrap sao obtidos por HTTPS, com SHA-256 fixado no preparador; avisos e licencas obrigatorios estao em [scripts/LICENCAS_BOOTSTRAP.txt](../scripts/LICENCAS_BOOTSTRAP.txt), fora desta pasta opcional.

## Arvore versionada completa

139 arquivos: 17 funcionais/de entrega e 122 auxiliares. `.env`, `data/`, volumes, logs e `.git/` nao estao nesta arvore de entrega.

```text
unisales-olap-etl-adventureworks/
├── auxiliares/
│   ├── capturas/
│   │   ├── marco15/
│   │   │   ├── pagina_1.png
│   │   │   ├── pagina_2.png
│   │   │   ├── pagina_3.png
│   │   │   ├── pagina_4.png
│   │   │   └── recorte_accessories.png
│   │   ├── 00_star_schema.png
│   │   ├── 03_dag_grafo.png
│   │   ├── 08_execucao3_log_extract.png
│   │   ├── airflow_agendamento.jpg
│   │   ├── airflow_conexao.jpg
│   │   ├── marco10_powerbi_2.png
│   │   ├── marco10_powerbi_3.png
│   │   ├── marco10_powerbi_4.png
│   │   └── marco10_powerbi_offline.png
│   ├── documentacao/
│   │   ├── conformidade_marco11.md
│   │   ├── dicionario_dados.md
│   │   └── indicadores.md
│   ├── fontes_de_edicao/
│   │   ├── powerbi/
│   │   │   ├── dashboard_adventureworks.Report/
│   │   │   │   ├── definition/
│   │   │   │   │   ├── pages/
│   │   │   │   │   │   ├── 094a4389-e13f-53b4-9/
│   │   │   │   │   │   │   ├── visuals/
│   │   │   │   │   │   │   │   ├── 047442a3-792a-5b17-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 105fb3f6-38f7-52d3-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 15dfda2e-d702-53c5-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 23bfef24-ef66-5dd1-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 32d7b685-c013-5cb0-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 33d5e380-f246-50f0-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 3b7456fa-2ca6-5a73-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 3c8b535e-f39b-5f76-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 41f2b955-c8a0-5340-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 47ba4878-6fad-5819-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 5eb2b552-ad71-559d-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 8a01b69c-bbea-5432-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 8cc34c62-38f0-5ca7-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 9c6e14d2b13e448591fa/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── d73f2be2-917d-5078-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── ef6859e5-fbd6-5e3e-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   └── efa7d740-0ff5-545d-b/
│   │   │   │   │   │   │   │       └── visual.json
│   │   │   │   │   │   │   └── page.json
│   │   │   │   │   │   ├── 0c9df818-4b5f-576f-a/
│   │   │   │   │   │   │   ├── visuals/
│   │   │   │   │   │   │   │   ├── 009b13ed-2d2e-5e54-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 01053d43-2d4e-5048-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 03860920-806a-553a-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 06d76814-12f0-52bb-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 16d240c7-3f26-5b78-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 188a36ec-a8fd-532d-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 24c50eca-dcec-5ab5-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 25288412-8800-56fd-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 46a9ed71-7bcb-5a88-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 577a22b1-eded-5d2b-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 5ed62b61-d536-5559-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 6fbcc485-9b9c-563c-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 8dc2e292-7167-5b44-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── ad9c987e-cc8b-5e43-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── c32d1423-88da-5a67-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── ca578e3f-f30d-5368-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── e0e91d33-ea10-5911-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── f7f44cff-1c67-5d44-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   └── ffd4f7f8-aecf-5f44-9/
│   │   │   │   │   │   │   │       └── visual.json
│   │   │   │   │   │   │   └── page.json
│   │   │   │   │   │   ├── 0de72648-ce2c-5b92-b/
│   │   │   │   │   │   │   ├── visuals/
│   │   │   │   │   │   │   │   ├── 095433d5-4ef1-57ee-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 210fe3fd-36f9-5bbe-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 29c31e2a-7ccc-5ad2-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 3d007055-187e-53ea-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 4643dda8-a3b9-5866-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 4e939583-3ccb-5fa5-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 58713f08-a322-5c68-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 5fd892e3-5a71-5832-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 65cbe269-887d-54b7-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── aac8d021-7ad3-50b6-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── aea774b2-146b-511a-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── b4560f88-7a1c-5cf6-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── e1dbcc33-c493-5438-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── e55c5867-d291-5da5-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   └── f916a480-3b2a-5d9a-8/
│   │   │   │   │   │   │   │       └── visual.json
│   │   │   │   │   │   │   └── page.json
│   │   │   │   │   │   ├── 31fbd45c-4884-5d84-8/
│   │   │   │   │   │   │   ├── visuals/
│   │   │   │   │   │   │   │   ├── 060e01d6-c044-5cec-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 0c3176f5-12ab-57f9-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 1bcadc8e-1bc5-5b59-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 2fb94e71-144a-583f-9/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 459b1a24-9d6d-5d97-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 45c404ae-0432-5421-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 55368d07-9bb5-51e7-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 5bcf9eee-1464-5467-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── 66ac3c39-79a7-55d6-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── a6281e41-26e7-5862-a/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── ab2b0555-4434-5867-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── bf6347f5-a0cb-5974-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── d32b1a3b-77a5-5684-b/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── e9971d56-3ab5-586d-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── ed124220-67bf-53a9-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   ├── f42de1e8-db17-597d-8/
│   │   │   │   │   │   │   │   │   └── visual.json
│   │   │   │   │   │   │   │   └── fc96359f-723c-5242-9/
│   │   │   │   │   │   │   │       └── visual.json
│   │   │   │   │   │   │   └── page.json
│   │   │   │   │   │   └── pages.json
│   │   │   │   │   ├── report.json
│   │   │   │   │   └── version.json
│   │   │   │   ├── StaticResources/
│   │   │   │   │   ├── RegisteredResources/
│   │   │   │   │   │   ├── fundo_1_visao_executiva.png
│   │   │   │   │   │   ├── fundo_2_evolucao_vendas.png
│   │   │   │   │   │   ├── fundo_3_produtos_categorias.png
│   │   │   │   │   │   ├── fundo_4_territorios_clientes.png
│   │   │   │   │   │   ├── logo_salesiano_dom_bosco.png
│   │   │   │   │   │   └── TemaSalesiano.json
│   │   │   │   │   └── SharedResources/
│   │   │   │   │       └── BaseThemes/
│   │   │   │   │           └── CY26SU08.json
│   │   │   │   └── definition.pbir
│   │   │   ├── dashboard_adventureworks.SemanticModel/
│   │   │   │   ├── definition/
│   │   │   │   │   ├── cultures/
│   │   │   │   │   │   └── pt-BR.tmdl
│   │   │   │   │   ├── tables/
│   │   │   │   │   │   ├── dim_customer.tmdl
│   │   │   │   │   │   ├── dim_date.tmdl
│   │   │   │   │   │   ├── dim_product.tmdl
│   │   │   │   │   │   ├── dim_territory.tmdl
│   │   │   │   │   │   ├── etl_control.tmdl
│   │   │   │   │   │   └── fact_sales.tmdl
│   │   │   │   │   ├── database.tmdl
│   │   │   │   │   ├── expressions.tmdl
│   │   │   │   │   ├── model.tmdl
│   │   │   │   │   └── relationships.tmdl
│   │   │   │   └── definition.pbism
│   │   │   └── dashboard_adventureworks.pbip
│   │   └── star_schema.dbml
│   ├── auditoria_marco14.md
│   ├── auditoria_marco15.md
│   ├── dados_bootstrap.json
│   ├── inventario_portabilidade.json
│   ├── README.md
│   ├── verificacoes_marco11.json
│   ├── verificacoes_marco13.json
│   └── verificacoes_marco15.json
├── dags/
│   └── adventureworks_sales_dw.py
├── docker/
│   └── postgres-init/
│       └── 01_create_databases.sql
├── docs/
│   └── artigo_olap_etl_adventureworks.docx
├── powerbi/
│   └── dashboard_adventureworks.pbix
├── scripts/
│   ├── configure_airflow_connection.py
│   ├── LICENCAS_BOOTSTRAP.txt
│   └── prepare_adventureworks.py
├── sql/
│   ├── 00_validate_source.sql
│   ├── 01_create_dw.sql
│   ├── 02_create_staging.sql
│   ├── 03_kpis.sql
│   └── 04_validation.sql
├── .env.example
├── .gitattributes
├── .gitignore
├── docker-compose.yml
└── README.md
```
