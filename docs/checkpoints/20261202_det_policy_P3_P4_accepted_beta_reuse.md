# DET/P3 e P4 aceitos; reutilização nos combinados β — 02/12/2026

O pesquisador forneceu os TGZ terminais dos jobs2309699 e2309700. Ambos
foram conferidos localmente sem alteração dos arquivos, solver ou ação NPAD.
Este checkpoint supera o estado anterior de quatro jobs em execução.

## Retornos científicos

Mesma fonte científica6426d1b7,baseline cronológico DETe3466e4c, população215,
K4,referência P0/K4 ledger9ceb2e40. Configuração do modelo, custos e perfil
automático do solver permanecem; variam somente as linhas de política α.

| Indicador | DET/P3 α=0,60 | DET/P4 α=0,50 |
|---|---:|---:|
| Job | 2309699 | 2309700 |
| Estado nativo | OPTIMAL sob tolerâncias | OPTIMAL sob tolerâncias |
| Gap percentual | 0,001654246% | 0,005819233% |
| Validação independente | accepted; zero falhas | accepted; zero falhas |
| Atendimento doméstico | 100% | 100% |
| Exportação de soja/oferta | 60% | 50% |
| Exportação de milho/oferta | 35,212346% | 35,444962% |
| Excesso estático agregado | 49.752.374,0542t-período | 773.267.878,1118t-período |
| Penalidade estática | R$2.238.856.832.438,92 | R$34.797.054.515.032,59 |
| Custo econômico sem penalidades | R$402.332.055.112,75 | R$423.354.975.875,96 |
| Variação do custo econômico ante P0 | +4,923529% | +10,406063% |
| Objetivo total penalizado | R$2.641.188.887.551,68 | R$35.220.409.490.908,59 |
| Tempo Slurm | 00:05:40 | 00:05:45 |
| MaxRSS step | 9,6873GiB | 8,3784GiB |

Custos e variações econômicas descrevem os vetores aceitos. Os gaps pertencem
ao objetivo total penalizado; não certificam isoladamente um ótimo econômico
ou um erro relativo da componente econômica. Não apresentar esses percentuais
como diferenças exatas entre ótimos econômicos independentes.

Falta doméstica e emergências de recepção/expedição são zero dentro da
tolerância nos dois casos. As linhas α são satisfeitas por produto, sem
omissão de vetores. O teto fica ativo na soja e folgado no milho. Todos os
registros Slurm root/batch/extern/step terminaram COMPLETED/0:0;192G,
32CPUs no root/64 no step, nós r1i3n4 e r1i3n7, respectivamente.

SHA-256 originais conferidos:

- P3: `05986e61c560ea5e840506f1b2150b88007994891fd1e31b0dadd0c3ab435026`
- P4: `30ba053b860034709f0ccd2569af9c43c98195bd0b929dae56a345f40c555378`

A revisão reutilizou os certificados independentes completos dos vetores
originais e conferiu identidades, baseline, configuração, cobertura, linhas
de política, recibos, custos e gap. Não repetiu a validação vetorial inteira,
qualificação pública ou otimização. Nenhum vetor foi modificado.

## Interpretação e continuidade

O retorno `four_penalties_zero=false` **não invalida estes testes de política**.
O critério de quatro componentes zero selecionou a referência P0; na etapa B
o objetivo é medir os efeitos de α/β em K fixo. DET e STO permanecem encerrados
em Kref4. Não executar K5/K6 nem redefinir Kref a partir de P3/P4.

Como a demanda já era integralmente atendida em P0, os tetos α não produziram
ganho de atendimento neste corte. Os balanços, a oferta obrigatoriamente
encaminhada e o estoque terminal livre permitem reter produção no horizonte;
a menor exportação de soja implica maior estoque final de soja por balanço,
mantidas oferta,demanda atendida e estoque inicial. Essa é a interpretação
do aumento do excesso estático, não uma medição de aumento da capacidade
estática instalada. Tonelada-período soma exposições ao longo dos60meses,
não toneladas distintas nem capacidade física instalada. Separar o custo
econômico da penalidade convencional de R$45.000/t-período: o salto do
objetivo penalizado não é somente aumento de custo econômico observado.
Não calibrar penalidades, mudar política terminal ou ampliar K para eliminar
esse resultado; seriam experimentos científicos diferentes.

**Nenhum novo solve DET é necessário para P5–P8 nesta janela.** A validação
completa atesta não negatividade e soma de falta doméstica exatamente zero.
Logo a falta de cada produto é zero e atende β90/95, além das linhas α já
validadas. Reutilizar:

- P3/2309699 → P5(β0,90;α0,60) e P7(β0,95;α0,60).
- P4/2309700 → P6(β0,90;α0,50) e P8(β0,95;α0,50).

Registrar como vetor original reutilizado, sem novo status nativo ou tempo
inventado. Com função objetivo inalterada e inclusão de conjunto factível,
o limite inferior P3/P4 continua válido; o vetor satisfaz as novas linhas,
preservando o certificado de gap respectivo. Não alegar ótimo exato ou efeito
de β exatamente nulo em todos os possíveis ótimos. O relatório de cada
retorno contém as contas e o certificado de reutilização.

STO/P3=2309701 e STO/P4=2309702 seguem RUNNING no último squeue humano,
em00:06:35 e00:06:32. Ainda sem retorno científico desses casos; não inferir
que permanecem em execução no momento de leitura. O snapshot tem seis jobs:
dois Agro e quatro CFL. Nenhuma mudança em CFL ou reserva de capacidade.
Não repetir submits/coletas já consumidos. Aguardar/coletar STO por comando
humano e aplicar a mesma análise proporcional, sem monitoramento automático.

Evidências:

- `docs/evidence/mvp3_det_P3_K4_2309699_review_20261202.json`
- `docs/evidence/mvp3_det_P4_K4_2309700_review_20261202.json`
- `docs/evidence/mvp3_reference_status_20261201.json`

Originais,ledgers P0,tentativas anteriores e PR167 preservados. Sem nova
execução CLI científica, solver, HPC, código científico, commit/push,CI ou merge.
