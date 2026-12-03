# MVP3 — execução científica manual de caso único — 01/12/2026

**Atualização após a coleta DET 2304980:** a sequência de períodos do bundle
v1 contém quatro retornos no calendário que afetam o balanço de estoque.
Preservar este pacote e seus resultados como diagnóstico. Não avançar para K2
com esta versão nem repetir seus starts. O STO 2304983 já iniciado deve ter
seu retorno preservado. A próxima instância precisa de derivação cronológica
explícita e identificação própria; ver o
[checkpoint da análise](checkpoints/20261201_det_k1_collected_sto_running_chronology.md).
Os comandos abaixo permanecem como registro da receita v1 utilizada.

O [pacote corrigido e os comandos v2](mvp3_single_case_v2_manual_20261201.md)
estão prontos para novos casos K1, sem sobrescrever o v1 ou reutilizar seu ledger.

A PR167 foi integrada em develop no commit
`d0692bbc656b77c9bb39d6dc98be00f2d3e58201`, após autorização para o head8c75081.
O incremento abaixo prepara a execução científica; nenhum modelo foi executado
pelo agente. O pesquisador decide e executa os comandos no NPAD, sem nova
solicitação de autorização da CLI pelo agente.

## Pacote pronto para MobaXterm

Arquivo local:

```text
C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\tmp\mvp3-single-case-20261201-v1.zip
```

SHA-256: `0ca5de5f554f5aa906ad910fd9d7d373d1e8c8ec6992748e98159d97b2612010`.
Tamanho: 6.871.010 bytes. São 67 membros: código, batch, oito arquivos do
bundle normalizado original e manifesto do pacote. Os dados foram copiados
sem alteração do handoff; o manifesto original mantém SHA4889bfee.
**Este pacote contém dados privados: mantenha-o fora de repositórios públicos.**
Não contém licença nem binário do solver. A regra de ignore cobre este ZIP.

Transfira manualmente no MobaXterm para:

```text
/home/vrrcelestino/model-agrologistic-mvp30/mvp3-single-case-20261201-v1.zip
```

## 1. Verificar e extrair uma vez

Na sessão existente de vrrcelestino, copie os comandos sem os delimitadores
Markdown. Não execute novamente as receitas antigas do S1-Q2303214.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v1"
PY=/home/vrrcelestino/venv313_g14/bin/python
test "$(id -un)" = vrrcelestino
test -d "$BASE"
printf '%s  %s\n' 0ca5de5f554f5aa906ad910fd9d7d373d1e8c8ec6992748e98159d97b2612010 "$BASE/mvp3-single-case-20261201-v1.zip" | sha256sum --strict -c -
test ! -e "$STAGE" && test ! -L "$STAGE"
mkdir -- "$STAGE"
"$PY" -I -B -m zipfile -e "$BASE/mvp3-single-case-20261201-v1.zip" "$STAGE"
bash -n "$STAGE/scripts/npad_mvp3_single_case.sh"
"$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_single_case.py" run --help
mkdir -p -- "$BASE/mvp3-results-20261201-v1"
)
```

Tudo é criado abaixo da pasta MVP3 escolhida. O ambiente existente é usado
por caminho absoluto; não há instalação/clone de ambiente. Não alterar os
arquivos extraídos entre níveis de K.

## 2. Submeter somente DET/P0/K1, uma vez

O batch solicita **um nó, uma tarefa, 32 CPUs, 192G e 12 horas**, na intel-256,
QOS preempt, sem account explícito e sem requeue. O solver mantém Method=-1,
Threads=0, TimeLimit=28.800s e MIPGap/Seed nativos. O watchdog do processo é
43.140s, com margem antes do limite do job. A quantidade de CPUs é declarada
para este experimento, não inferida do teste público de quatro CPUs.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v1"
RESULTS="$BASE/mvp3-results-20261201-v1"
test "$(id -un)" = vrrcelestino
test ! -e "$RESULTS/P0-det-K1"
test ! -e "$RESULTS/job-P0-det-K1.txt"
# Test-only é uma previsão, não um job submetido nem um ID a liberar.
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 1
# O recibo exclusivo é criado antes da única chamada de submissão.
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 1 > "$RESULTS/job-P0-det-K1.txt")
cat "$RESULTS/job-P0-det-K1.txt"
)
```

Não há hold/release adicional. Se a submissão falhar ou ficar ambígua, preserve
o recibo e consulte o scheduler; não apague o recibo para tentar novamente.
O diretório do resultado também é exclusivo e impede um segundo start.

## 3. Acompanhar e ler a saída

```bash
(
set -euo pipefail
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v1"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-det-K1.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
squeue -j "$JOB" -o '%.18i %.12u %.12T %.10M %.6D %R' || true
sacct -j "$JOB" --format=JobID,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList
)
```

Quando o job encerrar, inclusive em falha, inspecione:

```bash
BASE=/home/vrrcelestino/model-agrologistic-mvp30
cat "$BASE/mvp3-results-20261201-v1/P0-det-K1/terminal.json"
cat "$BASE/mvp3-results-20261201-v1/P0-det-K1/summary.json"
```

Se algum recibo não existir (por exemplo após preempção/OOM), retorne sacct,
slurm.out/err e os arquivos disponíveis. Não inferir inviabilidade matemática.
`events.jsonl` registra carregamento, derivação e fases nativas sem traceback
ou credenciais. A seleção de licença é feita só no filho Python, pelo caminho
existente `/home/vrrcelestino/model-agrologistic/secrets/gurobi.lic`; o pai e a
sessão não são alterados. Conteúdo de licença não é copiado/lido pelo lançador.

Resultados completos: `request.json`, `case.json`, `result.json`, `ledger.json`,
`summary.json`, `terminal.json` e logs. A serialização evita deepcopy dos vetores.
`common_relative_gap` é o gap relativo objetivo/limite, não porcentagem nem uma
leitura nativa MIPGap. Ausência de incumbente mantém objetivo/gap nulos.
`collected` significa saída registrada; o aceite científico é indicado pelo
validador e pelo estado do modo, não apenas pelo exit code do processo.

Para devolver a evidência pelo MobaXterm, depois do encerramento:

```bash
(
set -euo pipefail
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v1"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-det-K1.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/accounting-P0-det-K1.txt"
tar -czf "$BASE/mvp3-P0-det-K1-results.tgz" -C "$RESULTS" \
 P0-det-K1 job-P0-det-K1.txt accounting-P0-det-K1.txt "slurm-$JOB.out" "slurm-$JOB.err"
sha256sum "$BASE/mvp3-P0-det-K1-results.tgz"
)
```

O pacote de retorno também é privado. A análise pode começar pelo summary,
terminal e sacct; vetores completos permanecem disponíveis para a validação.

## 4. STO/P0/K1 e próximos K sob controle manual

Após coletar/analisar o primeiro retorno, o mesmo batch atende STO. O bloco é
independente e submete um único job:

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v1"
RESULTS="$BASE/mvp3-results-20261201-v1"
test ! -e "$RESULTS/P0-sto-K1"
test ! -e "$RESULTS/job-P0-sto-K1.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 1
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 1 > "$RESULTS/job-P0-sto-K1.txt")
cat "$RESULTS/job-P0-sto-K1.txt"
)
```

Para acompanhar/devolver STO, usar os mesmos comandos trocando det por sto.
Não iniciar K2..6 por antecipação. Um modo `satisfied` para; um modo `held` ou
`exhausted` exige análise. Somente `active` admite seu `next_K`. Um K superior
exige `--previous-ledger` no CLI (terceiro argumento do batch), apontando ao
ledger do próprio modo imediatamente anterior. O script não lança outro caso.
P1–P8 e populações maiores ficam fora deste lançador inicial.

## Verificações e escopo da fonte

Passaram16 testes locais de admissão/perfil, parada e continuação por modo,
reuso da validação, falhas de status, filho único e licença só no filho, com
vetores atribuídos à mão e sem solver. Sintaxe Bash e Ruff passaram. Não se
repetiu a coorte S1-Q nem se executou h215. O novo caminho de entrada foi
verificado de forma direcionada; os builders matemáticos e o validador de
unidades originais permanecem os integrados na PR167. Sua evidência numérica
anterior é reutilizada com esse escopo, sem relabelar os recibos antigos.
