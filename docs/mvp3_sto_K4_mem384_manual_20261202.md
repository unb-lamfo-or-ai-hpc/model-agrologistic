# HISTÓRICO CONSUMIDO — K4 concluído e aceito em02/12/2026

Job2307824 COMPLETED/0:0, vetor validado e satisfatório. STO Kref4, próximoK
nulo; DET também Kref4. **Não repetir submissão/coleta já realizadas e não
executar K5/K6.** Os comandos abaixo são exclusivamente histórico.
Ver docs/checkpoints/20261202_sto_reference_K4_satisfied_stageA_closed.md.

# STO/P0/K4 com384GiB — comandos preparados em02/12/2026

K3/job2306597 aceito,mas não satisfatório. STO active/next_K=4/Kref=null.
DET permanece encerrado emKref4. Não repetir K3 ou DET/K4.

**Submissão consumida pelo pesquisador: job2307824**,RUNNING em00:01:37.
2307823 foi previsão test-only. Não repetir o bloco de submissão.
Usar acompanhamento e coleta quando necessário; nenhum K4 submetido pelo agente.
Os blocos de submissão abaixo permanecem como histórico consumido. Não exige novo upload de
pacote ou edição do worker original.

Recursos: intel-512,384GiB,32CPUs,1nó/1tarefa,8h nativas/12h Slurm.
Modelo,dados,Method=-1,Threads=0,gap/seed/tolerâncias e licença no filho
permanecem. O predecessor é o ledger K3 íntegro da execução2306597.

## 1. Submissão única

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PREVIOUS="$RESULTS/P0-sto-K3/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
"$PY" -X utf8 -I -B -c 'import sys; sys.path.insert(0,sys.argv[1]); from scripts.run_mvp3_single_case import case_state; s=case_state({"mode":"sto","K":4,"previous_ledger":sys.argv[2]}); assert s["sha256"]=="f6c6e8f86b8e56e6faa10caa3c46a59553a572d618c23ab129c89b2d8bd86755"; print("ACCEPTED_K3_LEDGER; NEXT_STO_K=4; NO_SOLVER")' "$STAGE" "$PREVIOUS"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 || AGRO >= 5 )); then
    printf 'Teto de jobs: total=%s Agro=%s\n' "$TOTAL" "$AGRO"
    exit 1
fi
test ! -e "$RESULTS/P0-sto-K4"
test ! -e "$RESULTS/job-P0-sto-K4.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue --partition=intel-512 --mem=384G --cpus-per-task=32 "$STAGE/scripts/npad_mvp3_single_case.sh" sto 4 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue --partition=intel-512 --mem=384G --cpus-per-task=32 "$STAGE/scripts/npad_mvp3_single_case.sh" sto 4 "$PREVIOUS" > "$RESULTS/job-P0-sto-K4.txt")
printf 'JOB_REAL_STO_K4='
cat "$RESULTS/job-P0-sto-K4.txt"
)
```

O test-only é previsão. O job real fica em job-P0-sto-K4.txt; não repetir
submissão após esse recibo,inclusive se o retorno for ambíguo. Consultas de
fila não reservam capacidade frente a outros projetos. Sem account de grupo
explícito,sem alteração de QOS/controlador e sem lançamento automático K5.

## 2. Acompanhamento

```bash
(
set -euo pipefail
RESULTS=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K4.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
sacct -j "$JOB" --format=JobID,State,Elapsed,ExitCode,MaxRSS,AllocCPUs,ReqMem,NodeList
)
```

## 3. Coleta depois do estado terminal

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
test "$(id -un)" = vrrcelestino
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K4.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1==j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-sto-K4-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-sto-K4-results-v2-m384-terminal.tgz"
test ! -e "$RESULTS/$ACCOUNTING"
test ! -e "$ARCHIVE"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUs,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=(job-P0-sto-K4.txt "$ACCOUNTING")
for item in P0-sto-K4 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para MobaXterm: %s\n' "$ARCHIVE"
)
```

Baixar por MobaXterm o arquivo mvp3-P0-sto-K4-results-v2-m384-terminal.tgz
para a pasta OneDrive habitual,preservando o nome e os arquivos anteriores.
O nome com m384 distingue a classe de memória e a coleta de possíveis nomes
históricos. Não sobrescrever nenhum archive/recibo/saída já existente.

Após retorno,validar/classificar antes de encerrar STO ou preparar K5.
O modo para no primeiro satisfatório validado,sem completar K superiores.
Sem otimizações,NPAD,commit/push ou merge pelo agente nesta preparação.

Verificação proporcional:estrutura dos comandos reutilizada dos blocos K3
já checados por Bash-n. As substituições K,caminho predecessor,hash e nomes
de saída foram conferidas localmente. Não foi repetida a qualificação pública
ou uma nova execução científica para validar esta receita.
