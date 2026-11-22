# Marco 10 — auditoria, simplificação e conformidade

Data: 21/11/2026, America/Sao_Paulo. Projeto: AdventureWorks OLTP → PostgreSQL → Airflow → SQL/Power BI. A execução técnica foi concluída com as pendências humanas listadas na seção G. Os resultados reproduzíveis estão em `validacoes_marco10.json`; a matriz completa dos 22 reforços está em `conformidade_academica.md`.

## A. Diagnóstico das mudanças anteriores

A auditoria começou em `main`, HEAD `6c3681624df0db7bc7d678128a771e5322ff9ba1`. O fetch e `git ls-remote` confirmaram esse mesmo SHA em `origin/main`: zero commits locais à frente/atrás. Não havia diferença rastreada. O único untracked era `docs/.~lock.artigo_olap_etl_adventureworks.docx#`, criado pelo LibreOffice aberto. O aluno salvou/fechou o documento; a trava desapareceu sem exclusão forçada. Não havia `.env` no checkout.

O Docker estava parado. Após iniciar a instalação existente, foram encontrados apenas containers/volume de outro trabalho, que não foram modificados. Não existiam containers, imagens ou volume AdventureWorks deste projeto nesta instalação. Foi criado **um volume novo**, com senhas/chaves aleatórias em `.env` ignorado, e baixadas as imagens já previstas no Compose. A preparação da origem extraiu 69 CSVs e ajustou o formato de 15, carregando as 68 tabelas OLTP. Isso não recupera o metadatabase antigo: as oito execuções anteriores continuam evidências históricas, não registros encontrados no banco novo.

No artigo, a Figura 1 continua sendo o PlantUML original, com atribuição verdadeira. O DBML já existia, mas não havia evidência de exportação pelo dbdiagram.io. Quadro 1 e Tabelas 1–2 são três tabelas nativas do Word, sem objetos Excel incorporados; nenhum arquivo de planilha foi encontrado no repositório. O DOCX é válido e a revisão técnica ficou com nove páginas renderizadas. O acabamento final das tabelas foi preservado para outra etapa.

O PBIX era um arquivo ZIP/binário real de 2.932.339 bytes, com `DataModel` de 2.839.514 bytes. As 81 partes do relatório correspondem ao PBIP: diferenças textuais eram serialização de JSON, não mudanças de conteúdo. No motor do Desktop 2.159.883.0, seis partições são Importação, quatro relações são ativas N:1 com filtro único e as 16 medidas são iguais ao TMDL. Não foi feita equivalência binária de todos os metadados do modelo; foram comparados expressões, consultas de partição, relações e resultados.

As quatro páginas abriram com dados. KPI 10 está corretamente destacado em 17,28%; Salesiano, fundos, logotipo, ausência de pizza/rosca e narrativa lateral foram preservados. A narrativa informa “Período completo, sem filtros”. O arquivo salvo abriu na página 1 com filtros em Todos. Há grupos de sincronização para ano/grupo/tipo nas quatro páginas; foi testado de verdade o grupo Europe ao navegar da página 4 à 2, com crescimento de 172,10%. Também foram testados limpar segmentadores e avanço/retorno da hierarquia temporal. As demais hierarquias e todos os botões laterais não foram exaustivamente clicados.

Lacunas reais encontradas no código: `schedule=None`, ausência de limite de runs sobre staging compartilhada com `TRUNCATE`, conexão somente por variável de ambiente, callbacks `lambda` e comentários extensos. Os textos também exigiam apresentação do Dashboard já dispensada, afirmavam de forma ampla que todo KPI seguia o filtro de ano e omitiam limitações de datas tardias e transações separadas. Essas divergências foram corrigidas sem mudar indicadores, grão ou layout.

## B. Estrutura mínima e preservação

**Projeto exato:** `D:\Aplicativos\VSCode\Github\unisales-olap-etl-adventureworks`.

**Auxiliares exatos:** `D:\Aplicativos\VSCode\Github\Auxiliares\AdventureWorks_Marco10_2026-11-21`.

Não houve mudança da raiz ou de `.git`. O inventário inicial classifica os 142 arquivos rastreados, com tamanho/hash, no JSON de validações. Diretórios internos do PBIP são classificados em conjunto como fontes editáveis legítimas.

Antes:

```text
unisales-olap-etl-adventureworks/
├── .git/, .env.example, Compose, requisitos, README
├── dags/, sql/, scripts/, docker/
├── powerbi/ (PBIX, PBIP, fontes, gerador)
├── docs/ (artigo, diagrama, dicionário, KPIs, evidências,
│          documentação longa, guia_de_estudo, storytelling)
└── config/, plugins/, logs/, data/ (montagens)
```

Depois:

```text
Github/
├── unisales-olap-etl-adventureworks/       Projeto, mesma raiz Git
│   ├── .git/, .env.example, Compose, requisitos, README
│   ├── dags/, sql/, scripts/, docker/
│   ├── powerbi/                          entrega + fontes completas
│   ├── docs/                             artigo, evidências, dicionário,
│   │                                     KPIs, DBML, matriz e relatório
│   └── config/, plugins/, logs/, data/    montagens preservadas
└── Auxiliares/
    └── AdventureWorks_Marco10_2026-11-21/
        ├── antes/                        nove cópias verificadas
        ├── validacao/                    scripts, resultados e prévias
        ├── transferencias.json
        ├── RELATORIO_FINAL_MARCO10.md
        └── estado_git_final.json
```

| Classificação | Itens e decisão |
|---|---|
| Essencial para executar | Compose, DAG, SQL, scripts de preparação/cadastro, inicialização, configuração de exemplo, requisitos e README mantidos |
| Essencial para entregar | PBIX com dados, DOCX, imagens/evidências, dicionário, KPIs e matriz de conformidade mantidos |
| Fonte editável ainda usada | PBIP completo, TMDL/PBIR, temas/fundos/logo, DBML, gerador e fórmulas DAX mantidos; nenhum componente interno foi apagado |
| Auxiliar para estudo/produção | `docs/guia_de_estudo.md` e `docs/storytelling.md` transferidos para `Auxiliares/…/antes/docs/`, depois de cópia SHA-256 e leitura verificadas |
| Histórico de produção | Cópias anteriores de README, artigo, PBIX, documentação técnica, conformidade, evidências e README Power BI preservadas junto aos dois guias: nove arquivos ao todo |
| Temporário/runtime | `.env`, dados baixados, caches, logs e prévias ficam ignorados; trava de documento deixou de existir após fechamento normal; nenhum volume/dado foi descartado |

As referências aos guias saíram dos documentos operacionais. O SQL continua irmão de `dags/`; os mounts Docker e referências relativas PBIP permanecem válidos. A documentação técnica e o índice de evidências foram consolidados; textos completos anteriores são recuperáveis no commit-base e em Auxiliares. Não foi apagado um arquivo apenas para reduzir contagem.

**Fora do GitHub:** todo o conteúdo de Auxiliares, `.env`, dados baixados e logs de execução. O fechamento cria ZIP com teste de integridade e manifestos, além de um Git bundle com commits locais. Para transportar: copie o repositório ou use o bundle, copie Auxiliares/ZIP e guarde `.env` separadamente de forma privada. O bundle/ZIP não inclui `.env` nem volumes Docker. O banco pode ser reproduzido pela instalação inicial; os hashes do ZIP Microsoft e do `install.sql` usado estão no JSON. A URL `master/install.sql` é mutável: esses hashes registram precisamente o insumo desta sessão.

## C. Checklist do professor

Os **22 itens**, cada um com estado, evidência, decisão e ação manual, estão em `conformidade_academica.md`. Conexão/conn_id, metadatabase, extração do banco, scheduling e separação `stg`/`dw` foram comprovados no ambiente atual. DBeaver permanece pendente de demonstração. Captura da conexão na UI, exportação real dbdiagram e acabamento institucional continuam tarefas humanas; não foram substituídos por alegações de automação.

`@once`, FTP e frequência de dez minutos foram classificados como exemplos, sem adicionar DAG/serviço. A revisão de literatura existente foi avaliada e mantida em três parágrafos, pois não é proibida, o artigo continua com nove páginas e o escopo autorizado limita esta etapa a correções técnicas; pode ser integrada ao método no acabamento, sem reconstruir o artigo agora.

## D. Alterações de código e testes

| Arquivo/trecho | Objetivo e mudança | Validação observada |
|---|---|---|
| `dags/adventureworks_sales_dw.py`, decorator | Cron diário 06h, timezone explícito, `catchup=False`, runs/tasks = 1; protege staging compartilhada | Importação sem erro, seis tasks e run `scheduled` real em sucesso; não houve estresse concorrente |
| Mesmo arquivo, callbacks/funções | Duas `lambda` viraram `affected_rows`; removidos comentários/docstrings dispensáveis; seis etapas e SQL preservados | AST sem lambda/yield e duas execuções completas bem-sucedidas |
| `scripts/configure_airflow_connection.py` | Cadastro/atualização idempotente no metadatabase, credenciais via ambiente | Registro único, tipo/host/porta/banco corretos, senha criptografada; cadastro repetido sem duplicar |
| `docker-compose.yml` | Remove `AIRFLOW_CONN`, monta scripts, chama cadastro após migração; inicialização falha em erro e cria admin só se ausente | `config --quiet`, init, up, stop/retomada e uso real da conexão |
| `.env.example`, `.gitignore` | Placeholders de senha, ignorar variantes `.env` e travas | `.env` ignorado e ausente do histórico; nenhum valor secreto local nos rastreados |
| `.gitattributes`, `requirements.txt` | LF nos fontes e binários explícitos; provider fixado em 7.0.1 | Diff/check e versões reais da imagem: Airflow 3.3.1/provider 7.0.1 |
| `scripts/prepare_adventureworks.py` | Remove comentários e substitui instrução hardcoded por orientação segura de bootstrap do README | Download/preparação real: 69 CSVs, 15 ajustados, origem com 121.317 itens; AST válido |
| `sql/00` a `04` e `docker/postgres-init/01_create_databases.sql` | Remove comentários, conserva DDL/consultas/cálculos | SQL executado no PostgreSQL; comparação de tokens com commit-base sem mudança semântica |
| `powerbi/gerar_projeto_pbip.py` | Remove comentários e lambda de ordenação; lista DAX sem comentários | 94 saídas geradas somente em memória, correspondentes ao projeto; sem sobrescrever PBIP/PBIX |
| `powerbi/medidas_adventureworks.dax` | Regrava apenas lista de fórmulas sem comentários | Mesmas 16 expressões do TMDL/PBIX; resultados SQL/DAX iguais |
| README, documentação técnica, conformidade, indicadores e índice de evidências | Remove exigência de apresentação do Dashboard, explica variáveis/filtros/limites, reduz redundância e atualiza referências | Referências locais conferidas; 22 linhas da matriz; guias preservados em Auxiliares |
| DOCX | Dez parágrafos técnicos sobre fonte, conexão, schemas, chaves, cron, execuções, transações, limitações e referência Airflow | ZIP válido, três tabelas com conteúdo idêntico, três imagens idênticas e nove páginas inspecionadas |
| Prints/JSON/relatório | Evidências novas do Desktop, SQL, DAX, catálogo, runs/tasks e testes temporários | Dados efetivamente coletados; nenhum print DBeaver/Airflow UI/dbdiagram foi fabricado |

### Execuções reais do Airflow

| Run | Tipo | Início/fim em São Paulo, 21/11/2026 | Itens | Resultado |
|---|---|---|---:|---|
| `scheduled__2026-11-21T09:00:00+00:00` | scheduled | 22:58:28 → 22:59:26 | 121.317 | seis tasks em sucesso |
| `marco10_inicial_20261121` | manual | 23:02:12 → 23:02:29 | 0 | seis tasks em sucesso |

O primeiro run foi criado pelo scheduler na ativação, para o horário elegível mais recente; seu nome não é o horário em que começou a executar. Não foi uma espera até 06h da manhã. As 12 task instances estão em sucesso. Os horários brutos do JSON são UTC. Não foi declarada validação de operação por vários dias.

Após a execução manual: watermark `2025-09-11 11:15:07.497000`, `last_rows_processed=0`, fato 121.317 linhas; dimensões data/produto/cliente/território = 1.124/266/19.119/10; zero órfãos, duplicatas e cálculos incoerentes; intervalo 30/05/2022–29/06/2025. As cinco tabelas da estrela têm 34 colunas no DBML, compatíveis com nomes/tipos/nulabilidade do catálogo, e quatro FKs. `etl_control` é controle fora da estrela.

### Teste incremental sem mutar a origem real

As nove tabelas fonte foram copiadas para temporárias de sessão. Os SQLs reais da DAG e seus DDLs foram redirecionados apenas por identificadores para tabelas `pg_temp`; as alterações ocorreram nessas cópias. Não foi criada outra instalação PostgreSQL nem executado `DROP DATABASE` ou limpeza de volumes.

Resultados: carga temporária inicial 121.317; repetição sem mudanças 0; inserção + alteração de item + produto renomeado selecionaram 4 itens; fato temporária ficou com 121.318; repetir UPSERT manteve contagem, receita e chave do produto; nova extração 0 e watermark inalterado. Corrupção financeira temporária foi detectada em uma linha. O rollback/fechamento descartou as cópias. A base real continuou com 121.317 itens e os KPIs originais. Isso testa SQL e idempotência; não é uma injeção de falha de task no scheduler nem teste de concorrência.

### Dez KPIs e contexto de filtros

| Nº | Resultado real sem filtros |
|---|---|
| 01 | Receita líquida US$ 109.846.381,39 |
| 02 | 31.465 pedidos |
| 03 | 274.914 unidades |
| 04 | Ticket US$ 3.491,07 |
| 05 | Desconto US$ 527.507,93 |
| 06 | 19.119 clientes compradores |
| 07 | +38,18%, 2024 × 2023; demais anos sem comparação completa |
| 08 | Bikes 86,17%; Components 10,74%; Clothing 1,93%; Accessories 1,16% |
| 09 | Southwest 22,02% (maior), Germany 4,47% (menor) |
| 10 | Cinco maiores produtos: 17,28%, todos Mountain-200 |

Foram **51 comparações numéricas** entre SQL atual e o modelo PBIX, sem divergência na precisão de apresentação de duas casas. Incluem totais, anos, categorias, territórios, cinco produtos, contagem da fato e contextos Europe/Bikes. As 16 fórmulas também foram comparadas ao TMDL, sem divergência. Europe no KPI 07 = 172,10%; concentração dentro de Bikes = 20,05%. Não se compara uma participação filtrada a um total sem filtro. O cartão KPI 07 ignora ano intencionalmente; a tabela anual mantém o ano no contexto. Não houve mudança de definição nem dos dados comerciais.

## E. Artigo e PBIX

O artigo atualiza somente conteúdo técnico e afirmações inexatas: CSV é bootstrap; DAG extrai do banco; metadados ficam separados; conn_id existe no cadastro; cron/concorrência são explícitos; `date_key` é derivado; desconto tem arredondamento; watermark não garante captura de datas tardias; tasks têm transações separadas; oito runs são históricos e há dois novos. A referência Airflow foi fixada na versão 3.3.1. Não houve reconstrução estética nem alteração dos dados das três tabelas ou das três imagens.

O renderizador empacotado falhou por ausência de LibreOffice. O usuário autorizou usar `D:\Aplicativos\LibreOffice\program\soffice.exe`, com perfil temporário separado; as nove páginas finais foram renderizadas e inspecionadas. Essa autorização resolveu o limite da habilidade de documentos. A paginação foi verificada no LibreOffice, não novamente no Word; a conferência final no editor da entrega continua recomendada. Não foi afirmada validação contra um novo template/guia que não estivesse fornecido no checkout.

O PBIX não foi salvo/atualizado e conserva exatamente o SHA-256 `8c5485f8923b35c928254469830630dcddb9c2a34c8ace6c94696492aa1c29dc`. `DataModel` conserva `8853f3da2bd2064ab4e346899f5178f3757e2dd767d45ba683e55f08d0111eaa`. O Desktop abriu as quatro páginas; com os serviços parados, as consultas DAX continuaram retornando 121.317 itens e a receita original, e a página respondeu à mudança de seleção. Não foi repetido um arranque totalmente novo do Desktop com todos os serviços já parados; o teste offline foi feito no arquivo aberto e no motor em memória. O modelo Importação e os hashes comprovam que dados não foram substituídos por um arquivo vazio.

A última carga exibida no PBIX permanece histórica (26/10/2026); a carga local do Marco 10 é posterior. Atualizar/salvar não é necessário para os mesmos valores comerciais. Caso se queira atualizar essa data, faça cópia, refresh, validação e salvamento manual, sem sobrescrever o arquivo validado por um vazio. PBIP e PBIX foram comparados; nenhum gerador foi executado para regravar o relatório.

## F. Git e preservação dos commits

Branch mantida: `main`. Remoto: `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git`. O fetch autenticado/ls-remote confirmou `origin/main = 6c3681624df0db7bc7d678128a771e5322ff9ba1`. O acesso HTTP sem login retornou **404**, portanto o link ainda não está acessível publicamente nesta sessão. Não foi alterada visibilidade, identidade Git ou configuração de outro projeto.

Commit técnico: `bc24c9aa79cce4d4c3c00ec16117629a0b51234d`. O fechamento usa dois commits locais: o primeiro reúne código/configuração e documentação operacional; o segundo registra artigo, evidências, matriz e este relatório. O SHA do primeiro e o estado exato após o segundo constam de `Auxiliares/…/estado_git_final.json`, do relatório de entrega externo e da resposta final, evitando inserir no próprio conteúdo o hash do commit que o contém. A árvore final deve estar limpa, dois commits à frente de `origin/main`, sem untracked de entrega. `.env`, logs/dados/caches e prévias ignorados continuam locais. **Nenhum push, pull, rebase, reset destrutivo ou exclusão de volume foi executado.**

## G. Pendências e próximos passos

1. **DBeaver:** abrir `localhost:5433/Adventureworks` com `.env`, executar `04_validation.sql`/`03_kpis.sql` e capturar origem, staging (vazia é possível), estrela, contagens e indicadores. Seguir o procedimento de cinco minutos da documentação técnica.
2. **Airflow UI:** entrar como administrador de `.env`, abrir `Admin → Connections`, mostrar `adventureworks_db` sem revelar senha; capturar grafo, dois runs e logs atuais. Manter o computador/Docker ligados para conferir próximos disparos às 06h; não é necessário mudar o cron para dez minutos.
3. **dbdiagram.io:** abrir `docs/star_schema.dbml`, importar no editor e revisar cinco tabelas/quatro relações; exportar PNG pela própria plataforma e guardar evidência da exportação. Só então substituir `docs/prints/00_star_schema.png` e a Figura 1 do artigo, atualizando a atribuição. Nenhum desenho foi apresentado falsamente como exportado pelo site.
4. **Word/artigo:** conferir versão final no editor e no template/guia Salesiano, e-mail da nota e quebras de página. Redesenhar Quadro 1/Tabelas 1–2 apenas no acabamento final, mantendo conteúdo; decidir se os três parágrafos teóricos serão integrados ao método. Não há planilha pronta escondida no DOCX.
5. **Power BI:** conferir as demais hierarquias (produto/território), todos os botões laterais e combinações de filtros no Desktop. O teste temporal, Europe sincronizado e limpar segmentadores já foram feitos. Se salvar/atualizar, usar uma cópia e repetir a abertura offline antes de substituir a entrega.
6. **GitHub:** revisar os dois commits locais; publicar e ajustar visibilidade somente com autorização posterior. Conferir o link sem login antes de entregar o artigo; o 404 atual é pendência real. Nenhum push está incluído neste marco.
7. **Transporte/compreensão:** preservar Auxiliares/ZIP/bundle e `.env` privado. O aluno deve explicar grão, nove fontes, GREATEST, UPSERT, marca após validação, transações separadas, SCD tipo 1 e diferenças de filtros. Exclusões/datas tardias e observação por vários dias permanecem limitações declaradas, não funcionalidades implementadas.
