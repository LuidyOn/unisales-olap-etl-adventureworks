# Marco 17 — redesign visual e storytelling

Data: 23/11/2026. Branch local: `feat/marco17-redesign-dashboard`.

**Estado: concluído para a avaliação estética do usuário.** O arquivo `powerbi/dashboard_adventureworks.pbix` foi salvo nativamente pelo Power BI Desktop 2.159.1231.0, reaberto offline e validado. Na conferência final foi encontrado e corrigido um corte de valor em dois cartões; a versão corrigida passou novamente por salvamento nativo, reabertura offline, comparação numérica e testes de interação. Sem push, merge, publicação no Power BI Service ou envio ao AVA.

Este documento distingue dois registros: o da **execução do redesign** (manhã e tarde de 23/11, interrompida antes do fechamento documental) e o da **conferência final** (a partir das 17h do mesmo dia), que verificou de forma independente o que estava salvo e fez a correção descrita na seção G.

## A. Git e preservação

- HEAD inicial: `ec5c4755121ba7ed05b95dbd6b5f9cebcdce3602`, igual em `main` e `origin/main`. Branch dedicada criada a partir dela, sem pull, merge, reset ou reescrita de histórico.
- Origin: `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git`. A branch do Marco 17 não tem upstream; nada foi enviado.
- Os commits locais deste marco aparecem em `git log main..HEAD --oneline`. Este documento não tenta citar o hash do commit que o contém.
- Histórico do arquivo oficial:

| Momento | Bytes | SHA-256 | Observação |
|---|---|---|---|
| Marco 16 (`ec5c475`) | 2.975.327 | `396500c8c0563f70626f1ad29f33d7ea2d681c11bbfbda70a541d7991d872c81` | Versão estável anterior; recuperável pela `main`. |
| Marco 17, salvamento das 16:03 (`d3bdd38`) | 2.904.719 | `c2db8f9c959ef7cfcea7d2f71eb1f0dff9930147bcfa038cbb6a44efec32ff5c` | Redesign homologado na execução. |
| **Marco 17 final, salvamento das 17:36** | 2.904.719 | `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c` | Mesmo relatório com a correção dos dois cartões. É a entrega atual. |

- A parte `DataModel` (dados e modelo) é idêntica byte a byte nos dois salvamentos do Marco 17: SHA-256 `d0e24512b7ed5e32a07840f9ff0f7a16e4fd0be1f96ca16bb547ac7ade0fb373`. Nenhum refresh ou reprocessamento foi executado.
- Arquivos fora do Power BI: os 15 arquivos rastreados de `dags/`, `sql/`, `scripts/`, `docker/`, `docs/`, `docker-compose.yml`, `.env.example`, `.gitignore` e `.gitattributes` não têm diferença contra `ec5c475`. O `.env` local não é versionado e não foi tocado.
- Cópias de segurança ficam fora do Git, em pastas temporárias locais: os PBIX intermediários da execução e, antes de qualquer edição da conferência final, uma salvaguarda com os arquivos pendentes, o PBIX e um bundle Git das duas branches, conferidos por SHA-256.

## B. Direção de arte

O desenho do Marco 16 repetia cartões de peso semelhante, gráficos enquadrados do mesmo modo e uma narrativa lateral longa. A nova composição estabelece métricas dominantes e páginas com funções diferentes. A [direção de arte](fontes_de_edicao/design_marco17/direcao_de_arte.md) foi registrada antes da implementação.

Canvas 1600 × 900 (16:9); sidebar de 204 px, área analítica de 992 px e coluna editorial de 320 px. Azul institucional #2857A4, vermelho #ED3239, navy #142F56, superfícies claras e tipografia Segoe UI. A marca conserva os mesmos bytes. O laranja aparece somente na orientação dos botões laterais.

Quatro SVGs próprios, editáveis e sem textos, números ou gráficos incorporados geram os PNGs de fundo. Títulos, números, textos e controles são objetos nativos do Power BI. A implementação está em [redesenhar.py](fontes_de_edicao/design_marco17/redesenhar.py), que produz apenas candidatos: toda versão entregue foi aberta, conferida e salva pelo Desktop.

## C. As quatro páginas

| Página | Composição final | Conferido na versão final |
|---|---|---|
| [1. Visão executiva](capturas/marco17/depois_1.png) | Receita no cartão dominante em navy; pedidos, itens e clientes secundários. Série mensal central com ajuda de drill; cobertura anual abaixo, com 2022 e 2025 em cinza. Nota própria para jun/2025. | 109,85 Mi · 31.465 · 274.914 · 19.119. Drill mês → dia → mês com filtro de ano mantido. |
| [2. Evolução das vendas](capturas/marco17/depois_2.png) | Receita 2024 × 2023 e variação do ticket lado a lado. Pedidos e ticket por período; sazonalidade dos anos completos; tabela anual como evidência; ticket do recorte na coluna editorial. | 38,18% e −62,85%; KPI 04 3.491,07 inteiro; drill ano → trimestre; destaques ignoram Ano e respeitam Grupo e Tipo. |
| [3. Produtos e categorias](capturas/marco17/depois_3.png) | Participação de Bikes em destaque; TOP 5 e desconto separados. Categoria → subcategoria → produto; ranking de cinco produtos; matriz expansível; taxa sobre receita bruta como apoio. | 86,17% · 17,28% · 527,51 Mil · 0,48%. Filtro local Categoria; drill e matriz. |
| [4. Territórios e clientes](capturas/marco17/depois_4.png) | Loja e Pessoa comparados por compradores e participação na receita. Ranking territorial com retorno ao grupo; tabelas de compradores/ticket e de territórios. | 635 · 73,27% · 18.484 · 26,73%; Southwest 22,02%; North America 72,24% no nível de grupo. |

O título “O QUE OS DADOS MOSTRAM” permanece nas quatro páginas. A narrativa estática é identificada como “Base completa · texto de referência”, com descoberta, evidência e limites em blocos separados; os indicadores e gráficos acompanham o recorte dos filtros. O aviso laranja no canto inferior esquerdo informa que, no Power BI Desktop em edição, os botões laterais usam Ctrl + clique, e que na leitura o clique é simples.

O relatório tem 112 visuais (27, 27, 29 e 29 por página): 56 caixas de texto, 19 cartões, 13 segmentadores, 4 navegadores, 4 botões, 4 imagens, 3 gráficos de colunas, 3 de barras, 2 de linhas, 3 tabelas e 1 matriz. Nenhum está fora do canvas e não há sobreposição entre visuais interativos. Todos têm texto alternativo e ordem de tabulação.

## D. Storytelling e evidência numérica

Os números abaixo foram consultados no motor da cópia final reaberta offline (seção H) e coincidem com a [referência homologada do Marco 16](verificacoes_marco16.json).

| Afirmação | Evidência e ressalva |
|---|---|
| Receita total US$ 109.846.381,3872 | `[Receita Líquida]`, global; 31.465 pedidos, 274.914 itens, 19.119 compradores. |
| Receita 2024/2023 cresce 38,18% | US$ 31.604.921,9438 → 43.671.889,4910; ambos têm 12 meses. 2022 tem 8 meses e 2025 tem 6. |
| Ticket 2024/2023 cai 62,85% | US$ 8.251,9378 → 3.065,9849 (−62,8453%). Pedidos 3.830 → 14.244. Sem afirmação causal. |
| Bikes concentra 86,17%; cinco produtos somam 17,28% | KPIs 08 e 10 distintos. A medida oficial de TOP 5 mantém receita DESC e nome ASC no desempate. |
| Desconto US$ 527.507,9262; taxa 0,477928% | `[Desconto Total] / [Receita Bruta]`; não é receita líquida nem margem. |
| Loja: 635 compradores e 73,27% da receita | US$ 80.487.704,1665, contra US$ 29.358.677,2207 e 18.484 compradores Pessoa. 635 ÷ 19.119 = 3,32%. |
| North America 72,24%; Southwest 22,02% | O primeiro é grupo geográfico; o segundo é território. Nenhuma estimativa de potencial de mercado. |
| Junho/2025 tem receita mensal de US$ 47.491,55 | 29 datas, 01–29/06, cuja soma fecha com o mês. Somente Pessoa, com Clothing (US$ 15.900,23) e Accessories (US$ 31.591,32). O ponto baixo é preservado e rotulado; a base não demonstra o motivo. |

Receita não é lucro: a base não tem custos. Anos parciais não são apresentados como tendência anual.

## E. Modelo e medidas

Seis tabelas em Importação com partições prontas, quatro relacionamentos ativos e 23 medidas: as 17 anteriores, com expressões e formatos preservados, e seis auxiliares de apresentação descritas em [medidas_de_apresentacao.json](fontes_de_edicao/design_marco17/medidas_de_apresentacao.json), na pasta “4. Apresentação · Marco 17”. Colunas, partições e a medida de carga de `etl_control` não foram editadas.

Os dez KPIs oficiais continuam vinculados a visuais: receita, pedidos, itens e clientes na página 1; crescimento anual e ticket na 2; participação por categoria, TOP 5 e desconto na 3; participação por território, clientes e ticket na 4. As auxiliares não substituem nenhum deles:

- `Variação do Ticket 2024 × 2023` alimenta o cartão de apoio da página 2.
- `Participação de Bikes no Recorte` alimenta o cartão dominante da página 3. Ele leva o rótulo “KPI 08 · Bikes na receita do recorte” porque, para Bikes, o valor é o do KPI 08; a medida oficial `Participação na Receita (Categoria)` permanece no gráfico e na matriz da mesma página.
- `Clientes Loja/Pessoa no Recorte` e `Receita Loja/Pessoa no Recorte (%)` alimentam os quatro cartões de perfil da página 4.

## F. Interatividade

Ano, Grupo e Tipo de cliente são segmentadores sincronizados nas quatro páginas (três grupos de sincronização, quatro segmentadores cada); Categoria é local da página 3. Os segmentadores aceitam múltiplos valores sem Ctrl. O navegador de páginas e o limpador de segmentadores são nativos. O drill detalha somente o próprio gráfico.

**Testes da execução (versões anteriores ao arquivo final).** Doze capturas `teste_*.png` foram feitas no candidato gerado às 13:49, antes do primeiro salvamento nativo; `teste_manual_ctrl_clique.png` e três `offline_*.png`, no primeiro salvamento nativo (15:24); cinco `offline_final_*.png`, no salvamento das 16:03. Cobrem filtros combinados (Ano 2024, Europe e Loja), sincronização, multisseleção, filtro local e isolamento de Categoria, cross-filter pela linha Loja da tabela de compradores, drill nas quatro páginas, matriz expandida, limpeza de segmentadores e retorno do drill com o filtro de ano mantido. Os valores visíveis nessas capturas coincidem com os da conferência final nos mesmos recortes. O Ctrl + clique físico em navegação lateral e em “Limpar segmentadores” foi confirmado manualmente pelo usuário nessa etapa.

O candidato das 13:49 ainda tinha outro título e subtítulo no gráfico territorial e uma linha de total na tabela de compradores, ajustados antes do primeiro salvamento nativo. Entre esse primeiro salvamento e o arquivo final diferem apenas 16 visuais: os 13 segmentadores (largura 180 → 196 px, texto do cabeçalho 12 → 11 pt), uma nota de escopo da página 1 e os dois cartões da seção G. Navegadores, botões de limpeza, gráficos, tabelas e matriz são idênticos byte a byte; por isso o teste manual de Ctrl + clique não foi repetido.

**Testes da conferência final (arquivo final reaberto offline).** Feitos pela interface de acessibilidade do Desktop, que aciona os próprios controles do relatório sem simular mouse ou teclado. Os valores esperados vêm das consultas DAX do mesmo motor.

| Teste | Resultado observado | Captura |
|---|---|---|
| Ano = 2024 na página 1 | 43,67 Mi · 14.244 · 131.936 · 11.145 | [filtro](capturas/marco17/final_filtro_ano2024_p1.png) |
| Drill no ponto jan/2024 | Título passa a “Receita diária · jan/2024 (US$)”; cartões inalterados | [drill](capturas/marco17/final_drill_jan2024_p1.png) |
| Drill up | Volta a “Receita mensal · jan/2024 a dez/2024 (US$)”; Ano = 2024 mantido | [retorno](capturas/marco17/final_retorno_mensal_p1.png) |
| Sincronização e drill na página 2 | Ano = 2024 chega à página; KPI 07 segue 38,18%; KPI 04 = 3.065,98; pedidos por trimestre somam 14.244 | [trimestres](capturas/marco17/final_drill_trimestre_p2.png) |
| Página 4 com Ano = 2024 | Loja 554 e 75,31%; Pessoa 10.591 e 24,69% | [perfis](capturas/marco17/final_filtro_ano2024_p4.png) |
| Multisseleção 2023 + 2024 | 75,28 Mi; 18.074 pedidos | [multisseleção](capturas/marco17/final_multisselecao_p1.png) |
| Categoria = Accessories | Bikes 0,00%; TOP 5 65,01%; desconto 6,69 Mil; taxa 0,52% | [categoria](capturas/marco17/final_categoria_accessories_p3.png) |
| Isolamento do filtro local | Página 4 mantém 635 · 73,27% · 18.484 · 26,73% | [isolamento](capturas/marco17/final_categoria_isolada_p4.png) |
| Categoria → subcategoria → produto | Road, Mountain e Touring Bikes; depois produtos; dois drill up retornam às quatro categorias | [subcategorias](capturas/marco17/final_drill_subcategoria_p3.png) |
| Território → grupo | North America 72,24%; Europe 18,06%; Pacific 9,70%; a tabela externa não muda | [grupos](capturas/marco17/final_drill_grupo_p4.png) |
| Ano 2024 + Europe + Loja | 6,32 Mi · 295 · 21.180 · 104; KPI 07 210,76%; ticket 21.432,25; Loja 104 e 100% | [combinados](capturas/marco17/final_filtros_combinados_p2.png) |
| Matriz: expandir Bikes | Road, Mountain e Touring Bikes somam US$ 94.651.172,70 | [matriz](capturas/marco17/final_matriz_expandida_p3.png) |

Os filtros foram desfeitos pelos próprios segmentadores e a cópia foi fechada sem salvar.

## G. Correção feita na conferência final

A renderização em pixels físicos mostrou um defeito que as capturas anteriores, reduzidas de 125% para 100%, não deixavam distinguir: nos dois cartões pequenos da coluna editorial, o valor de 27 pt não cabia nos 82 px de altura e era cortado na base, com a vírgula ilegível — [“3.491.07” no KPI 04 da página 2](capturas/marco17/correcao_antes_p2.png) e [“0.48%” no apoio de desconto da página 3](capturas/marco17/correcao_antes_p3.png).

A correção altera duas propriedades em cada cartão: fonte do valor de 27 para 20 pt e preenchimento superior de 12 para 4 px. Posição, tamanho, consultas, medidas e todos os outros visuais ficaram como estavam. O procedimento seguiu a regra de entrega:

1. O ajuste foi aplicado em cópia isolada; o candidato diferia do oficial somente nessas quatro propriedades e mantinha o `DataModel` idêntico. A parte `SecurityBindings`, vinculada ao conteúdo anterior, foi retirada do candidato e recriada pelo Desktop no salvamento.
2. O candidato foi aberto no Desktop e as páginas 2 e 3 foram conferidas: [3.491,07](capturas/marco17/depois_2.png) e [0,48%](capturas/marco17/depois_3.png) aparecem inteiros.
3. Com a página 1 ativa, o arquivo foi salvo pelo próprio Desktop às 17:36. Em relação ao arquivo das 16:03, o resultado difere só nos dois cartões; as outras 124 partes do relatório são idênticas byte a byte.
4. Uma cópia idêntica do arquivo salvo foi reaberta offline e validada (seção H). Só então substituiu o arquivo oficial.

O gerador recebeu os mesmos valores e perdeu duas sobras que o Desktop já descartava ao salvar (uma propriedade inexistente nos segmentadores e cabeçalhos de linha aplicados a tabelas simples). Executado numa cópia isolada das fontes, ele reproduz as 126 partes do relatório salvo: 111 são idênticas ou equivalentes em JSON e 15 diferem apenas na URI de schema, que o Desktop atualiza ao salvar. O gerador continua sendo fonte de edição; não substitui a abertura e o salvamento no Desktop.

O utilitário [validar_modelo.ps1](fontes_de_edicao/design_marco17/validar_modelo.ps1) falhava no Windows PowerShell 5.1 porque estava em UTF-8 sem BOM e os nomes acentuados das medidas eram lidos como ANSI. Foi regravado com BOM e conferido nesse interpretador.

## H. Verificações finais

| Verificação | Resultado |
|---|---|
| Arquivo oficial | 2.904.719 bytes; SHA-256 `15332d15…b663c`; ZIP íntegro, 133 partes, `SecurityBindings` gravado pelo Desktop no salvamento. |
| Reabertura offline | Cópia idêntica aberta no Desktop com Docker parado e portas 5433 e 8080 fechadas, antes e depois. Nenhum serviço foi iniciado ou parado e nenhuma credencial foi pedida para abrir o relatório. Fechada sem salvar; hash inalterado. |
| Modelo no motor | Seis partições em Importação, estado Ready; 23 medidas; quatro relacionamentos ativos; 121.317 linhas de fato; datas de 30/05/2022 a 29/06/2025. |
| Consultas DAX | 52 consultas em 11 recortes, registradas em [consultas_marco17.json](consultas_marco17.json). 572 valores numéricos e 193 textuais iguais aos da reabertura offline do salvamento das 16:03, sem divergências. |
| Referência do Marco 16 | 312 valores numéricos dos 11 recortes, seis contagens de tabelas e os dois limites de datas iguais à referência homologada, sem divergências (tolerâncias 1e-8 absoluta e 1e-10 relativa). A execução registrou 321 comparações históricas e 502 antes/depois das medidas auxiliares, também sem divergências. |
| Quatro páginas | Renderizadas na reabertura; nenhum título truncado, texto sobreposto ou visual fora da página. |
| Interações | Tabela da seção F. |
| Fontes PBIP | As 126 partes `Report/` do PBIX são idênticas byte a byte às de `fontes_de_edicao/powerbi/`. O TMDL exportado do motor da reabertura é igual ao versionado em 10 de 11 arquivos; `database.tmdl` difere apenas no identificador de sessão do banco. O TMDL versionado é desserializado sem erros pela biblioteca TOM. |
| Abertura do PBIP | Uma cópia dos 140 arquivos versionados, com fins de linha LF como num clone, abre no Desktop com quatro páginas, seis tabelas, 23 medidas e quatro relacionamentos. Os visuais ficam em branco até a atualização, porque o PBIP não leva o cache de dados ([captura](capturas/marco17/fontes_pbip_abertas.png)). |
| Arquivos protegidos | Sem diferença contra `ec5c475` (seção A). |

## I. Capturas

Todas são capturas reais da janela do Power BI Desktop, sem retoque. Estão em `capturas/marco17/`.

| Arquivos | Versão mostrada | Resolução |
|---|---|---|
| `antes_1..4` | Marco 16 (`396500c8…`) | 1938 × 1038 |
| `depois_1..4`, `final_*` (12) | Arquivo final (`15332d15…`), reaberto offline | 1938 × 1038 |
| `correcao_antes_p2`, `correcao_antes_p3` | Salvamento das 16:03 (`c2db8f9c…`), com o corte dos cartões | 1938 × 1038 |
| `fontes_pbip_abertas` | Fontes PBIP versionadas, sem cache de dados | 1938 × 1038 |
| `offline_final_*` (5) | Salvamento das 16:03 | 1536 × 816 |
| `offline_*` (3), `teste_manual_ctrl_clique` | Primeiro salvamento nativo, 15:24 | 1536 × 816 |
| `teste_*` (12 restantes) | Candidato das 13:49, antes do primeiro salvamento | 1536 × 816 |

As capturas de 1938 × 1038 foram feitas em pixels físicos, com a janela maximizada em tela de 1920 × 1080 a 125%, faixa de opções e painéis recolhidos e Ajustar à página. Nas do Marco 16 o painel de filtros foi recolhido só na exibição. As de 1536 × 816 são da execução e foram reduzidas pela ferramenta de captura; nelas textos pequenos perdem linhas de pixels e os segmentadores ainda aparecem com 180 px. As primeiras versões de `antes_*` e `depois_*`, nessa resolução, foram substituídas pelas atuais para que a comparação use o mesmo método dos dois lados.

## J. Histórico da execução

- Preparação: leitura da auditoria e das referências do Marco 16, direção de arte, gerador e quatro fundos SVG. As seis medidas auxiliares foram adicionadas pela API TOM numa cópia de trabalho, avaliadas em onze recortes e salvas pelo Desktop.
- O Desktop usado na execução foi o runtime oficial 2.159.1231.0, com assinatura Microsoft válida, extraído em pasta temporária e sem instalação global. A conferência final usou o Power BI Desktop da Microsoft Store, na mesma versão. Nenhuma DLL, executável ou instalador foi versionado.
- Cada abertura do Desktop exibiu um pedido opcional de e-mail, sempre cancelado manualmente pelo usuário. Nenhum login foi feito e nenhum diálogo de autenticação foi automatizado. Quando a área de trabalho do Windows estava bloqueada, o controle de interface foi interrompido até o usuário desbloqueá-la.
- O disco C: chegou a cerca de 40 MB livres; o usuário liberou espaço e a execução prosseguiu. Nenhum arquivo pessoal foi removido e nenhum processo foi encerrado à força.
- A primeira passagem visual encontrou textos cortados, contagens arredondadas, navegação truncada e tabelas com pouca altura; o gerador foi corrigido e produziu os candidatos seguintes.
- 15:24, primeiro salvamento nativo do redesign (SHA-256 `85a54ff0…`); reabertura offline com 52 consultas e 572 valores sem divergências.
- 16:03, segundo salvamento nativo, com os segmentadores ampliados para 196 px e a nota de escopo de jun/2025; nova reabertura offline, cópia fechada sem salvar. Esse arquivo substituiu o PBIX do Marco 16 no commit `d3bdd38` e as fontes foram sincronizadas com ele.
- A execução terminou antes do fechamento documental: a auditoria e o arquivo de verificações ainda descreviam o estado das 14:08.
- 17:00 em diante, conferência final: inventário, salvaguarda, verificação independente do arquivo das 16:03, correção da seção G, capturas na mesma resolução e este registro.

## K. Limitações e pontos para a avaliação do usuário

1. Na página 1, o título “KPI 03 · Itens vendidos” ocupa duas linhas no cartão de 168 px, e o número fica cerca de 10 px abaixo dos vizinhos. O texto está completo e legível. Encurtá-lo para “KPI 03 · Itens” resolveria o alinhamento, mas muda a redação de um KPI; a decisão ficou com o usuário.
2. O título dinâmico da série mensal troca para “Receita diária” quando o drill é feito num ponto, que é o caminho indicado no subtítulo. Os botões nativos “próximo nível” e “expandir” mostram os dias mantendo o título mensal. O comportamento vem do Marco 16 e a medida não foi alterada.
3. Com uma única categoria selecionada na página 3, a barra ocupa 100% do eixo e o rótulo fica dentro dela, com contraste baixo. O mesmo valor aparece na matriz.
4. No Desktop em edição, navegação lateral e limpeza exigem Ctrl + clique; as abas inferiores funcionam com clique simples. O aviso laranja explica a diferença.
5. Nesta tela, Ajustar à página arredonda o zoom para 72% e deixa cerca de 3 px da base da página fora da área visível; não há conteúdo nessa faixa.
6. `database.tmdl` das fontes guarda o identificador de sessão do motor de onde o TMDL foi exportado. É inócuo: o PBIP abre normalmente.

Pendências que dependem do usuário: a avaliação estética final e a publicação da branch.

## L. Como abrir e publicar

Abra `powerbi/dashboard_adventureworks.pbix` no Power BI Desktop. Ele contém os dados e não precisa de PostgreSQL, Airflow ou atualização. Se o Desktop pedir um e-mail ao iniciar, cancele: o relatório abre sem login.

Para publicar depois da avaliação, envie a branch `feat/marco17-redesign-dashboard` com os commits listados por `git log main..HEAD --oneline`. A mesclagem em `main` e o envio ao AVA são decisões do usuário.

Fontes oficiais consultadas: [temas](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-report-themes), [elementos visuais](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-visual-elements-for-reports), [acessibilidade](https://learn.microsoft.com/pt-br/power-bi/create-reports/desktop-accessibility-creating-reports), [navegadores](https://learn.microsoft.com/en-us/power-bi/create-reports/button-navigators), [drill](https://learn.microsoft.com/en-us/power-bi/explore-reports/end-user-drill) e [download do Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494).
