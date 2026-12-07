# Pausa longa — registro de02/12/2026

O pesquisador pediu pausa longa após fornecer a fila dos dois projetos.
Esta é a data do registro no chat, não uma nova consulta ao NPAD.

## Último snapshot humano

| Projeto | Job | Estado informado | Detalhe |
| --- | ---: | --- | --- |
| Agrologistic | 2306597 | PENDING | Resources,intel-512,mvp3-P0,1nó |
| CFL | 2305975 | RUNNING | s2-M1-incumbent,intel-256,r1i3n4,02:34:22 no sacct |
| CFL | 2305976 | PENDING | s2-M2-in,Dependency |
| CFL | 2305977 | PENDING | s2-M3-in,Dependency |
| CFL | 2305978 | PENDING | s2-M4-in,Dependency |

O squeue antecedente mostrava02:34:01 para2305975. Não é duração final.
Os0:0 são provisórios; nenhum novo resultado numérico foi fornecido.
São cinco jobs não terminais no snapshot: um Agro e quatro CFL, um executando
e quatro pendentes. Isso não reserva capacidade futura ou sessões Gurobi.
Nenhum controlador CFL foi alterado ou consultado pelo agente.

Agro2306597 existe na fila. Pelo contexto da receita autorizada é esperado
STO/P0/K3,384GiB,32CPUs,limites8h nativas/12h Slurm. A fila não comprova K,
request,recibo ou memória; confirmar a identidade completa no retorno.
Não repetir a submissão nem inferir início a partir de PENDING(Resources).

## Estado científico preservado

DET/P0 v2 satisfied/Kref=4/next_K=null: não executar K5/K6.
STO/K2 original2305552 permanece OOM sem vetor validado, preservado.
STO/K2 tentativa384GiB2306130 tem arquivo SHAe1558afb conferido, OPTIMAL sob
tolerâncias,gap0,00920517%,validação accepted/zero falhas,serviço95,651109%.
Ainda há faltas e excessos; ledger active/next_K=3/Kref=null.
PR167 permanece integrada em develop emd0692bbc; nenhum novo merge.

Na retomada, ler
`docs/checkpoints/20261201_sto_K2_2306130_accepted_next_K3.md` e
`docs/evidence/mvp3_sto_k2_mem384_2306130_review_20261201.json`.
Receita manual existente: `docs/mvp3_sto_K3_mem384_manual_20261201.md`.
Confirmar o vínculo2306597 com K3, ler o novo retorno e validar/classificar.
Se satisfatório, encerrar STO. Caso contrário, preparar somente o próximo K
permitido, com autorização própria. Não há K4 automático. O snapshot antigo
DET no ledger STO não reabre o modo já encerrado.

## Pausa efetiva

Após registrar este checkpoint, parar até retomada explícita. Sem código,
testes,análises adicionais,apresentação,PRs,commit/push,CI,CLI,HPC ou merge.
Sem monitoramento,automação,coleta,submissão,liberação,alteração ou cancelamento
de jobs. Os jobs já submetidos e suas dependências podem continuar no Slurm;
a pausa do chat não os cancela. Não interferir em nenhum dos projetos.
Reavaliar o calendário de14/12 na retomada, conforme a duração real da pausa.

As instruções AGENTS recebidas em seguida não constituem retomada. Seus
trechos antigos que ainda descrevem STO/K1/K2 como RUNNING são históricos,
substituídos pelo retorno K2 aceito e por esta pausa. Originais preservados.
