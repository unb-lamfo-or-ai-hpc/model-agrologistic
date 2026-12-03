# STO v2 — coleta K1/K2 e execução sequencial K3/K4 — 01/12/2026

**Atualização vigente: K2/2306130 aceito e não satisfatório; próximo K3.**
O correto predecessor é o ledger da tentativa384GiB, não o diretório K2 com
OOM. Recursos próximos384GiB/intel-512. Use o novo
[guia K3](mvp3_sto_K3_mem384_manual_20261201.md). Os blocos históricos abaixo
não incorporam essa mudança. Aguardar autorização CLI conforme o último
mandato do pesquisador; nenhum K3 foi submetido pelo agente.

**Atualização posterior: K2/2305552 encerrou OUT_OF_MEMORY, sem ledger.**
Os blocos antigos K3/K4 abaixo não avançam esta falha. Usar a
[nova tentativa K2 com384GiB](mvp3_sto_k2_oom_replan_20261201.md), com
saída/recibo novos e predecessor K1 aceito. Nenhuma execução foi repetida pelo agente.

O job 2305292 é STO/P0/K1, confirmado pelo recibo. O novo sacct é
COMPLETED/0:0 em 01:11:58 (4.318 s) nos quatro registros, root 32 CPUs,
step 64 CPUs, MaxRSS step 79.061.568 K. O retorno K1 v2 agora está analisado,
SHA 2a47512c conferido, validação accepted e não satisfatório: next_K=2.
O pesquisador já informou novo job2305552 RUNNING 00:00:29 após preflight K2;
confirmar request/recibo no retorno. Não repetir submissão/coleta K1 ou
lançamento K2. Próximo é coletar K2 após término e analisar antes de K3.
Ver o [checkpoint atual](checkpoints/20261201_sto_v2_K1_accepted_K2_running.md).

Os blocos solicitados de coleta K2 e execução K3/K4 estão abaixo. Se K2 já
foi executado em outro job, a coleta usa seu próprio recibo. Se não existe,
coletar K1 e usar o bloco K2 somente se o ledger indicar active/next_K=2.
K3 usa ledger STO/K2; K4 usa ledger STO/K3. Não executar K3/K4 juntos:
a sequência e a parada no primeiro satisfatório permanecem. Os comandos
verificam o ledger com a função existente do próprio pacote, sem solver ou
licença no login, antes de sbatch. Não há espera por DET ou sessão presumida.

DET/P0 já está satisfeito em K_ref=4 e não será reaberto por um ledger STO
com snapshot antigo do outro modo. Mesmo pacote v2 e mesmos recursos.
Limites: cinco jobs Agro e dez globais, sem alteração do controlador CFL.
Nenhum comando abaixo foi executado no NPAD pelo agente.

## 1. Coleta do job confirmado STO/K1 — 2305292

**Coleta recebida e analisada; não repetir.** Bloco mantido como histórico.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
test -f "$RESULTS/job-P0-sto-K1.txt"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K1.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
test "$JOB" = 2305292
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Ainda sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-sto-K1-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-sto-K1-results-v2-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-sto-K1.txt" "$ACCOUNTING")
for item in P0-sto-K1 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

## 2. Coleta STO/K2 solicitada — se já houver recibo desse caso

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
test -f "$RESULTS/job-P0-sto-K2.txt"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K2.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Ainda sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-sto-K2-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-sto-K2-results-v2-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-sto-K2.txt" "$ACCOUNTING")
for item in P0-sto-K2 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

Baixe o arquivo gerado pelo MobaXterm para a pasta OneDrive habitual e informe o SHA. Não sobrescrever arquivos de coleta existentes; se já houver um arquivo, preservar e verificar seu conteúdo/hash.

## 3. Execução STO/K3 — somente com ledger K2 ativo

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PREVIOUS="$RESULTS/P0-sto-K2/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
"$PY" -I -B -c 'import sys; sys.path.insert(0,sys.argv[1]); from scripts.run_mvp3_single_case import case_state; case_state({"mode":"sto","K":int(sys.argv[2]),"previous_ledger":sys.argv[3]}); print("LEDGER_OK_STO_NEXT_K="+sys.argv[2])' "$STAGE" 3 "$PREVIOUS"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 || AGRO >= 5 )); then
    printf 'Teto de jobs atingido: total=%s, Agro=%s\n' "$TOTAL" "$AGRO"
    exit 1
fi
test ! -e "$RESULTS/P0-sto-K3"
test ! -e "$RESULTS/job-P0-sto-K3.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 3 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 3 "$PREVIOUS" > "$RESULTS/job-P0-sto-K3.txt")
cat "$RESULTS/job-P0-sto-K3.txt"
)
```

## 4. Execução STO/K4 — após resultado K3, se ainda ativo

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
"$PY" -I -B -c 'import sys; sys.path.insert(0,sys.argv[1]); from scripts.run_mvp3_single_case import case_state; case_state({"mode":"sto","K":int(sys.argv[2]),"previous_ledger":sys.argv[3]}); print("LEDGER_OK_STO_NEXT_K="+sys.argv[2])' "$STAGE" 4 "$PREVIOUS"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 || AGRO >= 5 )); then
    printf 'Teto de jobs atingido: total=%s, Agro=%s\n' "$TOTAL" "$AGRO"
    exit 1
fi
test ! -e "$RESULTS/P0-sto-K4"
test ! -e "$RESULTS/job-P0-sto-K4.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 4 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 4 "$PREVIOUS" > "$RESULTS/job-P0-sto-K4.txt")
cat "$RESULTS/job-P0-sto-K4.txt"
)
```

## 5. Se STO/K2 ainda não foi executado

**Lançamento já informado como 2305552 após preflight K2; não repetir o bloco.**

Coletar/analisar K1 primeiro. O bloco abaixo só prossegue se o ledger K1 existir, estiver ativo e indicar K2; não presume o resultado K1. Não executar se K2 já foi submetido.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PREVIOUS="$RESULTS/P0-sto-K1/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
"$PY" -I -B -c 'import sys; sys.path.insert(0,sys.argv[1]); from scripts.run_mvp3_single_case import case_state; case_state({"mode":"sto","K":int(sys.argv[2]),"previous_ledger":sys.argv[3]}); print("LEDGER_OK_STO_NEXT_K="+sys.argv[2])' "$STAGE" 2 "$PREVIOUS"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 || AGRO >= 5 )); then
    printf 'Teto de jobs atingido: total=%s, Agro=%s\n' "$TOTAL" "$AGRO"
    exit 1
fi
test ! -e "$RESULTS/P0-sto-K2"
test ! -e "$RESULTS/job-P0-sto-K2.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 2 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 2 "$PREVIOUS" > "$RESULTS/job-P0-sto-K2.txt")
cat "$RESULTS/job-P0-sto-K2.txt"
)
```

## Acompanhamento e preservação

Para acompanhar qualquer caso já submetido, usar o recibo job-P0-sto-KN.txt correspondente e os comandos squeue/sacct existentes. Na coleta futura, usar nomes fixados no próprio K, nunca reutilizar K1. Nenhum salto, repetição de start, alteração de tolerância ou reabertura de DET está autorizado por estas receitas. Erro Gurobi admite nova tentativa manual em saída/recibo novos, preservando a anterior, sem loop automático.
