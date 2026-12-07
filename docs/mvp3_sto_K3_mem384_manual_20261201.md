# STO/P0/K3 com384GiB: execução manual preparada — 01/12/2026

**Histórico consumido:** K3 foi executado como job2306597 e seu retorno
aceito em02/12/2026,não satisfatório. Não repetir os blocos de submissão
ou coleta abaixo. O próximo nível é K4,cuja receita está em
`docs/mvp3_sto_K4_mem384_manual_20261202.md`,ainda aguardando autorização.

Pré-requisito científico concluído: STO/K2 job2306130 validado, não satisfatório,
ledger active/next_K=3. Consulte o checkpoint
`docs/checkpoints/20261201_sto_K2_2306130_accepted_next_K3.md`.
**Execução manual autorizada pelo pesquisador em01/12/2026:** um único
STO/P0/K3 no NPAD,384GiB e mesmos limites. Esta autorização abrange o
preflight, a submissão única, acompanhamento e coleta abaixo. O agente
não acessa o NPAD nem presume que o job já tenha sido submetido.
Sem merge, reexecução de K2 ou lançamento automático de K4.

## Submissão de um único K3

Não precisa transferir outro pacote de dados. O bloco abaixo reutiliza o
worker e o script v2 já instalados. A nova partição/memória na linha de comando
sobrescreve as diretivas192GiB/intel-256 do script, sem editá-lo.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
PREVIOUS="$BASE/mvp3-sto-K2-m384-r1-20261201/P0-sto-K2/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
"$PY" -X utf8 -I -B -c 'import sys; sys.path.insert(0,sys.argv[1]); from scripts.run_mvp3_single_case import case_state; s=case_state({"mode":"sto","K":3,"previous_ledger":sys.argv[2]}); assert s["sha256"]=="2123c5d665a5229a1ee4ce56c8ff02e9112aa7c56bd72fade35be72f5b22c354"; print("ACCEPTED_K2_LEDGER; NEXT_STO_K=3; NO_SOLVER")' "$STAGE" "$PREVIOUS"
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 || AGRO >= 5 )); then
    printf 'Teto de jobs: total=%s Agro=%s\n' "$TOTAL" "$AGRO"
    exit 1
fi
test ! -e "$RESULTS/P0-sto-K3"
test ! -e "$RESULTS/job-P0-sto-K3.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue --partition=intel-512 --mem=384G --cpus-per-task=32 "$STAGE/scripts/npad_mvp3_single_case.sh" sto 3 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue --partition=intel-512 --mem=384G --cpus-per-task=32 "$STAGE/scripts/npad_mvp3_single_case.sh" sto 3 "$PREVIOUS" > "$RESULTS/job-P0-sto-K3.txt")
printf 'JOB_REAL_STO_K3='
cat "$RESULTS/job-P0-sto-K3.txt"
)
```

O preflight não importa solver nem abre licença. O worker compute mantém
licença apenas no filho; não definir GRB_LICENSE_FILE globalmente. Não se
introduz account explícito de grupo. Uma consulta de fila não reserva slots
contra submissões concorrentes pelo controlador CFL.

Não repetir o bloco após gerar recibo, inclusive se o retorno for ambíguo.
`sbatch --test-only` fornece uma previsão, não outro experimento executado.
O job real fica no arquivo `job-P0-sto-K3.txt`.

## Acompanhamento

```bash
RESULTS=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K3.txt")
sacct -j "$JOB" --format=JobID,State,Elapsed,ExitCode,MaxRSS,AllocCPUs,ReqMem,NodeList
```

## Coleta após estado terminal

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
test "$(id -un)" = vrrcelestino
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-sto-K3.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1==j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-sto-K3-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-sto-K3-results-v2-m384-terminal.tgz"
test ! -e "$RESULTS/$ACCOUNTING"
test ! -e "$ARCHIVE"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUs,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=(job-P0-sto-K3.txt "$ACCOUNTING")
for item in P0-sto-K3 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para MobaXterm: %s\n' "$ARCHIVE"
)
```

Baixar o novo TGZ para a pasta OneDrive usual, preservando o nome, ambos
os TGZs K2 e todas as demais tentativas. A nova saída K3 é separada do
diretório da tentativa K2 com384GiB e do diretório K2 com OOM.
