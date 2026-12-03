# DET/K1 coletado; STO/K1 em execução; correção temporal necessária — 01/12/2026

## Resultado original recebido

O arquivo privado `mvp3-P0-det-K1-results.tgz`, recebido na pasta de transferência
do pesquisador, tem SHA-256 local conferido igual ao informado:
`2ba827bc9db63850bbf6657621c436892bd252c21e8cbeb099e8fceaa1e7b411`.
O original permanece intacto. A análise leu diretamente os membros do arquivo,
incluindo os vetores, sem solver ou nova validação integral equivalente.
Evidência resumida: [recibo de análise](../evidence/mvp3_det_k1_2304980_review_20261201.json).

O request confirma P0/DET/K1, população 215, job 2304980, fonte
`74d54774a779ce2e4bdfd84f239b51d5640b0b68f300ca604d606ab72d7f5a8b`.
Todos os registros Slurm retornaram COMPLETED/0:0 em 223 s. O processo reporta
217,610 s; otimização medida pelo lançador: 157,179 s; runtime nativo: 156,503 s.
Não confundir esses escopos. Root: 32 CPUs; step: 64 CPUs no accounting;
afinidade do processo: 32 CPUs; log Gurobi informa uso de 32 threads.
MaxRSS do step: 5.703.000 K, medida amostrada, não garantia de pico exato.
Não há necessidade de requalificar recursos para analisar o resultado.

Status nativo OPTIMAL sob tolerância MIPGap 0,0001, com incumbente:
objetivo R$ 11.112.846.511.334,77; limite R$ 11.112.717.121.314,822;
gap relativo 0,000011643283277177606, ou aproximadamente 0,00116433%.
Não é prova de ótimo exato. O validador independente existente reportou accepted,
zero verificações falhas, tolerâncias absoluta 1e-5 e relativa 1e-8.
Esse aceite é relativo às equações e à ordem de períodos declaradas no bundle.

O caso não satisfaz o critério de penalidades zeradas:

| Componente | Quantidade física acumulada | Unidade |
| --- | ---: | --- |
| Demanda doméstica não atendida | 65.821.441,7773 | t |
| Capacidade estática emergencial | 23.940.774,1527 | t-período |
| Recepção emergencial | 57.340.372,3621 | t |
| Expedição emergencial | 25.509.259,7833 | t |

Atendimento doméstico reportado: 90,2877%. Esses números descrevem a instância
v1 executada; a ressalva temporal abaixo impede utilizá-los como conclusão
final sobre a rede no calendário 2021–2025. O ledger original registra active,
next_K=2 e K_ref=null. Ele não foi alterado; sua indicação automática não resolve
o problema científico encontrado nesta análise.

## Problema científico concreto: ordem temporal

A leitura de `sets.csv` do pacote efetivamente entregue confirma 60 períodos
em DET e STO, com a mesma sequência não cronológica. Existem quatro ligações
de retorno no calendário: junho/2022 → julho/2021; junho/2023 → julho/2022;
junho/2024 → julho/2023; junho/2025 → julho/2024.

O loader preserva as posições originais. O builder comum DET/STO usa o elemento
anterior dessa lista no balanço de estoque
(`src/logic/optimization_gurobipy_stochastic.py`, função de balanços, linhas 759–778).
O validador também percorre a mesma lista (`src/logic/solution_validation.py`,
linhas 331–341); portanto seu aceite não testa cronologia civil. Os limites
cumulativos da S1-I também seguem essa ordem. Não se trata apenas da ordem de
apresentação de um JSON.

Os vetores DET confirmam estoque positivo transportado nessas quatro ligações:
4.547.583,2113 t; 4.930.921,1354 t; 3.975.958,4042 t; 4.734.779,3780 t,
respectivamente. Isso demonstra que a inconsistência atinge efetivamente a
solução obtida; não quantifica o efeito que uma correção terá no objetivo.
Não atribuir todas as faltas de atendimento à cronologia sem resolver o caso
corrigido. A origem da sequência anterior à exportação não foi investigada
nesta coleta. Não extrapolar automaticamente o achado a outras campanhas.

Próximo incremento necessário: derivar uma entrada com cronologia mensal
2021-01 a 2025-12, preservando os arquivos originais, chaves e valores;
recalcular explicitamente as identidades afetadas e os limites cumulativos;
incluir controle sem solver para cronologia e predecessor no balanço. A fonte
original não deve ser sobrescrita nem corrigida silenciosamente na leitura.
Uma nova execução manual K1 será de uma instância corrigida e identificada,
com saídas próprias; nunca repetir o start ou reaproveitar o ledger v1 como se
os dados permanecessem iguais. Não é necessária nova coorte pública S1-Q.
Não recomendar DET/K2 nem selecionar K_ref com a sequência v1.

## STO informado e continuidade

O pesquisador informou o job real 2304983 RUNNING, 11 s, em r1i3n3,
root 32 CPUs/step 64 CPUs. O número 2304982 aparece na saída test-only como
previsão; não é evidência de um segundo job submetido. Não há retorno numérico
STO recebido. Preservar a execução e coletar seus arquivos; não cancelar,
alterar, ressubmeter ou lançar outro caso por iniciativa do agente.
Como usa o mesmo bundle, qualquer retorno STO v1 terá a mesma ressalva temporal.

PR167 permanece integrada em develop no commit d0692bbc. O incremento de caso
único permanece na branch codex/mvp3-single-case-20261201, commit 775fa96,
sem outro merge. Originais, S1-Q aceita e tentativas v1–v4 estão preservados.
Nesta análise houve somente leitura local e registro documental: nenhuma
otimização, chamada ao NPAD, alteração de modelo/dados, commit/push, CI ou merge.
