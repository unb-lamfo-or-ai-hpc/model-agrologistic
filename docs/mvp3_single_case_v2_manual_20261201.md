# MVP3 — caso único v2 com cronologia corrigida — 01/12/2026

**Atualização posterior: K2/2305552 encerrou OUT_OF_MEMORY, sem ledger.**
Os blocos antigos K3/K4 abaixo não avançam esta falha. Usar a
[nova tentativa K2 com384GiB](mvp3_sto_k2_oom_replan_20261201.md), com
saída/recibo novos e predecessor K1 aceito. Nenhuma execução foi repetida pelo agente.

**Referência DET/P0 v2 concluída em K4:** 2305484 coletado/analisado,
satisfied/K_ref=4/next_K=null, validação accepted e quatro penalidades zeradas
na tolerância. **Não executar DET/K5/K6 nem repetir K4.** Os blocos de
submissão DET abaixo permanecem históricos e consumidos. STO/K1 2305292 está
COMPLETED/0:0 em 01:11:58, retorno agora analisado: accepted/não satisfatório,
next_K=2. Novo job2305552 informado RUNNING 00:00:29 após preflight K2;
não repetir K1/coleta nem lançamento K2. Coleta K1 histórica na seção 4.4,
fixada no caso e job corretos. Ver o
[checkpoint de referência](checkpoints/20261201_det_reference_K4_satisfied.md).

O pesquisador também solicitou coleta STO/K2 e execuções K3/K4. O
[guia STO específico](mvp3_sto_k2_k3_k4_manual_20261201.md) contém os blocos
completos, incluindo coleta K1 caso necessário e lançamento K2 se ainda não
existir (bloco agora consumido pelo lançamento informado 2305552). K3/K4
dependem dos próprios ledgers anteriores ativos; ainda não há resultado K2.
O job 2305292 é K1, não K2.

**Mandato vigente: até cinco jobs Agro em paralelo, sem bloqueio por espera
de STO ou sessão Gurobi presumida.** O pesquisador autoriza tentar os casos
e, se houver erro Gurobi, preparar nova tentativa manual preservando a anterior.
Sem probe prévio, retry automático ou alteração do pacote/controlador.

**Antes de qualquer futura submissão:** respeitar o orçamento compartilhado
com cfl-gurobi-gnn: teto de trabalho 10 jobs não terminais de vrrcelestino,
incluindo pendentes/retidos. Planejamento atual: Agrologistic 5,
CFL 5, a comunicar ao outro projeto; não há reserva automática ou modificação
de seu controlador. Ver a [consulta global e regra](npad_shared_job_budget_20261201.md).
As receitas de sbatch abaixo não implementam coordenação entre projetos;
uma consulta isolada não impede corrida com o controlador CFL. Não repetir
submissões já feitas nem editar/reextrair o pacote v2 para aplicar esta regra.

Histórico antes do K4: DET/P0/K3 2305326 coletado/analisado, SHA ebf6e9ad,
validação accepted, atendimento doméstico 100%, mas estática emergencial
positiva. DET active/next_K=4/K_ref=null. STO/P0/K1 confirmado como 2305292,
RUNNING em 00:35:12. **K4 pode ser submetido sem esperar STO**, usando
o ledger de DET/K3 e a seção 8 atualizada; coleta K4 na seção 4.3.
Ver o [novo mandato](checkpoints/20261201_parallel_five_and_gurobi_retry.md).
Não repetir submissão/coleta K1/K2/K3 ou STO/K1, nem apagar seus arquivos.
Ver o [checkpoint K3](checkpoints/20261201_det_v2_k3_accepted_wait_sto.md).

Atualização: DET v2/K1 2305143 foi coletado e analisado, arquivo SHA 450b5875.
Cronologia confirmada, ótimo sob tolerâncias e validação accepted; quatro
penalidades positivas, portanto não satisfatório. DET segue active com K2
elegível pelo próprio ledger v2; STO v2/K1 ainda não reportado. Não repetir
extração, submissão ou coleta desse start. Usar seção 5 para STO/K1 e seção 6
para DET/K2, mantendo o mesmo pacote v2. Ver o
[checkpoint científico](checkpoints/20261201_det_v2_k1_accepted_continue.md).

STO v1 2304983 foi coletado e analisado como terminal,
COMPLETED/0:0 em 49min36s, arquivo SHA 6aa44a50. As referências ao snapshot
parcial e à coleta v1 abaixo permanecem históricas; não repetir sua submissão
ou coleta para cumprir esta receita. Usar os comandos v2 para os novos casos.
Ver o [checkpoint terminal](checkpoints/20261201_sto_v1_terminal_v2_unsubmitted.md).

O v2 cria explicitamente uma derivação em memória do bundle original: ordena os
60 meses de 2021-01 a 2025-12, identifica a nova baseline e só então aplica P0/K.
Não regrava as planilhas nem o bundle original. Valores, chaves, probabilidades,
unidades, rede, custos, equações, fatores diários e tolerâncias permanecem iguais.
O estoque inicial original passa a anteceder o primeiro mês cronológico, janeiro/2021.
O primeiro e o último mês já eram os mesmos no v1; a correção é nos predecessores.

PR167 permanece integrada em develop no commit d0692bbc. Esta correção é um
incremento local, sem outro merge. O pacote contém o código exato identificado
no manifesto, inclusive a nova derivação; não depende de checkout Git no NPAD.
Os casos v2 começam em K1 com ledger novo por modo. Nunca usar ledger v1 no v2.
O STO v1 2304983 está encerrado e preservado: não reiniciar ou ressubmeter.

## Pacote privado e transferência manual

Arquivo local pronto:

```text
C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\tmp\mvp3-single-case-20261201-v2.zip
```

SHA-256:
`7b0451e945492b03f69970fd38908c081388a0b582db166eea71e45e78126e28`.
Tamanho: 6.872.904 bytes; 68 membros. Fonte científica:
`6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b`.

Use o MobaXterm já configurado com sua porta e chave para transferir o ZIP para:

```text
/home/vrrcelestino/model-agrologistic-mvp30/mvp3-single-case-20261201-v2.zip
```

O ZIP inclui dados privados; mantenha-o fora do Git público. Não contém licença
ou binário nativo. Seus oito arquivos de entrada são cópias byte a byte dos
contidos no pacote v1 preservado. O manifesto original continua com SHA
4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354.
A correção não é aplicada silenciosamente pelo loader histórico: o lançador v2
chama a derivação explicitamente e exporta `chronology.json` a cada caso.

## 1. Preparar o v2 uma vez — sem solver

Copie somente o conteúdo do bloco, sem os delimitadores Markdown:

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
PY=/home/vrrcelestino/venv313_g14/bin/python
test "$(id -un)" = vrrcelestino
test -d "$BASE"
printf '%s  %s\n' 7b0451e945492b03f69970fd38908c081388a0b582db166eea71e45e78126e28 "$BASE/mvp3-single-case-20261201-v2.zip" | sha256sum --strict -c -
test ! -e "$STAGE" && test ! -L "$STAGE"
mkdir -- "$STAGE"
"$PY" -I -B -m zipfile -e "$BASE/mvp3-single-case-20261201-v2.zip" "$STAGE"
bash -n "$STAGE/scripts/npad_mvp3_single_case.sh"
"$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_single_case.py" run --help
mkdir -p -- "$BASE/mvp3-results-20261201-v2"
)
```

Nenhum caminho v1 é alterado. Tudo que será criado fica abaixo da pasta MVP3;
nada é enviado/criado diretamente em `/home/vrrcelestino`. O ambiente continua
`/home/vrrcelestino/venv313_g14`, sem instalação ou modificação.

## 2. Submeter DET/P0/K1 corrigido — uma única vez

Recursos mantidos: uma tarefa, um nó, 32 CPUs, hint nomultithread, 192G,
12 horas, intel-256, QOS preempt, sem requeue. Não há account explícito;
o scheduler pode associar o usuário vrrcelestino à conta de grupo sxdsouza.
Solver: Method=-1, Threads=0, TimeLimit=28.800 s, MIPGap e Seed nativos.
Watchdog: 43.140 s. A licença é selecionada somente no filho Python, pelo
caminho existente `/home/vrrcelestino/model-agrologistic/secrets/gurobi.lic`.
Não alterar arquivos do stage entre níveis K.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
test "$(id -un)" = vrrcelestino
test -d "$RESULTS"
test ! -e "$RESULTS/P0-det-K1"
test ! -e "$RESULTS/job-P0-det-K1.txt"
# A previsão test-only não é um job submetido nem um número a liberar.
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 1
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 1 > "$RESULTS/job-P0-det-K1.txt")
cat "$RESULTS/job-P0-det-K1.txt"
)
```

O último número é o job efetivamente submetido. Não repetir submissão se falhar
ou ficar ambígua; preserve o recibo e consulte o scheduler. Não há release extra.
Não é necessário repetir a qualificação pública S1-Q aceita.

## 3. Acompanhar, sem alterar a execução

O bloco abaixo acompanha DET v2. Para STO v2, mude somente MODE para sto.
Para acompanhar o STO antigo 2304983, use VERSION=v1 e MODE=sto.

```bash
(
set -euo pipefail
BASE=/home/vrrcelestino/model-agrologistic-mvp30
VERSION=v2
MODE=det
K=1
RESULTS="$BASE/mvp3-results-20261201-$VERSION"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-$MODE-K$K.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
squeue -j "$JOB" -o '%.18i %.12u %.12T %.10M %.6D %R' || true
sacct -j "$JOB" --format=JobID,State,Elapsed,ExitCode,MaxRSS,AllocCPUs,NodeList
if [[ -f "$RESULTS/P0-$MODE-K$K/terminal.json" ]]; then
    cat "$RESULTS/P0-$MODE-K$K/terminal.json"
fi
if [[ -f "$RESULTS/P0-$MODE-K$K/summary.json" ]]; then
    cat "$RESULTS/P0-$MODE-K$K/summary.json"
fi
)
```

Ausência do job em squeue após terminar é normal; o accounting e os resultados
determinam o encerramento. `collected` significa saída registrada: o aceite
científico ainda depende do validador e do critério de satisfação.
`common_relative_gap` é uma fração; multiplique por 100 para porcentagem.

Além dos arquivos v1 usuais, o v2 exporta `chronology.json`, com ordens antiga
e nova, identidades de baseline e ligações invertidas removidas. A identidade
da cronologia também aparece no summary e no resultado completo. O ledger
fica vinculado à baseline corrigida. Nenhum próximo K é lançado automaticamente.

## 4. Coletar somente depois do término

O arquivo STO v1 com SHA
357fcfa1a0b236383c2367851d39194c2a6a5767ad9290087f04deb49c710d98
foi gerado durante RUNNING: é um snapshot parcial, não resultado terminal.
Preserve-o. O nome terminal abaixo é diferente, inclusive ao usar VERSION=v1.
O bloco recusa coleta enquanto o job estiver ativo e não sobrescreve arquivos
de accounting ou arquivos compactados já existentes com esses nomes.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
VERSION=v2
MODE=det
K=1
RESULTS="$BASE/mvp3-results-20261201-$VERSION"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-$MODE-K$K.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Ainda sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-$MODE-K$K-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-$MODE-K$K-results-$VERSION-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-$MODE-K$K.txt" "$ACCOUNTING")
for item in "P0-$MODE-K$K" "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

Para devolver o STO antigo após terminar: execute o mesmo bloco com VERSION=v1
e MODE=sto. Ele produzirá `mvp3-P0-sto-K1-results-v1-terminal.tgz`, preservando
o arquivo parcial já informado. Baixe o retorno por MobaXterm e informe seu SHA.
Se faltar terminal.json/summary.json após falha, a coleta preserva os arquivos
disponíveis. Não transformar falha ou ausência de incumbente em inviabilidade.

### 4.1. Coleta específica do DET/K2 2305301

Este bloco não usa o valor K=1 do exemplo genérico. Verifica o recibo de
DET/K2 e cria somente o accounting/arquivo compactado K2, sem sobrescrever K1.
Execute uma vez; se algum nome K2 já existir, preserve-o e não remova o
arquivo para repetir o comando.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
JOB=2305301
test "$(cut -d';' -f1 "$RESULTS/job-P0-det-K2.txt")" = "$JOB"
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
test "$STATE" = COMPLETED
ACCOUNTING="accounting-P0-det-K2-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-det-K2-results-v2-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-det-K2.txt" "$ACCOUNTING")
for item in P0-det-K2 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

Baixe `mvp3-P0-det-K2-results-v2-terminal.tgz` pelo MobaXterm para a pasta
OneDrive habitual e informe o SHA-256. Não iniciar DET/K3 antes de analisar K2.

### 4.2. Coleta futura específica do DET/K3

Somente após o job DET/K3 encerrar; os nomes estão fixados em K3.
Não execute novamente a coleta K1 ou K2 para obter este retorno.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-det-K3.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Ainda sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-det-K3-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-det-K3-results-v2-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-det-K3.txt" "$ACCOUNTING")
for item in P0-det-K3 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

### 4.3. Coleta futura específica do DET/K4

Somente após o job K4 ter sido submetido pela seção 8 e terminado.
Os nomes abaixo estão fixados em K4; não reutilizar coleta K1/K2/K3.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
JOB=$(cut -d';' -f1 "$RESULTS/job-P0-det-K4.txt")
[[ "$JOB" =~ ^[0-9]+$ ]]
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Ainda sem encerramento confirmado: %s\n' "$STATE"; exit 1 ;;
esac
ACCOUNTING="accounting-P0-det-K4-terminal-$JOB.txt"
ARCHIVE="$BASE/mvp3-P0-det-K4-results-v2-terminal.tgz"
(set -o noclobber
 sacct -n -P -j "$JOB" --format=JobIDRaw,State,ExitCode,Elapsed,AllocCPUS,ReqMem,MaxRSS,NodeList > "$RESULTS/$ACCOUNTING")
ITEMS=("job-P0-det-K4.txt" "$ACCOUNTING")
for item in P0-det-K4 "slurm-$JOB.out" "slurm-$JOB.err"; do
    if [[ -e "$RESULTS/$item" ]]; then ITEMS+=("$item"); fi
done
(set -o noclobber
 tar -czf - -C "$RESULTS" "${ITEMS[@]}" > "$ARCHIVE")
sha256sum "$ARCHIVE"
printf 'Retorno para download manual: %s\n' "$ARCHIVE"
)
```

### 4.4. Coleta STO/P0/K1 v2 — job 2305292

Executar somente após o scheduler confirmar término. O bloco não abre Gurobi,
não consome nova licença ou submete jobs. Se ainda estiver ativo, termina
antes de criar arquivos. Os nomes não sobrescrevem resultados v1 ou DET.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
RESULTS="$BASE/mvp3-results-20261201-v2"
JOB=2305292
test "$(cut -d';' -f1 "$RESULTS/job-P0-sto-K1.txt")" = "$JOB"
STATE=$(sacct -n -P -j "$JOB" --format=JobIDRaw,State | awk -F'|' -v j="$JOB" '$1 == j {print $2; exit}')
case "$STATE" in
    COMPLETED|FAILED|TIMEOUT|OUT_OF_MEMORY|CANCELLED*|PREEMPTED|NODE_FAIL|BOOT_FAIL|DEADLINE) ;;
    *) printf 'Aguardar encerramento STO 2305292: %s\n' "$STATE"; exit 1 ;;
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

Baixar `mvp3-P0-sto-K1-results-v2-terminal.tgz` pelo MobaXterm para a pasta
OneDrive habitual e informar seu SHA. STO/K2 depende da análise desse retorno.
O ledger independente STO não reabre DET/P0 já satisfeito em K4.

## 5. STO/P0/K1 corrigido — execução manual separada

**Submissão já consumida: 2305292. Não repetir o bloco abaixo.** Ele fica
como registro; para acompanhar/coletar, usar MODE=sto e K=1 nas seções 3 e 4.

Após analisar o primeiro retorno corrigido e decidir iniciar STO, execute o
bloco abaixo uma vez. Ele não continua nem substitui o job STO v1.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
test "$(id -un)" = vrrcelestino
test -d "$RESULTS"
test ! -e "$RESULTS/P0-sto-K1"
test ! -e "$RESULTS/job-P0-sto-K1.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 1
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" sto 1 > "$RESULTS/job-P0-sto-K1.txt")
cat "$RESULTS/job-P0-sto-K1.txt"
)
```

K2..6 continuam sequenciais e apenas para modo active, usando o ledger v2 do
próprio modo imediatamente anterior como terceiro argumento do batch. Parar
no primeiro satisfactory validado; satisfied, held ou exhausted não avançam.
Não reutilizar ledger v1, saltar K ou lançar casos para completar simetria.

## 6. DET/P0/K2 — uma execução manual com ledger v2 de K1

O retorno DET/K1 2305143 foi validado e não satisfaz o critério de zeragem.
Seu ledger permanece active/next_K=2. O bloco abaixo submete somente DET/K2,
com os mesmos recursos e limites, e não interfere no STO. Não reextrair ou
editar o stage; não usar os ledgers v1 ou o ledger de outro modo.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PREVIOUS="$RESULTS/P0-det-K1/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
test ! -e "$RESULTS/P0-det-K2"
test ! -e "$RESULTS/job-P0-det-K2.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 2 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 2 "$PREVIOUS" > "$RESULTS/job-P0-det-K2.txt")
cat "$RESULTS/job-P0-det-K2.txt"
)
```

Para acompanhar e coletar DET/K2, use seções 3 e 4 com VERSION=v2, MODE=det,
K=2. O retorno terá nome `mvp3-P0-det-K2-results-v2-terminal.tgz`.
Para STO/K1, use VERSION=v2, MODE=sto, K=1, com o recibo próprio da seção 5.
Não iniciar K3 antes de analisar o retorno K2 e verificar o estado do modo.

## 7. DET/P0/K3 — uma execução manual com ledger v2 de K2

**Submissão e coleta já consumidas: 2305326. Não repetir o bloco abaixo.**

K2 foi validado, mas ainda tem demanda não atendida e estática emergencial.
Seu ledger está active/next_K=3. O comando abaixo usa o mesmo pacote/recursos
e submete somente K3. Não reinicia K2 nem interfere no job 2305292.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PREVIOUS="$RESULTS/P0-det-K2/ledger.json"
test "$(id -un)" = vrrcelestino
test -f "$PREVIOUS"
test ! -e "$RESULTS/P0-det-K3"
test ! -e "$RESULTS/job-P0-det-K3.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 3 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 3 "$PREVIOUS" > "$RESULTS/job-P0-det-K3.txt")
cat "$RESULTS/job-P0-det-K3.txt"
)
```

Para acompanhar, use seção 3 com VERSION=v2, MODE=det, K=3. Para coletar,
use seção 4.2, já fixada em K3. K4 aguarda a análise K3; satisfied interrompe
DET, active admite somente seu próximo K. Não avançar por antecipação.

## 8. DET/P0/K4 — sem espera por STO, até cinco jobs Agro

**Submissão e coleta consumidas: 2305484. DET satisfeito em K4; não repetir
este bloco nem preparar K5/K6.** Conteúdo abaixo preserva a receita utilizada.

K3 foi validado, mas não satisfatório por estática emergencial; seu ledger
admite K4. O pesquisador revogou a espera por STO/sessão presumida e autoriza
até cinco jobs Agro em paralelo, dentro dos dez compartilhados. O bloco conta
jobs da fila; para os casos deste pacote, o nome Agro é mvp3-P0. A consulta
não reserva vaga e não mede capacidade da licença. Não abre sessão de teste.
Um erro Gurobi real admite nova tentativa manual com saída/recibo novos.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
STAGE="$BASE/mvp3-single-case-20261201-v2"
RESULTS="$BASE/mvp3-results-20261201-v2"
PREVIOUS="$RESULTS/P0-det-K3/ledger.json"
test "$(id -un)" = vrrcelestino
QUEUE=$(squeue -h -r -u vrrcelestino -o '%i|%j')
TOTAL=$(printf '%s\n' "$QUEUE" | awk 'NF {n++} END {print n+0}')
AGRO=$(printf '%s\n' "$QUEUE" | awk -F'|' '$2 == "mvp3-P0" {n++} END {print n+0}')
if (( TOTAL >= 10 )); then
    printf 'Teto compartilhado de jobs atingido: %s. Aguardar.\n' "$TOTAL"
    exit 1
fi
if (( AGRO >= 5 )); then
    printf 'Teto Agro de cinco jobs atingido: %s. Aguardar.\n' "$AGRO"
    exit 1
fi
test -f "$PREVIOUS"
test ! -e "$RESULTS/P0-det-K4"
test ! -e "$RESULTS/job-P0-det-K4.txt"
env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --test-only --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 4 "$PREVIOUS"
(set -o noclobber
 env -u SBATCH_ACCOUNT -u SBATCH_REQUEUE sbatch --parsable --no-requeue "$STAGE/scripts/npad_mvp3_single_case.sh" det 4 "$PREVIOUS" > "$RESULTS/job-P0-det-K4.txt")
cat "$RESULTS/job-P0-det-K4.txt"
)
```

Para acompanhar, seção 3 com VERSION=v2, MODE=det, K=4. Para coletar, seção
4.3, específica K4. Não iniciar K5 antes de analisar K4 e o estado do modo.

## Verificação proporcional realizada

Passaram 34 testes locais sem solver, com imports de engines nativos bloqueados:
preservação dos dados, meses ausentes/duplicados inválidos, predecessor de
estoque no builder simbólico, balanço com estoque positivo, limites cumulativos,
integração do lançador e rejeição de ledger v1. Os dois modos reais passaram
pela derivação e pela preparação de P0/K1, sem construir modelo nativo ou chamar
otimizador. Todos os campos de dados exceto períodos/metadados são iguais;
todos os limites cumulativos mensais foram conferidos independentemente,
inclusive nos nove cenários STO. Ruff, help Python e sintaxe Bash passaram.

Nenhuma solução corrigida foi calculada localmente. Não se inferem objetivo,
atendimento ou K_ref corrigidos dos resultados v1. Nenhuma ação no NPAD ou
merge foi executada pelo agente. Evidência em
[verificação dos dados reais](evidence/mvp3_chronology_real_inputs_20261201.json).
