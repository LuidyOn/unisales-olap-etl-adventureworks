# Marco 17 — direção de arte

Conceito escolhido antes da implementação: editorial executivo claro, com identidade Salesiano Dom Bosco. A página abre com uma descoberta e dá ao leitor uma sequência de evidência, exploração e ressalva. A marca original permanece legível, sem distorção.

Canvas 1600 × 900, mesma proporção 16:9 do original. Margens de 24 px; sidebar de 204 px; área analítica de 992 px; coluna editorial de 320 px. Intervalos de 16 ou 24 px. Fundos vetoriais próprios contêm apenas geometria. Todos os títulos, números, textos e controles permanecem nativos.

Paleta derivada da marca: azul #2857A4, vermelho #ED3239; navy #142F56 para destaque; texto #20334B; secundário #52657D; superfícies #F5F7FB, #EAF0F9 e branco. Laranja #FFF0DC exclusivamente na orientação de navegação. Cor nunca substitui rótulos, sinais ou unidades.

Tipografia planejada: Segoe UI e Segoe UI Semibold, disponíveis no Windows. Títulos 28 pt, descobertas 22–24 pt, métricas dominantes 42–48 pt, métricas secundárias 28–34 pt, texto 12–14 pt, eixos e tabelas 11–12 pt. Na revisão real em Ajustar à página, os títulos ficaram em 25 pt, os cartões de perfis em 38 pt, os cabeçalhos dos filtros em 11 pt e a navegação em 11 pt. Os filtros foram ampliados para 196 px. Contagens usam valores exatos; tabelas usam 11 pt e eixos 12 pt.

Componentes: KPI dominante em navy, KPI secundário sem moldura pesada, gráfico com título interpretativo e escala explícita, tabela com linhas discretas e números alinhados, coluna “O QUE OS DADOS MOSTRAM” com escopo visível, ajuda de drill junto aos gráficos, navegação nativa com estado selecionado.

| Página | Composição e descoberta | Evidência preservada |
|---|---|---|
| Visão executiva | Receita dominante; série mensal como eixo central; cobertura anual como apoio | Quatro KPIs, série mês → dia, receita ano → trimestre → mês; término da base identificado |
| Evolução das vendas | Crescimento da receita e redução do ticket em paralelo | Anos completos 2023/2024, pedidos e ticket por período, sazonalidade e tabela anual; ticket do recorte identificado |
| Produtos e categorias | Bikes recebe o destaque principal; TOP 5 aparece separado | Participação por categoria, ranking de cinco produtos, desconto total, taxa sobre receita bruta, matriz expansível |
| Territórios e clientes | Loja e Pessoa comparados por compradores e participação na receita | Ranking territorial, grupos distintos dos territórios, tabela geográfica, compradores e ticket por pedido |

Os filtros gerais mantêm IDs e grupos de sincronização; Categoria continua local. Os dez KPIs oficiais e todas as expressões anteriores serão preservados. Medidas de apresentação adicionais precisam de teste no motor do PBIX. Afirmações estáticas estarão identificadas como base completa.

A aceitação depende de capturas reais antes/depois na mesma resolução, revisão das quatro páginas salvas e reabertas, testes de filtros/drill, comparação dos KPIs e prova de abertura com PostgreSQL/Airflow indisponíveis. O PBIX oficial só será substituído depois desses testes.

Execução final em 23/11/2026: os portões foram concluídos no Desktop 2.159.1231.0. A auditoria do Marco 17 reúne as quatro comparações reais, os gestos executados e a reabertura offline. A direção foi mantida; as iterações corrigiram cortes, contagens arredondadas, altura de tabelas e identificação de escopo. Na conferência final, os dois cartões de apoio da coluna editorial (82 px de altura) passaram de 27 para 20 pt, com preenchimento superior de 4 px, porque o valor era cortado na base.
