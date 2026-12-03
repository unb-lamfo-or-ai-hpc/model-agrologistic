# STO/K2 OOM confirmado e tentativa384GiB preparada — 01/12/2026

Job2305552 terminal: root/batch FAILED1:0, step OUT_OF_MEMORY0:125,
5.484s, MaxRSS step189.467.808KiB ≈180,69GiB. Original SHA
6bd3e23f0aeea7d5cb28b6adecd8068fda1bc04a93f0569bab607419d03eceae
conferido,12.377bytes, preservado. Request e cronologia confirmam STO/P0/K2
da mesma fonte v2 e baseline corrigida. OOM ocorreu na busca MIP, após a raiz,
sem result/summary/ledger/terminal exportados. Incumbentes de log não são plano
validado. Nenhuma infeasibilidade ou referência STO foi demonstrada.

Este checkpoint substitui o estado RUNNING55:03 do checkpoint da apresentação.
DET/Kref4 continua encerrado. STO não avança K3: retomar o mesmo K2 a partir
do último ledger aceito K1, sem fabricar ledger da falha.

Preparado arquivo de submissão humana em
`output/npad-mvp3-sto-k2-m384-r1-20261201.sh`, com submit/status/collect,
uma tentativa nova, sem loop ou requeue. Usa o worker/dados v2 já instalados,
384GiB em intel-512, um nó/uma tarefa/32CPUs, mesmos limites8h/12h,
Method=-1/Threads=0 e licença apenas no filho. Saída e recibo separados em
`model-agrologistic-mvp30/mvp3-sto-K2-m384-r1-20261201`.
Não houve submissão ou solve pelo agente. A admissão atual é verificada por
test-only humano;384GiB é uma proposta, não garantia de memória suficiente.

Leia [diagnóstico, comandos e planejamento](../mvp3_sto_k2_oom_replan_20261201.md).
Se houver nova falha, tratar o mecanismo observado com um tratamento identificado;
não relaxar tolerâncias nem disparar tuning/requalificação de rotina.

Prioridades: fechar STO; preparar contrastes alpha/beta e análise DET sem solver;
ensaios de política condicionados à referência; corte editorial12–13/12 para
reunião14/12. Teto atualizado26casos distintos+1início OOM,27tentativas/216h
nativas no envelope8h. Censura/falhas continuam no inventário.

Originais, resultados v1/v2, tentativas v1–v4 e PR167 preservados. Sem alterações
do modelo, source científica, pacote v2, licença, jobs anteriores, controlador
CFL ou merge. Bash-n local passou; a inicialização do Git Bash precisou da
permissão fora do sandbox, sem execução do script/solver.

Apresentação ES atualizada nos slides25/37: OOM sem vetor e orçamento
com o início adicional. Estado14 confirmado, dois slides renderizados e
inspecionados. Snapshot canônico e metadados locais atualizados; demais
slides e cronograma condicional preservados.
