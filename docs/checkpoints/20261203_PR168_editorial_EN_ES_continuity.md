# Retomada, PR168 e revisão editorial EN/ES — 03/12/2026

Atualização posterior: ler `20261203_PR168_green_PR169_editorial_Draft.md`.
PR168 agora head e7902bd com CI aplicável aprovada;PR169 criada em Draft.
O head36d2567 e a CI pendente descritos abaixo são o registro inicial.

O pesquisador pediu continuidade autônoma, plano de Sprints/PRs e preparação
da integração em develop, mantendo aberta a revisão editorial EN com a
apresentação ES e os resultados mais recentes. A pausa anterior foi encerrada.

## Ciência

Os quatro β/K1 estão aceitos e encerrados; mínimo inteiro K1 para β90/95 nos
dois modos, com emergências permitidas e α ausente. Sem β/K2–K3 para essa
busca. P0 DET/STO permanece encerrado em Kref4; sem K5/K6. DET/P3/P4 e
STO/P3 aceitos; STO/P4/2309702 ainda tem apenas a cópia local truncada de
43.778.048 bytes. Recuperar o mesmo arquivo remoto, sem repetir coleta/job.

## Integração concreta

A consulta direta ao GitHub encontrou zero PRs abertas. PR167 já está merged
em develop/d0692bbc; PR166 do plano EN Rev4 também já estava merged.
Foi criada a PR168 para develop:
https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/168

Head funcional: `36d2567cb3c105eab9ad3e63ac979c837a7c7508`.
Reúne a entrada P0 já versionada e 105 arquivos explicitamente selecionados
do trabalho posterior: calendário v2, entradas α/β, testes, manuais, histórico
e pequenas evidências. Diff da PR:113arquivos,2commits. Não foram incluídos
pacotes privados, vetores completos, licenças, tmp/output ou normalização
incidental LF/CRLF. O SHA científico do working tree e do índice é o mesmo
`6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b`.

58 testes locais sem solver passaram em65,54s; Ruff e diff --check passaram.
Os checks normais do repositório iniciaram na PR168; seu estado final deve
ser consultado no head exato antes de propor o merge. A autorização antiga
de merge da PR167 não autoriza automaticamente o novo merge da PR168.

## Revisão editorial separada

Branch `codex/mvp3-editorial-en-es-20261203`, dependente do head funcional.
Manter a PR editorial em Draft aberta. Retarget para develop após o merge
funcional, sem apagar o branch-base enquanto a dependência estiver aberta.
Texto EN: `docs/mvp3_editorial_results_EN_20261203.md`.

A apresentação ES existente foi atualizada na mesma página Spaces:
`page_6a6df9b6907481919b829b03d54a576b`, artifact
`artifact_external_5918a635-a31d-44ac-ad51-c4ee35aafc57`, versão17.
43slides,13tabelas nativas,1gráfico nativo; snapshot atualizado salvo em
`docs/presentations/20261203_results_ES_20261214/` e edição original preservada.
Foram renderizados os43slides, revisados os painéis modificados e o conjunto;
calendário e redação reparados foram renderizados de novo. Nenhum PPTX foi
exportado apenas para validar Spaces. Discussão não inventa STO/α50 nem
trata reutilização como novo solve. Síntese A1–A5 e revisão dos coautores
continuam abertas; esta atualização não encerra a revisão editorial.

## Próximas Sprints

- S2-C,03–04/12: consolidar e integrar a PR funcional.
- S2-D,04–07/12: retransmitir STO/α50 e sintetizar os vetores existentes.
- S3-E,05–10/12: interpretação EN e apresentação ES, mantendo Draft aberta.
- S3-R,11–13/12: revisão cruzada e corte do material.
- 14/12: reunião e decisão científica sobre novos contrastes/escala.

Plano: `docs/mvp3_continuity_sprints_prs_20261203.md`. Sem nova otimização,
ação NPAD, alteração CFL, repetição de coorte ou merge nesta preparação.
Preservar todas as tentativas, originais, recibos consumidos e PR167.
