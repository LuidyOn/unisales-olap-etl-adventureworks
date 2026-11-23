# Marco 17 — redesign visual e storytelling

Data: 23/11/2026. Branch local: `feat/marco17-redesign-dashboard`.

**Estado: primeira passagem visual real concluída nas quatro páginas do candidato; ajustes de legibilidade preparados no gerador. Salvamento final bloqueado por falta de espaço em disco. Marco 17 ainda não concluído. O PBIX oficial permanece na versão estável do Marco 16.**

## A. Git e preservação

- HEAD inicial: `ec5c4755121ba7ed05b95dbd6b5f9cebcdce3602`, presente tanto em `main` quanto em `origin/main` após `git fetch origin`.
- Commit `6aab2ab` também confirmado no histórico. Árvore inicial limpa; aviso de leitura de `logs/dag_processor/latest` não representa alteração versionada.
- Origin: `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git`.
- Branch dedicada criada a partir dessa `main`, sem pull, merge, reset ou reescrita do histórico.
- Nenhum push, publicação no Power BI Service ou envio ao AVA.
- PBIX estável: `powerbi/dashboard_adventureworks.pbix`, 2.975.327 bytes; SHA-256 `396500c8c0563f70626f1ad29f33d7ea2d681c11bbfbda70a541d7991d872c81`.
- Esse arquivo não foi substituído. Seu SHA-256 continua igual ao inicial.
- Backup do PBIX e das fontes feito em `%LOCALAPPDATA%/Temp/adventureworks_marco17/`, fora do Git. A versão publicada do Marco 16 também permite recuperação pelo HEAD inicial.
- Hashes dos arquivos de `dags/`, `sql/`, `docker/`, `scripts/`, `docker-compose.yml` e do artigo DOCX conferidos sem mudanças. Nenhum refresh ou reprocessamento executado.
- O commit de preparação, sua mensagem e o HEAD local final podem ser consultados com `git log main..HEAD --oneline`. Este documento não tenta inserir o hash do commit que o contém.

## B. Inspeção e direção de arte

Foram lidos o prompt integral, a auditoria e as referências numéricas do Marco 16. Foram inspecionadas visualmente as quatro capturas reais já versionadas: [executiva](capturas/marco16/depois_1.png), [evolução](capturas/marco16/depois_2.png), [produtos](capturas/marco16/depois_3_offline.png) e [territórios](capturas/marco16/depois_4_offline.png).

O desenho anterior repete cartões de peso semelhante, gráficos enquadrados do mesmo modo e uma narrativa lateral longa. A nova composição estabelece métricas dominantes e páginas com funções diferentes. A [direção de arte](fontes_de_edicao/design_marco17/direcao_de_arte.md) foi registrada antes da implementação.

Canvas proposto: 1600 × 900, mantendo 16:9; sidebar de 204 px, área analítica de 992 px e coluna editorial de 320 px. Azul institucional #2857A4, vermelho #ED3239, navy #142F56, superfícies claras e tipografia padrão Segoe UI. A marca conserva os mesmos bytes. Laranja fica na orientação dos botões laterais.

Quatro SVGs próprios, editáveis e sem textos/números/gráficos incorporados geram os PNGs de fundo. As informações continuam em objetos nativos do Power BI. A implementação está em [redesenhar.py](fontes_de_edicao/design_marco17/redesenhar.py).

Foram coletadas novas capturas antes no Desktop, com a janela maximizada, Ajustar à página e painéis recolhidos: [página 1](capturas/marco17/antes_1.png), [página 2](capturas/marco17/antes_2.png), [página 3](capturas/marco17/antes_3.png), [página 4](capturas/marco17/antes_4.png).

As quatro páginas do candidato foram observadas diretamente no Desktop em 1536 × 816, Ajustar à página, com painéis recolhidos. A composição mostrou a nova hierarquia; a revisão encontrou textos cortados, contagens arredondadas automaticamente e tabelas com poucas linhas visíveis. O gerador foi corrigido para desligar títulos nativos herdados nas caixas de texto, exibir contagens exatas, ampliar eixos e reequilibrar as tabelas. Essas correções ainda não foram renderizadas. **Não existem capturas depois homologadas neste marco.** A comparação final na mesma resolução permanece obrigatória.

## C. Fontes das quatro páginas

| Página | Alteração implementada nas fontes | Validação pendente |
|---|---|---|
| Visão executiva | Receita ocupa o cartão dominante em navy; pedidos, itens e clientes ficam secundários. Série mensal central; cobertura anual abaixo. Nota específica para jun/2025 e ajuda mês → dia → mês junto ao gráfico. | Tamanho aparente, rótulos, ponto final, drill com filtros e retorno no PBIX salvo. |
| Evolução das vendas | Receita 2024/2023 e variação do ticket ficam lado a lado. Pedidos e ticket mantêm exploração por período; sazonalidade ganha espaço; tabela anual vira evidência complementar. Ticket do recorte recebe escopo explícito. | Nova medida no motor, interação com Grupo/Tipo, meses completos, tabelas e hierarquias. |
| Produtos e categorias | Participação de Bikes vira destaque; TOP 5 e desconto ficam separados. Matriz mais compacta; taxa sobre receita bruta aparece como apoio, sem sugerir margem. | Coerência dos denominadores com Categoria, TOP 5 estável, nomes completos e expansão da matriz. |
| Territórios e clientes | Duas composições com compradores e participação na receita para Loja e Pessoa. Ranking geográfico maior. Tabela de compradores/ticket e tabela territorial preservadas; comparação redundante de receita absoluta substituída pelos destaques. | Cartões por perfil, cross-filter na tabela, filtros sincronizados e drill por grupo/território. |

O título “O QUE OS DADOS MOSTRAM” permanece nas quatro páginas. A narrativa estática é identificada como “Base completa · texto de referência”, com descoberta, evidência e limites em blocos separados. Instruções operacionais passam para regiões próprias.

## D. Storytelling e evidência disponível

Os números abaixo vêm da [referência homologada do Marco 16](verificacoes_marco16.json), cujo hash do PBIX coincide com o arquivo inicial deste marco. Foram reconsultados no motor do Desktop: **321 comparações com a referência, sem divergências**; após incorporar as medidas auxiliares, outras **502 comparações dos cálculos existentes, sem divergências**. A validação do PBIX final salvo e reaberto ainda falta.

| Afirmação | Evidência de referência e ressalva |
|---|---|
| Receita total US$ 109.846.381,3872 | `[Receita Líquida]`, global; 31.465 pedidos, 274.914 itens, 19.119 compradores. |
| Receita 2024/2023 cresce 38,18% | US$ 31.604.921,9438 → 43.671.889,4910; ambos têm 12 meses. 2022 tem 8 meses e 2025 tem 6. |
| Ticket 2024/2023 cai aproximadamente 62,85% | Ticket de referência US$ 8.251,9378 → 3.065,9849; cálculo da variação feito sobre os valores disponíveis. Pedidos 3.830 → 14.244. Sem afirmação causal. |
| Bikes concentra 86,17%; cinco produtos somam 17,28% | KPIs 08 e 10 distintos. A medida oficial de TOP 5 mantém receita DESC e nome ASC no desempate. |
| Desconto US$ 527.507,9262; taxa 0,477928% | `[Desconto Total] / [Receita Bruta]`, não receita líquida e não margem. |
| Loja: 635 compradores e cerca de 73,27% da receita | Receita US$ 80.487.704,1665, contra US$ 29.358.677,2207 e 18.484 compradores Pessoa. |
| North America 72,24%; Southwest 22,02% | O primeiro é grupo geográfico; o segundo é território. Nenhuma estimativa de potencial de mercado. |
| Junho/2025 tem receita mensal de US$ 47.491,55 | Referência diária contém 29 datas, 01–29/06, cuja soma fecha com o mês. O ponto mensal baixo é preservado e rotulado. Consulta ao motor confirmou somente Pessoa, Clothing (US$ 15.900,23) e Accessories (US$ 31.591,32), sem Bikes, Components ou Loja. Não atribuir motivo à ausência desses segmentos nem explicar a queda somente pela cobertura parcial. |

Seis medidas auxiliares propostas estão em [medidas_de_apresentacao.json](fontes_de_edicao/design_marco17/medidas_de_apresentacao.json). As expressões originais de `fact_sales` foram preservadas, assim como colunas e partições; a medida de carga em `etl_control` não foi editada. As seis medidas foram adicionadas via TOM, avaliadas em onze recortes e salvas nativamente pelo Desktop na cópia de trabalho. Os indicadores globais de apresentação retornaram −62,8452737% de ticket, 86,1668555% para Bikes, 635/18.484 compradores e 73,2729683%/26,7270317% da receita. O candidato mantém exatamente o DataModel dessa cópia salva; ainda falta sua homologação visual e reabertura.

## E. Interatividade e bloqueio de execução

Os IDs dos segmentadores, grupos de sincronização e hierarquias existentes foram preservados nas fontes. Ano, Grupo e Tipo seguem globais; Categoria permanece local. Navegador nativo e limpador de segmentadores foram mantidos. O texto orienta Ctrl + clique nos botões laterais em edição e clique simples nas abas inferiores. Isso é configuração, não prova de uso.

Foram operadas as abas 1 → 2 → 3 → 4, recolhidos Filtros/Visualizações/Dados, maximizada a janela e coletadas as quatro páginas em Ajustar à página. O modelo com medidas foi salvo pelo Desktop. No redesign foram testados Categoria Accessories e Limpar segmentadores por Ctrl+Enter, além das quatro abas. Os testes completos de filtros sincronizados, navegação lateral, multisseleção e drill continuam pendentes. A ferramenta não oferece combinação de tecla mantida e clique físico; Ctrl+Enter poderá comprovar a ação equivalente, mas não deve ser registrado como Ctrl+clique de mouse.

Nesta máquina não havia instalação do Power BI Desktop. Foi obtido o runtime oficial 2.159.1231.0, com assinatura Microsoft válida, preparado temporariamente fora do repositório. A extração administrativa inicial por MSI falhou por espaço em disco; a extração dos arquivos foi concluída sem instalação global. Não há DLL, executável ou instalador novo na entrega versionada.

O aplicativo iniciou e expôs uma janela “Sem título - Power BI Desktop”, com pedido de e-mail. A captura retornou a tela de bloqueio do Windows. Nesse momento o controle de interface foi interrompido, conforme a [skill de controle do Windows](C:/Users/luiz.ferreira/.codex/plugins/cache/openai-bundled/computer-use/26.1027.30824/skills/computer-use/SKILL.md), cuja orientação determina: “If the Windows desktop is locked, stop immediately and ask the user to unlock the desktop.” Foi solicitado ao usuário desbloquear o Windows e cancelar o pedido de e-mail. Não foi operado login nem a tela de bloqueio. O usuário confirmou o desbloqueio e o cancelamento inicial. Uma interrupção posterior por Escape físico foi respeitada; após nova autorização, o controle foi retomado. A abertura do candidato criou novas instâncias com outro pedido de e-mail; foi solicitado seu cancelamento manual, sem login. Nenhum pedido de autenticação foi automatizado.

### Retomada de 23/11 — observações reais e impedimento atual

O usuário deixou o candidato visível após cancelar o pedido opcional de e-mail. Foram observadas as quatro páginas em primeira leitura, usando abas inferiores. Categoria **Accessories** retornou Bikes **0,00%**, TOP 5 **65,01%**, desconto **US$ 6,69 mil** e taxa **0,52%**. Selecionar o botão **Limpar segmentadores** e usar **Ctrl+Enter** restaurou os indicadores globais. Esse gesto equivalente não comprova Ctrl+clique físico.

O motor do candidato aberto executou **52 consultas**, com **23 medidas**. A comparação com a cópia nativamente salva com as auxiliares resultou em **572 comparações numéricas, zero divergências**, incluindo os indicadores novos. As expressões e formatos das 17 medidas anteriores permanecem idênticos. Nenhum refresh foi feito.

A primeira revisão visual exigiu correções: cabeçalhos/textos de uso cortados, contagens como “18 Mil” em vez de 18.484, fonte de navegação truncada e tabelas com área insuficiente. As correções estão em `redesenhar.py`, com sintaxe Python aprovada. As fontes PBIR e o candidato ainda refletem a primeira composição até que o gerador corrigido seja executado. Não salvar/publicar esse candidato como homologado.

O disco C: chegou a cerca de **40 MB livres**. Uma chamada de verificação não foi executada porque a revisão automática falhou ao iniciar por **“Espaço insuficiente no disco (os error 112)”**; não foi uma reprovação por insegurança. Leituras posteriores funcionaram. Foi solicitado ao usuário liberar pelo menos 2 GB, preservando a pasta temporária com o runtime e os backups. Não houve limpeza de arquivos pessoais nem alteração de serviços. O salvamento, a reabertura e a homologação offline completa continuam pendentes.

## F. Verificações realizadas e portões pendentes

| Verificação | Resultado observado |
|---|---|
| Preservação do PBIX oficial | SHA-256 e tamanho inalterados. |
| Preservação dos arquivos protegidos | Nenhuma divergência de hash. |
| Dez KPIs oficiais nas projeções PBIR | Todos continuam presentes. |
| Páginas | Quatro páginas, cada uma 1600 × 900 nas fontes. |
| Geometria | Zero objetos fora do canvas; zero sobreposição entre visuais interativos. |
| JSON | 120 arquivos de definição analisados. Schema 2.14 público permanece indisponível; a verificação de compatibilidade 2.12 exige normalizar apenas a URI declarada durante o teste. Não equivale a homologar o formato 2.14 no Desktop. |
| Sintaxe dos utilitários | Python e PowerShell analisados sem erro sintático; bibliotecas TOM e ADOMD oficiais carregaram. 40 consultas de referência foram executadas antes, mais consultas dos indicadores auxiliares depois. Nenhum refresh. |
| Candidato temporário | ZIP íntegro; `DataModel` idêntico à cópia com as seis medidas salva pelo Desktop. Quatro páginas renderizadas na primeira passagem; correções no gerador aguardam nova renderização e salvamento nativo. Não é entrega homologada. |
| PostgreSQL/Airflow | Docker já estava desligado; porta 5433 indisponível. Nenhum serviço foi iniciado/parado; estado original mantido. Isso não comprova navegação offline. |
| KPIs antes/depois no motor | 321 comparações contra Marco 16 e 502 antes/depois das auxiliares, sem divergências. Seis partições Import Ready, 23 medidas (17 anteriores + 6 auxiliares), quatro relacionamentos ativos. O [validador DAX/TOM](fontes_de_edicao/design_marco17/validar_modelo.ps1) registra onze recortes, evidências anuais e a borda temporal. Repetição sobre a cópia final reaberta ainda pendente. |
| Reabertura, salvamento e quatro páginas offline | Pendente por falta de espaço em disco. O pedido opcional de e-mail foi cancelado manualmente pelo usuário. |
| Comparação visual antes/depois | Pendente; nenhuma imagem simulada é apresentada como captura do Power BI. |

## G. Continuação segura e entrega

1. Liberar pelo menos 2 GB em C:, preservando `%LOCALAPPDATA%/Temp/adventureworks_marco17/`. Os arquivos extraídos e o runtime usam hardlinks; remover apenas a pasta de arquivos extraídos não recupera seus 2,89 GB, pois o runtime ainda precisa deles.
2. Executar o gerador corrigido em **outro candidato**, usando `baseline_estavel.pbix` e `modelo_apresentacao_salvo.pbix`. Nunca sobrescrever um arquivo aberto ou o PBIX oficial pelo gerador.
3. Abrir a nova cópia, conferir os quatro capítulos e corrigir qualquer corte restante. Validar contagens exatas, navegação completa, tabelas e datas da carga. Os 10 KPIs devem permanecer acessíveis.
4. Concluir filtros sincronizados, navegação lateral, multisseleção, cross-filter, drill e retorno. Registrar gestos reais; Ctrl+Enter já observado não equivale a Ctrl+clique físico.
5. Salvar nativamente e reabrir uma cópia com PostgreSQL/Airflow indisponíveis. Percorrer quatro páginas, filtros e drill; executar novamente `validar_modelo.ps1` no motor dessa cópia e comparar os resultados.
6. Capturar antes/depois na mesma resolução e modo. Somente após os portões técnicos, sincronizar fontes com o PBIX salvo, substituir o arquivo oficial e registrar hashes/commits locais, sem push ou merge.

Para abrir **a versão estável existente**, o caminho é `powerbi/dashboard_adventureworks.pbix`. **Ainda não há PBIX do Marco 17 pronto para aprovação visual.** Não publicar esta preparação como se fosse a entrega concluída. As fontes estão apenas na branch dedicada local; não executar push nem merge sem nova ordem do usuário.

Fontes oficiais consultadas: [temas](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-report-themes), [elementos visuais](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-visual-elements-for-reports), [acessibilidade](https://learn.microsoft.com/pt-br/power-bi/create-reports/desktop-accessibility-creating-reports), [navegadores](https://learn.microsoft.com/en-us/power-bi/create-reports/button-navigators), [drill](https://learn.microsoft.com/en-us/power-bi/explore-reports/end-user-drill) e [download do Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494).
