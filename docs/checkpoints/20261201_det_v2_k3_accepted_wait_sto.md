# DET v2/K3 analisado; K4 preparado para após STO — 01/12/2026

Atualização posterior: o pesquisador revogou a espera por STO/sessão presumida,
autorizou até cinco jobs Agro paralelos e novas tentativas por erro Gurobi.
O resultado científico K3 abaixo permanece intacto; a condição de espera na
continuidade é histórica e está substituída pelo
[mandato vigente](20261201_parallel_five_and_gurobi_retry.md) e seção 8 da receita.

Os recibos nomeados do pesquisador confirmam DET/K1=2305143, DET/K2=2305301,
DET/K3=2305326 e STO/K1=2305292, todos v2. O último sacct de STO/K1 é
RUNNING em 00:35:12; não se infere sua conclusão ou resultado. A incerteza
anterior sobre identidade desses jobs foi resolvida.

Arquivo original `mvp3-P0-det-K3-results-v2-terminal.tgz`, 5.606.220 bytes,
recebido na pasta OneDrive habitual, preservado. SHA-256 local conferido:
`ebf6e9ad4c4f6e952ed0024a1230ea56c4a3f492b9c1f38551f0c5a6a034858d`.
Request confirma DET/P0/K3, população 215, fonte v2 6426d1b7 e ledger
anterior de DET v2/K2. Quatro registros Slurm COMPLETED/0:0 em 306 s.

## Consistência e validação

Baseline cronológica, relatório de meses, disponibilidade cumulativa,
capacidades de referência, ModelConfig e perfil de solver coincidem com K2.
Recibos K1/K2 preservados exatamente. Conferidos hashes do ledger/extensão
de caso e digest da validação; summary/terminal/continuação consistentes.
Caso K3: `b0a5e23b21c7112f25d99732fcf731c676ea266a3c09199e7ec6cce4746481ca`.
Input efetivo: `f00f1281201d7f2a9db03affb63fc97f7f4208361302f3cc78bccb6b57b4660f`.
Baseline corrigida e3466e4c, cronologia a4b5cb92, iguais aos níveis anteriores.

Gurobi 14.0.0 reporta OPTIMAL sob MIPGap nativo 0,0001. Objetivo
R$ 588.868.250.277,4949; limite R$ 588.809.894.657,1068; gap relativo
0,00009909792277060677, ou 0,00990979%. Não é ótimo exato nem censura por tempo.
Validação independente existente accepted, zero verificações falhas,
tolerâncias absoluta 1e-5 e relativa 1e-8; cobertura densa accepted, sem
omissões/extras/duplicados, segundo o relatório original. Residual máximo
de estoque 2,3283e-10 t; diferença na reconstrução do objetivo R$ 0,002197265625,
dentro das tolerâncias. Reutilizada essa validação, sem replay ou novo solver.

## Resultado e decisão

| Indicador | K1 v2 | K2 v2 | K3 v2 |
| --- | ---: | ---: | ---: |
| Atendimento doméstico | 90,787724% | 95,685817% | 100% |
| Demanda não atendida declarada (t) | 62.432.738,8730 | 29.237.756,0679 | 0 |
| Estática emergencial (t-período) | 27.184.975,9402 | 14.227.846,3252 | 4.239.442,5743 |
| Recepção emergencial declarada (t) | 57.340.372,3621 | 0 | 0 |
| Expedição emergencial declarada (t) | 25.509.259,7833 | 0 | 0 |

K3 zera demanda não atendida/recepção/expedição na tolerância: resíduos
físicos acumulados 2,58e-9 t, 5,75e-10 t e 6,51e-10 t, respectivamente,
inferiores ao limiar 1,00000001e-5. A estática continua materialmente positiva.
As 4.239.442,5743 t-período são exposição acumulada de excesso de estoque,
não capacidade adicional única em toneladas. Não somar essas unidades a fluxos.

Atendimento completo não basta para o critério de quatro penalidades zeradas:
DET permanece active/next_K=4/K_ref=null. Da solução K2 para K3, estática cai
70,2032%, atendimento cresce 4,3142 pontos percentuais e objetivo penalizado
cai 83,8718%. Não interpretar toda queda do objetivo como redução de custo
operacional sem penalidades nem provar inviabilidade de uma formulação distinta
que proíba folgas.

## Continuidade sob a licença compartilhada

Mesmo pacote v2, sem reconstrução ou nova coorte. K4 manual preparado na
seção 8 da [receita](../mvp3_single_case_v2_manual_20261201.md), com ledger
de DET v2/K3. Coleta K4 específica na seção 4.3.

**Não iniciar K4 enquanto STO/K1 2305292 permanecer ativo**, sob a divisão
de uma sessão Gurobi Agrologistic e uma CFL. A receita K4 consulta o estado
STO e recusa submissão antes de terminal; também confere teto global de jobs.
Não faz retry, espera automática ou probe de licença. Não mede/reserva sessões:
o acordo de uma sessão CFL ainda precisa ser respeitado no outro projeto.
Nenhuma coordenação automática foi implementada no pacote científico.

Analisar/coletar STO sem solver; após liberação da sessão Agro e respeito
ao orçamento comum, K4 é o próximo nível DET. K5 aguarda K4; parar cada modo
no primeiro satisfatório validado, mantendo K=1..6 sem saltos.

Tempos K3: construção 26,157 s; otimização medida 239,506 s; runtime nativo
238,845 s; extração 6,782 s; wall 300,294 s; Slurm 306 s. Root 32 CPUs,
step 64 no accounting; log informa 32 threads. MaxRSS step 22.396.740 K;
pico solver 32,704 GB decimais, medidas de escopos diferentes. Aviso de
bounds grandes preservado, sem status NUMERIC ou falha primal reportada.

Leitura de recibos pequenos/metadados por janela limitada; vetores de
312.560.990 bytes preservados no original. Evidência:
[recibo K3](../evidence/mvp3_det_k3_v2_2305326_review_20261201.json).
Pacote, originais, v1 e PR167 integrada intactos. Nenhum K4/solver/NPAD,
alteração de código/pacote, commit/push/CI ou merge pelo agente.
