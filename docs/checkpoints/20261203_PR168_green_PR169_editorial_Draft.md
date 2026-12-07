# PR168 pronta; PR169 editorial em Draft — 03/12/2026

## Resultado e integração

Quatro β/K1 aceitos: mínimo K1 para β90/95 em DET/STO,α ausente,com
emergências permitidas. Encerrar essas buscas; sem β/K2–K3. P0 mantém
Kref4 nos dois modos pelo critério de quatro componentes nulos; sem K5/K6.
STO95/2309974 retransmitido e aceito. Antigo STO/α50/2309702 continua
com arquivo local truncado:43.778.048bytes,SHA c89601e0...,esperado
e09d925f.... Recuperar o mesmo TGZ remoto; nunca repetir job/coleta.

Não havia PRs abertas no inventário inicial. PR167 e PR166 já estavam
merged. Foram abertas duas unidades de revisão:

- PR168 funcional para develop:
  https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/168
  head `e7902bd286e40c9cf5d98cd2fccecc39ceed4bd4`,3commits,115arquivos.
  Calendário v2,entradas P0/α/β,manuais,evidências pequenas e testes.
- PR169 editorial EN/ES:
  https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/169
  **Manter Draft aberta**,base no branch da PR168. Após o merge funcional,
  retarget para develop antes de apagar o branch-base. Nenhum merge feito.

## Verificações proporcionais

60 testes locais sem solver,Ruff e diff --check passaram. A primeira CI
detectou13asserts dependentes da ordem global de importação; correção
limitada a testes,com duas regressões que simulam módulo nativo já carregado.
Código científico e resultados não mudaram; SHA6426d1b7 preservado.

No head final da PR168,os cinco jobs ativos passaram: Quality/test,
Scalar R1/scalar-native,Pyomo/multisolver,SCIP e analytical. Seis jobs de
roteamento de escopo passaram;data-contract foi skipped conforme o escopo.
Não confundir esse skip previsto com falha ou com o gate nativo zero-skip.
Evidência: `docs/evidence/mvp3_PR168_exact_head_green_20261203.json`.
As falhas iniciais permanecem registradas,sem apagá-las ou ignorá-las.

Não há pacote privado,vetores completos,licenças,tmp/output ou normalização
incidental LF/CRLF publicados. As alterações preexistentes do checkout foram
preservadas. S1-Q aceita foi reutilizada; nenhuma nova campanha NPAD ou
otimização científica foi executada pelo agente. CI normal não substitui nem
repete os resultados científicos do pesquisador.

## Editorial e apresentação

Texto EN: `docs/mvp3_editorial_results_EN_20261203.md`.
Apresentação ES na página existente
`page_6a6df9b6907481919b829b03d54a576b`,artifact
`artifact_external_5918a635-a31d-44ac-ad51-c4ee35aafc57`,estado17.
43slides,13tabelas e1gráfico nativos. Todos renderizados;painéis modificados
e composição geral revisados. Calendário e redação reparados renderizados
de novo. Snapshot canônico atualizado com notas e fontes salvo,edição anterior
e PDF original preservados. Sem valores inventados para STO/α50 e sem
atribuir novo solve a vetores reutilizados. A1–A5 e revisão de coautores
permanecem trabalho editorial aberto.

## Próximas Sprints e decisão de merge

Plano salvo: `docs/mvp3_continuity_sprints_prs_20261203.md`.

| Sprint | Janela | Saída |
|---|---|---|
| S2-C |03–04/12| Integrar PR168 após autorização própria de merge |
| S2-D |04–07/12| Recuperar STO/α50;sintetizar A1–A5 dos vetores existentes |
| S3-E |05–10/12| Discussão EN e apresentação ES;PR169 continua Draft |
| S3-R |11–13/12| Revisão cruzada e corte do material |
| Reunião |14/12| Apresentação e decisões dos coautores |

A aprovação anterior da PR167 não é reutilizada. Solicitar a autorização
própria do merge da PR168 no head final acima,conforme AGENTS.md. Não fazer
merge da PR169. Não lançar novos modelos,intervir em jobs ou alterar CFL.
Não presumir autorização para ampliar escala ou remover emergências.
