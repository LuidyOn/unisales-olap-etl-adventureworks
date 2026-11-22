# Dashboard AdventureWorks

Entregue `dashboard_adventureworks.pbix`, com dados incorporados. Conforme a decisão mais recente do professor relatada pelo aluno, não há apresentação/defesa do Dashboard, artigo separado ou GitHub obrigatório dentro do PBIX. A defesa de OLAP/ETL continua prevista.

## Preservação e fontes

O PBIX contém seis tabelas em Importação, 121.317 itens, quatro relações ativas N:1 e 16 medidas, incluindo os dez KPIs. Quatro páginas mantêm Salesiano, fundos, logomarca e **O QUE OS DADOS MOSTRAM**, identificado como período completo sem filtros. Não há pizza/rosca.

Preserve o `.pbip`, as pastas `.Report`/`.SemanticModel` e todos seus arquivos internos. No Marco 11, as 81 partes de relatório do PBIX foram novamente comparadas com o PBIP: JSONs equivalentes e recursos binários iguais, apesar de diferenças de serialização textual. As 16 expressões DAX no PBIX carregado são iguais ao TMDL. As seis partições leem as mesmas tabelas de `dw`.

O PBIX **não foi atualizado nem salvo** nos Marcos 10/11. SHA-256: `8c5485f8923b35c928254469830630dcddb9c2a34c8ace6c94696492aa1c29dc`. O `DataModel` interno mantém 2.839.514 bytes e hash `8853f3da2bd2064ab4e346899f5178f3757e2dd767d45ba683e55f08d0111eaa`. A data da última carga nele continua histórica (26/10/2026) e não representa os novos runs locais. Em 22/11/2026, o arquivo foi aberto em novo processo Desktop enquanto os serviços deste projeto estavam parados; os visuais e consultas ao modelo incorporado funcionaram. Depois, os mesmos serviços foram retomados sem remover volumes.

A fonte de edição é o próprio PBIP/TMDL/PBIR. Abra o PBIP no Desktop ou ajuste os arquivos de definição; as medidas ficam em `dashboard_adventureworks.SemanticModel/definition/tables/fact_sales.tmdl` e `etl_control.tmdl`. Nenhum componente interno depende de um gerador Python.

O gerador antigo, a lista DAX duplicada e o SQL auxiliar de conferência foram efetivamente movidos para a pasta irmã `Auxiliares/AdventureWorks_Marco11_2026-11-22/antes/powerbi/`, fora do Git. A cópia preserva todos os recursos necessários à geração e foi testada: 94 saídas equivalentes, somente em memória. Ela é material opcional de produção, não a fonte de verdade do projeto final. Definições e contexto dos indicadores permanecem em `../docs/indicadores.md`.

## Páginas e interação

| Página | Conteúdo |
|---|---|
| 1. Visão executiva | KPIs 01/02/03/06, receita mensal e hierarquia temporal |
| 2. Evolução das vendas | KPIs 07/04, anos completos, pedidos/ticket e sazonalidade |
| 3. Produtos e categorias | KPI 10 destacado, KPI 05, taxa de desconto, KPI 08 e top 5 |
| 4. Territórios e clientes | KPI 09, composição por cliente e tabelas |

O arquivo salvo abre na página 1 com filtros em Todos. Ano, grupo e tipo de cliente têm sincronização nas quatro páginas; categoria é local da página 3. O cartão KPI 07 fixa 2024 × 2023 e ignora o segmentador de ano; grupo e tipo continuam valendo. KPIs 08/09/10 usam o universo selecionado como denominador: um resultado filtrado difere do SQL sem filtros.

Em 22/11/2026, as quatro páginas foram abertas. Europe aplicado na página 4 permaneceu na página 2 e mostrou KPI 07 em +172,10%. Limpar todos os filtros, ativado por `Ctrl+Enter` após selecionado, restaurou Todos e +38,18%. Foram testados categoria → subcategoria → produto, grupo → território e ano → trimestre, com retorno aos níveis iniciais. O navegador lateral foi acionado para as páginas 4 e 1; as demais foram acessadas pelas abas. A página 1 e Todos foram restaurados em memória, sem salvar.

**O QUE OS DADOS MOSTRAM** é uma interpretação estática da base completa, com esse contexto identificado no texto. Ela não recalcula números quando um filtro ou drill muda os gráficos. Não alegue narrativa dinâmica. A limpeza atua nos segmentadores; seleções cruzadas e níveis de drill devem ser desfeitos no próprio visual. Todas as combinações de ano/grupo/tipo/categoria, o nível temporal de mês e cada botão em cada página não foram exercitados exaustivamente.

As consultas DAX foram executadas no modelo em memória via ADOMD.NET já instalado com o Desktop. Comparações numéricas usam duas casas de apresentação; expressões também foram comparadas. A última coleta é identificada em `../docs/validacao.json`; testes do Marco 10 são históricos, não execuções novas.

## Atualização futura

Se precisar de carga nova, confira o DW e faça uma cópia do PBIX. Abra a cópia e use Atualizar. Parâmetros: `PostgresServidor=localhost:5433`, `PostgresBanco=Adventureworks`; informe manualmente credenciais de `.env` se solicitado. Confira seis tabelas, KPIs e quatro páginas antes de salvar.

Se partir do PBIP, importe dados antes de salvar como PBIX. Nunca substitua o arquivo de entrega por um vazio. Nenhuma atualização é necessária apenas para refletir o novo horário do ETL: os dados comerciais não mudaram. O registro de Importação e o hash comprovam a preservação do modelo; o teste de abertura sem PostgreSQL é distinguido no relatório.
