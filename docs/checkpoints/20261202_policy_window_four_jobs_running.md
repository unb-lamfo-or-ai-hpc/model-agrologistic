# Checkpoint — quatro casos α submetidos e em execução — 02/12/2026

O pesquisador solicitou salvar este checkpoint após fornecer os recibos de
submissão e consultas do NPAD. Registro documental apenas; nenhum comando
foi executado pelo agente no NPAD. Os estados abaixo são os últimos informes
humanos, não uma consulta ao vivo ou confirmação de término.

## Janela científica atual

Todos os casos usam K=4, população215 e o pacote
`mvp3-policy-entry-20261202-v1.zip`, cujo SHA o pesquisador verificou com
sucesso. O manifesto foi conferido no NPAD: `POLICY_ENTRY_FILES_VERIFIED`.
Os quatro checks sem solver retornaram fonte científica
`6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b`,
β=null e os valores α corretos.

| Caso | α | Job real | Último sacct | Nó | ReqMem |
|---|---:|---:|---|---|---|
| DET/P3/K4 | 0,60 | 2309699 | RUNNING 00:02:28 | r1i3n4 | 192G |
| DET/P4/K4 | 0,50 | 2309700 | RUNNING 00:00:41 | r1i3n7 | 192G |
| STO/P3/K4 | 0,60 | 2309701 | RUNNING 00:00:41 | r1i3n14 | 384G |
| STO/P4/K4 | 0,50 | 2309702 | RUNNING 00:00:40 | r1i3n16 | 384G |

Root/batch/extern/step estão RUNNING nas consultas fornecidas,32CPUs no root
e64 no step; ExitCode0:0 é provisório, MaxRSS ainda não informado. Não há
objetivo,gap,vetor validado ou resultado terminal destes quatro casos.
Os limites preparados permanecem8h nativas/12h Slurm,1nó/1tarefa,
configuração automática científica original e licença selecionada no filho.

Recibos em `/home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-results-20261202-v1/`:

- `job-P3-det-K4.txt`:2309699, informado na mensagem anterior do pesquisador.
- `job-P4-det-K4.txt`:2309700, SUBMITTED_ONCE no anexo atual.
- `job-P3-sto-K4.txt`:2309701, SUBMITTED_ONCE no anexo atual.
- `job-P4-sto-K4.txt`:2309702, SUBMITTED_ONCE no anexo atual.

As quatro submissões manuais foram consumidas. **Não repetir submit para
nenhum desses casos, nem reutilizar saída/recibo.** Não alterar recursos,
cancelar,liberar ou ressubmeter jobs a partir deste checkpoint. Uma eventual
falha real será classificada pelo retorno, preservando sua tentativa.

Referências imutáveis verificadas nos checks: ledger DET9ceb2e40 e STO7149d237,
ambos P0/K4 satisfatórios. Esses ledgers continuam intactos e não são usados
para nova busca K. DET/STO encerrados em Kref4; não executar K5/K6.
PR167 já integrada em develop; nenhum novo merge foi realizado.

## Fila compartilhada informada

O último squeue fornecido contém oito jobs não terminais: quatro Agro acima
e quatro CFL —2307871 RUNNING e2307872/2307873/2307874 PENDING por Dependency.
Isso está dentro do planejamento cinco Agro/dez totais. É um snapshot histórico;
não reserva slots, não confirma sessões de licença e não modifica o controlador
CFL. A regra antiga de bloqueio por duas sessões não foi reintroduzida.

## Continuidade após os retornos

Usar `status` e depois `collect` do manual existente somente por comando
humano. Coletar cada caso após estado terminal, preservar TGZ e SHA, baixar
por MobaXterm e analisar resultado e validação; sacct COMPLETED/0:0 sozinho
não certifica qualidade científica. Não há monitoramento automático.

Não lançar P5–P8 antecipadamente. Após os vetores α aceitos, conferir os pisos
β90/95 por produto/cenário e reutilizar os vetores quando satisfaçam as novas
linhas, com a origem e os limites documentados. P1/P2 já possuem testemunhos
P0 factíveis; nenhum solve adicional desses perfis foi informado.

Fonte do registro atual: anexo `43de130d-f98d-4c66-9919-da1f153747fd/Texto colado.txt`;
o mapeamento DET/P3 original também consta na mensagem anterior deste chat.
Referências: `docs/mvp3_policy_manual_20261202.md`,
`docs/mvp3_stageB_policy_continuation_20261202.md` e
`docs/checkpoints/20261202_sto_reference_K4_satisfied_stageA_closed.md`.

Trabalho desta entrega limitado ao checkpoint e atualização dos índices de
estado. Sem solver,testes,novos jobs,commit,push,CI ou merge.
