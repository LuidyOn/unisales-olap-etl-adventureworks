# Marco 16 v2.0 — drill temporal, design e homologação

Data: 22/11/2026. Power BI Desktop 2.159.883.0. Branch `main`. O Marco 16 anterior não foi executado; este registro corresponde à versão 2.0.

O PBIX foi modificado, salvo pelo Desktop e reaberto em uma cópia idêntica com PostgreSQL e Airflow parados. O caminho orientado mês → dias → meses foi operado na interface, incluindo filtros externos. A revisão estética do usuário e a publicação posterior permanecem pendentes. **Nenhum push foi executado.**

Os resultados numéricos, estados dos serviços, hashes e limites dos testes estão em [verificacoes_marco16.json](verificacoes_marco16.json). O arquivo de entrega é [dashboard_adventureworks.pbix](../powerbi/dashboard_adventureworks.pbix).

## A. Diagnóstico reproduzido

O gráfico histórico da Visão Executiva tinha somente `dim_date[InicioMes]` no eixo X: data contínua, ordenada cronologicamente, sem projeção diária. Clicar em março/2024 selecionou o ponto e filtrou os cartões para US$ 3.407.037,41, 443 pedidos, 8.252 itens e 443 compradores. A linha continuou mensal. O menu de contexto não ofereceu drill-down. A ausência do nível diário, confirmada na interface e no PBIR, era a causa funcional; o problema não era uma imagem sobreposta ao gráfico.

![Seleção mensal sem opção de drill diário, antes da correção](capturas/marco16/defeito_antes_menu.png)

A hierarquia do gráfico anual inferior não corrigia esse problema: pertencia a outro visual e terminava em mês. Ela foi preservada.

## B. Solução temporal e prova de retorno

O eixo do gráfico histórico agora contém dois níveis explícitos: `InicioMes` → `full_date`. Ambos são datas reais do calendário; o primeiro identifica mês **e ano**. A visão inicial mantém os 38 meses de maio/2022 a junho/2025 na tela, com marcadores para facilitar a seleção.

Procedimento homologado:

1. Localizar o mês/ano pelo ponto e seu tooltip.
2. Clicar com o botão direito **no ponto** e escolher **Fazer drill down**.
3. Conferir o título, por exemplo **Receita diária · mar/2024 (US$)**, e o eixo diário.
4. Usar **↑ no topo do próprio gráfico** para recuperar os meses. Os segmentadores externos permanecem selecionados.

Também foi testado ativar o modo de drill em **↓** e depois clicar no ponto. A cópia reaberta não foi entregue sob a suposição de que esse modo estaria permanentemente ligado. O procedimento visível por menu funciona sem essa suposição. **Clique comum, sem drill, continua sendo seleção/cross-filter**, e pode ser desfeito clicando novamente no ponto. Essa diferença está explicada na página. É o comportamento nativo descrito pela [Microsoft para exploração hierárquica](https://learn.microsoft.com/en-us/power-bi/explore-reports/end-user-drill).

O drill altera somente a série. Nos testes por menu, os cartões mantiveram o recorte externo. A nova medida `Título da Série Temporal` fornece contexto de apresentação; nenhuma medida anterior foi substituída. O campo diário recebeu formato curto `dd/MM`, mantendo seu tipo data. A escala de receita começa em zero. Dias sem observação não foram preenchidos com vendas zero.

| Teste real | Resultado observado |
|---|---|
| Março/2023 → dias → ↑ | Datas 01–31/03/2023, título diário, cartões globais preservados e retorno mensal |
| Março/2024 em modo de drill → ↑ | Datas do mês correto e retorno, sem combinar março de anos diferentes |
| 2024 + Europe + Loja; março/2024 → dias → ↑ | Somente 29/03/2024 tem venda nesse recorte; Ano, Europe e Loja permaneceram selecionados; cartões mantiveram 295 pedidos e 104 compradores |
| Janeiro/2024, após reabrir offline | Datas 01–31/01/2024 e retorno mensal; seleção de 28/01 mostrou 115 pedidos, coerentes com US$ 1.573.991,4236 no DAX |
| Limpar e retornar ao padrão | Totais de 31.465 pedidos, 274.914 itens e 19.119 compradores recuperados |

![Março/2023 no nível diário](capturas/marco16/drill_mar2023.png)

![Março/2024 com Ano, Europe e Loja preservados](capturas/marco16/drill_mar2024_filtrado.png)

![Retorno mensal mantendo os filtros externos](capturas/marco16/retorno_mensal_filtrado.png)

## C. Usabilidade das quatro páginas

| Área operada no Desktop | Validação e alteração efetiva |
|---|---|
| Navegação 1→2→3→4 e retornos | Navegador nativo preservado e reposicionado junto ao aviso laranja. Os destinos foram acionados após seleção com Ctrl+Enter. |
| Ano, Grupo e Tipo | Aplicados individualmente e combinados; sincronização conferida ao navegar. Limpeza recuperou os totais. |
| Seleção múltipla | O segundo ano substituía o primeiro com a configuração anterior. A exigência de Ctrl para multisseleção foi desativada pela configuração nativa, propagada aos 13 segmentadores e conferida novamente após reabrir o PBIX. |
| Evolução das vendas | KPI 07 e sazonalidade mantêm 2023/2024, ignoram Ano e respondem a Grupo/Tipo. Em 2024 + Europe + Loja foram observados 210,76% e ticket de US$ 21.432,25. |
| Pedidos e ticket | Pedidos: ano → trimestre → meses e duas subidas. Ticket: ano → trimestres → subida. Títulos genéricos ao período substituem títulos que continuavam dizendo “por ano” durante o drill. |
| Categoria Accessories | TOP 5 recalculou para 65,01%; desconto para 6,69 mil e taxa para 0,52%. A categoria representa 100% do recorte, com escopo explicado. |
| Categoria local | Accessories permaneceu na página 3 ao voltar, mas não filtrou a página 4. O limpador da página 3 removeu o filtro. |
| Categoria → subcategoria → produto | Bikes → Mountain Bikes → produtos e retorno em duas subidas. A margem de rótulos foi ampliada: nomes antes indistinguíveis como “Mountain-2...” passaram a aparecer completos. |
| Matriz de produtos | Expansão pelo + e recolhimento pelo −; categorias, subcategorias e totais conferidos, sem rolagem horizontal no estado homologado. |
| Geografia | Territórios → grupos → Europe por ponto → grupos → todos os territórios. O drill ficou no gráfico; a tabela manteve o recorte externo. |
| Seleção cruzada | Clicar em Loja filtrou tabela e gráfico geográfico: 635 compradores e US$ 80.487.704,17. Novo clique restaurou os dados. |
| Áreas de interação | Fundos são recursos de página, sem visuais transparentes sobre controles. Conferência geométrica encontrou zero sobreposição na área analítica e nenhum visual fora do canvas. |

O aviso diz **“Desktop em modo de edição: Ctrl + clique para navegar. Na leitura: clique simples.”** A versão usada mostrou o tooltip nativo “CTRL+clique aqui para Seguir” e o clique isolado selecionou o botão. A ação foi comprovada por **Ctrl+Enter**, após selecionar o destino. A API de controle usada não combina tecla mantida e mouse: **o gesto físico Ctrl+clique não foi diretamente injetado**. A distinção entre edição e leitura segue a [documentação do navegador nativo](https://learn.microsoft.com/en-us/power-bi/create-reports/button-navigators); a experiência no serviço não foi homologada.

![Filtros sincronizados e dois anos selecionados](capturas/marco16/filtros_sincronizados.png)

![Accessories recalcula os indicadores e explicita o recorte](capturas/marco16/categoria_accessories.png)

![Nomes completos no último nível de produto](capturas/marco16/produtos_nomes_completos.png)

## D. Redesign e comparação visual

Foram avaliadas por composição três direções: editorial analítica clara; estrutura cinza com acentos mínimos; superfícies azuis extensas. Foi escolhida a primeira, pela separação entre filtros, resultados e narrativa. Não foram produzidos renders fictícios dessas alternativas.

Os quatro fundos foram construídos novamente com formas vetoriais e exportados em **1280 × 720**, formando uma família: sidebar de exploração; faixa de cabeçalho; cartões com acentos superiores; painéis com bordas e sombras suaves; cabeçalho azul da narrativa; indicação discreta da página atual. O laranja fica na instrução de navegação. A marca Salesiano conserva o mesmo arquivo binário e sua proporção.

Filtros passaram para a parte superior da sidebar; navegação e aviso ficaram juntos embaixo. A carga incorporada permanece visível no topo. As narrativas têm um cabeçalho separado, destacam o principal resultado e explicam seu escopo estático: **Análise da base completa**. Produtos e territórios distinguem o percentual do contexto do gráfico durante drill do percentual da tabela no recorte externo. Anos parciais e limites de inferência permanecem indicados.

| Página | Antes | Depois |
|---|---|---|
| Visão Executiva | ![Antes: Executiva](capturas/marco16/antes_1.png) | ![Depois: Executiva](capturas/marco16/depois_1.png) |
| Evolução das Vendas | ![Antes: Evolução](capturas/marco16/antes_2.png) | ![Depois: Evolução](capturas/marco16/depois_2.png) |
| Produtos e Categorias | ![Antes: Produtos](capturas/marco16/antes_3.png) | ![Depois: Produtos, cópia offline](capturas/marco16/depois_3_offline.png) |
| Territórios e Clientes | ![Antes: Territórios](capturas/marco16/antes_4.png) | ![Depois: Territórios, cópia offline](capturas/marco16/depois_4_offline.png) |

As capturas são do relatório real. Foram revisadas visualmente; uma captura de página 2 foi refeita com a página ativa para evitar uma omissão de texto na captura da API. Os SVGs e seu gerador estão em [design_marco16](fontes_de_edicao/design_marco16/). O gerador usa ReportLab e Poppler, desenha as formas e exporta SVG/PNG; os PNGs prontos também integram o PBIP e o PBIX. Não é necessário executar o gerador para abrir a entrega.

## E. Dados e testes técnicos efetivamente executados

| Verificação | Resultado |
|---|---|
| Comparação DAX antes/depois | **321 valores numéricos**, em onze contextos e na tabela anual, sem divergências; tolerância absoluta 1e-8 e relativa 1e-12 |
| Referência do Marco 15 | O PBIX inicial coincide com a referência homologada; as mesmas consultas foram executadas neste marco. As antigas 338 comparações SQL/DAX continuam históricas; SQL não foi reexecutado. |
| Medidas | As **16 expressões anteriores** permaneceram iguais, incluindo os **dez KPIs oficiais**. Total final: 17, com um título de navegação adicional. Taxa de desconto continua apoio. |
| Linhas | Fato 121.317; datas 1.124; produtos 266; clientes 19.119; territórios 10; controle 1 |
| Modelo | Seis partições Import, quatro relacionamentos ativos unidirecionais; medidas e coluna calculada em estado Ready |
| Granularidade | Oito contextos diários: mar/2023, mar/2024, mar/2024 Europe, mar/2024 Europe/Loja, dez/2023, jan/2024, mai/2022 e jun/2025. As somas diárias fecharam com cada total mensal, em ordem cronológica. |
| Bordas da base | Maio/2022 tem dois dias com venda, 30–31/05; junho/2025 tem 29, 01–29/06. Nenhuma data ausente foi convertida em venda zero. |
| PBIX | Arquivo salvo nativamente, CRC do ZIP íntegro e `DataModel` incorporado de 2.840.819 bytes |
| Correspondência com fontes | **87 definições JSON** semanticamente iguais entre PBIX e PBIP; cinco recursos PNG com bytes iguais e tema JSON equivalente. Apenas formatação sem efeito foi normalizada nas fontes. |
| Layout | Quatro páginas 1280 × 720, 80 visuais contra 68 antes. Os 12 novos são textos de orientação, navegação e escopo; nenhum novo gráfico analítico. Tabulação única em cada página. |
| Schemas | 87 JSONs verificados, sem erro. Para 11 visuais gravados pelo Desktop como 2.14.0, foi usada compatibilidade com o schema público 2.12.0, pois a URL 2.14.0 retornou HTTP 404. Isso não é validação integral do contrato 2.14.0. O parser e a renderização do Desktop também foram testados. |
| Preservação | Hashes de ETL, SQL, Docker, artigo, logomarca e demais arquivos protegidos conferidos. Nenhum refresh, disparo de DAG ou edição de DW realizado. |
| Entrega documental | 17 hashes de capturas e 34 links locais válidos; sintaxe do gerador conferida; `git diff --check` sem erros. |

Os onze contextos incluem global, 2023, 2024, Loja, Pessoa, Europe, Pacific, Bikes e três combinações de filtros. Receita global continua US$ 109.846.381,3872; pedidos 31.465; itens 274.914; compradores 19.119. Crescimento anual válido 2024/2023: 38,18%. O cartão e a sazonalidade preservam esse escopo de anos completos.

Na prova offline foram parados **somente os cinco contêineres do projeto**: PostgreSQL, API Airflow, processador de DAG, scheduler e triggerer. Havia zero runs ativos/em fila. A porta PostgreSQL 5433 ficou inacessível. Depois disso, uma cópia com o mesmo SHA-256 foi aberta em nova instância; as quatro páginas, o drill diário, o retorno, a seleção de dia, a hierarquia anual, a multisseleção e a limpeza funcionaram. As consultas DAX dos onze contextos e os metadados dessa instância foram idênticos aos da versão validada.

A cópia foi fechada **sem salvar** e manteve o hash. Os mesmos IDs de contêiner foram restaurados com `docker start`, PostgreSQL saudável primeiro, sem executar `airflow-init`. API, scheduler e PostgreSQL voltaram a healthy; processador e triggerer voltaram a running. A carga incorporada permanece **26/10/2026 18:19 UTC**.

![Cópia reaberta, com drill diário de janeiro/2024 e dados incorporados](capturas/marco16/offline_jan2024_janela.png)

![Página 2 offline, com os anos sincronizados](capturas/marco16/offline_2_multiplos_anos.png)

## F. Git, arquivos e reprodução

- HEAD inicial local e remoto: `6d40f78d960f603a700fff7f3d003e777e87c0ba`; árvore inicial limpa.
- Commit local do dashboard e suas fontes: `6aab2abbabc4d24b4859cd73b1c211a40ca68ee2` — `feat(powerbi): corrige drill temporal e redesenha as quatro paginas`.
- Este relatório, as evidências e os READMEs são registrados em commit documental subsequente. O SHA final da branch é informado na mensagem de entrega; o próprio arquivo não tenta incorporar o hash do commit que o contém.
- Nenhuma publicação remota neste marco. A branch local fica à frente do remoto; não houve merge, rebase ou force push.

| Artefato | Antes | Depois |
|---|---|---|
| PBIX, bytes | 2.948.885 | 2.975.327 |
| PBIX, SHA-256 | `8ecfc19d76e6f622ad1080a255ff1e3a9d0b9616bee5dafd1c3c1c9a3435f76b` | `396500c8c0563f70626f1ad29f33d7ea2d681c11bbfbda70a541d7991d872c81` |
| Fontes PBIP sem cache | 96 arquivos | 108 arquivos |
| Fontes dos fundos | PNGs incorporados existentes | Quatro novos SVGs editáveis, gerador e PNGs incorporados |

As alterações se concentram em `powerbi/`, fontes e capturas de `auxiliares/`, este relatório/JSON e orientação dos READMEs. A [árvore versionada completa](README.md#arvore-versionada-completa) foi atualizada. ETL, SQL, implantação e DOCX permanecem iguais. O backup de trabalho ficou fora da árvore; a versão anterior também é recuperável pelo HEAD inicial já publicado.

Para revisão, abra o PBIX principal. Ele é independente do PBIP e do banco para leitura. As fontes editáveis continuam sem cache versionado: para repovoar o PBIP em outro PC, reconstrua o banco e atualize com suas credenciais, conforme o README principal. Caches, DLLs, executáveis, perfis e PBIXs de ensaio não foram acrescentados à entrega.

## G. Pendências e alcance da homologação

1. **Revisão estética do usuário**, antes de publicar. O resultado técnico está salvo; preferência visual não foi presumida como aprovação.
2. **Push não executado**, por determinação deste marco. Depende de nova autorização em conversa posterior.
3. **Gesto físico Ctrl+clique não injetado pela ferramenta**. Foram observados o tooltip nativo e a seleção por clique, e foi testada a ação equivalente por Ctrl+Enter. Essa limitação da automação não foi apresentada como um teste de mouse realizado.
4. Serviço Power BI em leitura, dispositivos móveis e outras versões do Desktop não foram homologados. O aviso distingue edição e leitura com base na documentação Microsoft.
5. Combinações de filtros e modos alternativos de expansão não foram testados exaustivamente. A aprovação funcional se refere aos caminhos e recortes registrados, incluindo o fluxo principal mês → dias → meses.
6. O schema público 2.14.0 continua indisponível; o limite da validação compatível está registrado acima. Não há pendência de abertura ou renderização do PBIX testado.

Não se executou uma nova revisão dos 22 requisitos do professor, nem acabamento do artigo. Não há bloqueio restante nos dois critérios obrigatórios deste marco: **drill por mês comprovado na interface e abertura com dados offline comprovada**.
