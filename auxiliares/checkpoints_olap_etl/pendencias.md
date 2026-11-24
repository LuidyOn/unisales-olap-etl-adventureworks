# Pendências do Marco 18

Lista única e atual. O desenvolvimento está encerrado no [checkpoint 05](checkpoint_05_homologacao.md); o que segue depende do aluno. Entrega do trabalho de OLAP e ETL: 01/12/2026, 18h (São Paulo).

## Antes da entrega

| Ordem | Pendência | Por quê | Como resolver |
|---|---|---|---|
| 1 | Ler o artigo e conferir a nota de rodapé | O texto foi reescrito em vários trechos; nome, e-mail e instituição da nota vieram de versões anteriores. O guia institucional cita aluno e orientador no artigo de conclusão de curso; aqui só o aluno aparece. | Ler `docs/artigo_olap_etl_adventureworks.docx` inteiro e decidir se o professor deve constar junto ao nome. O que mudou e o que saiu está no [checkpoint 04](checkpoint_04_artigo.md). |
| 2 | Exportar a figura do dbdiagram.io e trocar a Figura 1 | O site desenha o modelo sem login, mas só exporta com login. Não foi feita autenticação em nome do aluno. | Abrir `https://dbdiagram.io`, entrar com a própria conta, colar `auxiliares/fontes_de_edicao/star_schema.dbml` e usar **Export → PNG**. No Word, botão direito na Figura 1 → **Alterar imagem**; manter largura de até 16 cm e altura de até 9,2 cm. Legenda e fonte não mudam. Conferir se o artigo continua com no máximo dez páginas. |
| 3 | Atualizar o ambiente real e rodar a DAG nova | O ambiente real ainda executa a DAG anterior; as evidências novas são de pilha de teste. | Atualizar o checkout usado pelo Docker para esta branch, `docker compose up -d` e disparar a DAG. Com o DW íntegro, o log deve mostrar zero itens extraídos. Se possível, deixar ligado para ver a execução das 06h. |
| 4 | Abrir o DBeaver no próprio computador | A demonstração ao professor é no ambiente do aluno. | Instalar o DBeaver Community, conectar em `localhost:5433`, banco `Adventureworks`, usuário e senha do `.env`, e executar `sql/03_kpis.sql`. |
| 5 | Estudar e ensaiar a defesa de cerca de cinco minutos | Compreensão e ensaio não são verificáveis por teste. | [guia_estudo_defesa.md](../guia_estudo_defesa.md). |
| 6 | Publicar a `main` | A `origin/main` está em `ec5c475`; a `main` local contém o Marco 17 (`7f73d11`). O envio da `main` não foi autorizado nesta etapa. | Revisar a branch `feat/marco18-finalizacao-olap-etl`; integrá-la à `main` quando aprovar; `git push origin main`. |
| 7 | Dar acesso ao professor | O repositório é privado. | Convidar o professor como colaborador ou decidir a visibilidade, depois de revisar o histórico. |
| 8 | Enviar ao AVA | Decisão e ação do aluno. | Depois dos itens anteriores. |

## Sem urgência

| Pendência | Como resolver |
|---|---|
| Apagar a branch remota `feat/marco17-redesign-dashboard` | Só depois que a `origin/main` contiver `7f73d11`: `git push origin --delete feat/marco17-redesign-dashboard`. |
| Confirmar o enunciado formal | O texto original não está neste computador. Conferir no AVA se há exigência além das registradas no checkpoint 01 e na [matriz](../matriz_22_pontos.md). |
| Apagar o bundle de segurança | `%LOCALAPPDATA%\Temp\aw_m18\salvaguarda`, depois que a `main` estiver publicada. |

## Bloqueios técnicos

Nenhum.
