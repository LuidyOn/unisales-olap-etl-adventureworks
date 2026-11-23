# Marco 17 — redesign visual e storytelling

Data: 23/11/2026. Branch local: `feat/marco17-redesign-dashboard`.

**Estado: fontes preparadas e regressão numérica aprovada; revisão visual do candidato no Desktop pendente. Marco 17 ainda não concluído. O PBIX oficial permanece na versão estável do Marco 16.**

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

**Não existem capturas depois homologadas neste marco.** Fundos e definições PBIR não comprovam a renderização do Desktop. A comparação antes/depois na mesma resolução, com painéis recolhidos e Ajustar à página, permanece obrigatória.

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

Foram operadas as abas 1 → 2 → 3 → 4, recolhidos Filtros/Visualizações/Dados, maximizada a janela e coletadas as quatro páginas em Ajustar à página. O modelo com medidas foi salvo pelo Desktop. Ainda não foram executados os testes de filtros, navegação lateral, multisseleção ou drill no redesign. A ferramenta não oferece combinação de tecla mantida e clique físico; Ctrl+Enter poderá comprovar a ação equivalente, mas não deve ser registrado como Ctrl+clique de mouse.

Nesta máquina não havia instalação do Power BI Desktop. Foi obtido o runtime oficial 2.159.1231.0, com assinatura Microsoft válida, preparado temporariamente fora do repositório. A extração administrativa inicial por MSI falhou por espaço em disco; a extração dos arquivos foi concluída sem instalação global. Não há DLL, executável ou instalador novo na entrega versionada.

O aplicativo iniciou e expôs uma janela “Sem título - Power BI Desktop”, com pedido de e-mail. A captura retornou a tela de bloqueio do Windows. Nesse momento o controle de interface foi interrompido, conforme a [skill de controle do Windows](C:/Users/luiz.ferreira/.codex/plugins/cache/openai-bundled/computer-use/26.1027.30824/skills/computer-use/SKILL.md), cuja orientação determina: “If the Windows desktop is locked, stop immediately and ask the user to unlock the desktop.” Foi solicitado ao usuário desbloquear o Windows e cancelar o pedido de e-mail. Não foi operado login nem a tela de bloqueio. O usuário confirmou o desbloqueio e o cancelamento inicial. Uma interrupção posterior por Escape físico foi respeitada; após nova autorização, o controle foi retomado. A abertura do candidato criou novas instâncias com outro pedido de e-mail; foi solicitado seu cancelamento manual, sem login. Nenhum pedido de autenticação foi automatizado.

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
| Candidato temporário | ZIP íntegro; `DataModel` idêntico à cópia com as seis medidas salva pelo Desktop. As definições visuais foram aplicadas em candidato separado. Falta sua renderização, revisão e salvamento nativo; não é entrega homologada. |
| PostgreSQL/Airflow | Docker já estava desligado; porta 5433 indisponível. Nenhum serviço foi iniciado/parado; estado original mantido. Isso não comprova navegação offline. |
| KPIs antes/depois no motor | 321 comparações contra Marco 16 e 502 antes/depois das auxiliares, sem divergências. Seis partições Import Ready, 23 medidas (17 anteriores + 6 auxiliares), quatro relacionamentos ativos. O [validador DAX/TOM](fontes_de_edicao/design_marco17/validar_modelo.ps1) registra onze recortes, evidências anuais e a borda temporal. Repetição sobre a cópia final reaberta ainda pendente. |
| Reabertura, salvamento e quatro páginas offline | Pendente: a interface foi desbloqueada, mas a nova instância aguarda cancelamento manual do pedido de e-mail. |
| Comparação visual antes/depois | Pendente; nenhuma imagem simulada é apresentada como captura do Power BI. |

## G. Continuação segura e entrega

1. Desbloquear o Windows e cancelar o pedido de e-mail no Desktop. Abrir a cópia estável de trabalho, sem atualizar dados.
2. Capturar as quatro páginas antes em Ajustar à página, com os painéis recolhidos, e consultar os KPIs no motor.
3. Adicionar as seis medidas auxiliares por TOM; salvar uma cópia de trabalho pelo Desktop, preservando as 17 medidas anteriores.
4. Gerar o candidato com `redesenhar.py`, usando o PBIX estável como baseline e a cópia com medidas como candidate. Abrir, verificar e ajustar no Desktop.
5. Concluir as duas passagens visuais, filtros, cross-filter, navegação, limpeza, Categoria local, drill e retorno. Salvar e reabrir.
6. Validar uma cópia com PostgreSQL/Airflow indisponíveis, incluindo as quatro páginas e consultas de referência. Manter os serviços no estado inicial.
7. Somente depois de todos os portões, substituir `powerbi/dashboard_adventureworks.pbix`, sincronizar as fontes com o arquivo salvo, coletar hashes e capturas finais e criar os commits locais de homologação.

Para abrir **a versão estável existente**, o caminho é `powerbi/dashboard_adventureworks.pbix`. **Ainda não há PBIX do Marco 17 pronto para aprovação visual.** Não publicar esta preparação como se fosse a entrega concluída. As fontes estão apenas na branch dedicada local; não executar push nem merge sem nova ordem do usuário.

Fontes oficiais consultadas: [temas](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-report-themes), [elementos visuais](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-visual-elements-for-reports), [acessibilidade](https://learn.microsoft.com/pt-br/power-bi/create-reports/desktop-accessibility-creating-reports), [navegadores](https://learn.microsoft.com/en-us/power-bi/create-reports/button-navigators), [drill](https://learn.microsoft.com/en-us/power-bi/explore-reports/end-user-drill) e [download do Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494).
