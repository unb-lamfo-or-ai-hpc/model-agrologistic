# h500/STO/P0/K1 manual pilot on the NPAD

Transfer `mvp3-h500-sto-k1-v1.zip` through MobaXterm to `/home/vrrcelestino/model-agrologistic-mvp30`. Use a new terminal after transfer. The following block stages the frozen source and executes no optimization.

```bash
set -euo pipefail
BASE=/home/vrrcelestino/model-agrologistic-mvp30
ZIP="$BASE/mvp3-h500-sto-k1-v1.zip"
STAGE="$BASE/mvp3-h500-sto-k1-v1"
RUN="$BASE/mvp3-h500-sto-k1-v1-results"
test "$(id -un)" = vrrcelestino
printf '%s  %s\n' \
  9ed91ccc963789e4f265e2c7ed7805ba18c09c3447610326b4dd78d8e6e4160d "$ZIP" |
  sha256sum -c -
mkdir -- "$STAGE"
unzip -q "$ZIP" -d "$STAGE"
(cd "$STAGE" && sha256sum -c --quiet SOURCE.sha256)
```

After author approval, the following command block submits just h500/K1. Its fresh results directory protects the attempt against duplicate submission.

```bash
(
  set -euo pipefail
  umask 077
  test "$(id -un)" = vrrcelestino
  mkdir -- "$RUN"
  queue=$(squeue -h -r -u vrrcelestino -o '%i|%j')
  total=$(awk 'NF {n++} END {print n+0}' <<< "$queue")
  agro=$(awk -F'|' '$2 ~ /^mvp3-/ {n++} END {print n+0}' <<< "$queue")
  (( total < 10 && agro < 5 ))
  env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --chdir="$BASE" \
    "$STAGE/scripts/npad_h500_k1.sh" "$STAGE" "$RUN"
  (set -o noclobber
   env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --chdir="$BASE" \
     --output="$RUN/slurm-%j.out" --error="$RUN/slurm-%j.err" \
     "$STAGE/scripts/npad_h500_k1.sh" "$STAGE" "$RUN" > "$RUN/job.txt")
  cat "$RUN/job.txt"
)
```

For progress and terminal collection, use the receipt from the same session. After the terminal state appears, run the final block once, then download the archive and its hash through MobaXterm.

```bash
JOB=$(cut -d';' -f1 "$RUN/job.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
squeue -j "$JOB" -o '%.18i %.12T %.10M %R' || true
sacct -j "$JOB" --format=JobID,State,Elapsed,ExitCode,AllocCPUs,ReqMem,MaxRSS,NodeList
```

```bash
(
  set -euo pipefail
  JOB=$(cut -d';' -f1 "$RUN/job.txt")
  [[ "$JOB" =~ ^[0-9]+$ ]]
  STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State |
    awk -F'|' -v j="$JOB" '$1==j && $2!="" {state=$2} END {print state}')
  case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Aguardando estado terminal: %s\n' "$STATE"; exit 1 ;;
  esac
  ARCHIVE="$BASE/mvp3-h500-P0-sto-K1-v1-terminal-$JOB.tgz"
  test ! -e "$ARCHIVE"
  sacct -n -P -j "$JOB" --format=JobIDRaw,State,Elapsed,ExitCode,AllocCPUs,ReqMem,MaxRSS,NodeList \
    > "$RUN/accounting-$JOB.txt"
  (set -o noclobber; tar -czf - -C "$RUN" . > "$ARCHIVE")
  sha256sum "$ARCHIVE"
)
```

Preserve a failed submitted attempt with its receipt and log. A dry-run error can leave an empty attempt directory. Inspect the directory before any retry and use a distinct results path if Slurm may have accepted the submission.
