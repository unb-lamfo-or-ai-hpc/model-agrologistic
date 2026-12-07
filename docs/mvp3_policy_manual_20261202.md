# SUBMISSÕES CONSUMIDAS — quatro casos iniciados manualmente em02/12/2026

DET/P3=2309699; DET/P4=2309700; STO/P3=2309701; STO/P4=2309702.
Todos RUNNING no último informe humano. Não repetir os blocos submit abaixo.
Usar somente status/coleta dos casos existentes conforme necessário.
Ver `docs/checkpoints/20261202_policy_window_four_jobs_running.md`.
O texto de preparo/autorização abaixo é histórico anterior aos quatro inícios.

# Janela α em K4 — pacote e comandos manuais — 02/12/2026

**Preparado, não executado.** A janela de quatro casos exige autorização
própria de execução científica CLI, segundo o contrato vigente. Nenhum merge
é necessário ou está autorizado nesta entrega. Não executar os blocos de
submissão antes dessa autorização. Preparação/check não abre sessão Gurobi.

Casos: DET/P3 α0,60; DET/P4 α0,50; STO/P3 α0,60; STO/P4 α0,50. Todos K4,
sem piso β adicional. P1/P2 serão documentados por reutilização dos vetores
P0, não por novos solves. Não reabrir P0/K nem lançar perfis combinados agora.

## Arquivos locais e transferência manual

Arquivo pronto:
`C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\output\mvp3-policy-entry-20261202-v1.zip`

SHA-256:
`16b4f3ed6d57d4d5a2bd7824d647636a3156d926b9e7194731d7815927da1587`.

Enviar esse ZIP pelo painel SFTP do **MobaXterm** para
`/home/vrrcelestino/model-agrologistic-mvp30/`. Não usar scp PowerShell,
não enviar/criar arquivos diretamente em `/home/vrrcelestino` e não substituir
o pacote v2. O ZIP novo contém apenas três scripts e um manifesto,6.846bytes;
reutiliza fonte/dados v2 e referências K4 já presentes no NPAD.

## 1. Preparação e validação sem solver

Executar uma vez, no terminal NPAD, após o upload. Se a pasta de entrada já
existir, parar e verificar sua origem; não apagar/reextrair por cima.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
PY=/home/vrrcelestino/venv313_g14/bin/python
ZIP="$BASE/mvp3-policy-entry-20261202-v1.zip"
ENTRY="$BASE/mvp3-policy-entry-20261202-v1"
test "$(id -un)" = vrrcelestino
test -f "$ZIP"
printf '%s  %s\n' '16b4f3ed6d57d4d5a2bd7824d647636a3156d926b9e7194731d7815927da1587' "$ZIP" | sha256sum -c -
test ! -e "$ENTRY"
"$PY" -X utf8 -I -B -m zipfile -e "$ZIP" "$ENTRY"
"$PY" -X utf8 -I -B -c 'import hashlib,json,pathlib,sys; p=pathlib.Path(sys.argv[1]); m=json.loads((p/"policy-entry.json").read_bytes()); assert all(hashlib.sha256((p/n).read_bytes()).hexdigest()==h for n,h in m["files"].items()); print("POLICY_ENTRY_FILES_VERIFIED; NO_SOLVER")' "$ENTRY"
bash -n "$ENTRY/scripts/npad_mvp3_policy_job.sh"
bash -n "$ENTRY/scripts/npad_mvp3_policy_manual.sh"
bash "$ENTRY/scripts/npad_mvp3_policy_manual.sh" check det P3
bash "$ENTRY/scripts/npad_mvp3_policy_manual.sh" check det P4
bash "$ENTRY/scripts/npad_mvp3_policy_manual.sh" check sto P3
bash "$ENTRY/scripts/npad_mvp3_policy_manual.sh" check sto P4
)
```

Cada check deve retornar `checked_not_executed`,K4,fonte6426d1b7 e o ledger
correto: DET9ceb2e40;STO7149d237. O hash completo é verificado pelo worker.
As referências são, respectivamente,
`mvp3-results-20261201-v2/P0-det-K4` e `.../P0-sto-K4`. O snapshot antigo
do outro modo dentro de cada ledger não é usado nem fundido.

## 2. Submissão manual dos quatro casos, após aprovação

DET usa intel-256/192GiB;STO intel-512/384GiB;32CPUs,1nó/1tarefa,
8h nativas/12h Slurm. Sem alteração dos parâmetros científicos automáticos.
Licença existente selecionada apenas no filho:
`/home/vrrcelestino/model-agrologistic/secrets/gurobi.lic`.

Consultar antes a fila compartilhada. O teto é cinco Agro/dez totais com
CFL; a consulta não reserva slots, nem altera o controlador do outro projeto.
Não há espera obrigatória por uma suposta disponibilidade de duas sessões.

```bash
squeue -u vrrcelestino -o '%.18i %.24j %.12T %.10M %.6D %R'
```

Cada linha abaixo é uma submissão distinta. Executar somente as linhas ainda
não consumidas, conferindo os recibos retornados. O script verifica de novo
referência e fila e recusa saída/recibo já existentes. Nenhum loop encadeia
casos, recursos não são alterados em jobs antigos e requeue é desabilitado.

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh submit det P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh submit det P4
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh submit sto P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh submit sto P4
```

Recibos e saídas novas em `mvp3-policy-results-20261202-v1`. Cada recibo é
`job-P3-det-K4.txt`,por exemplo. Se sbatch falhar ou produzir retorno ambíguo,
preservar o recibo mesmo vazio e consultar o scheduler antes de qualquer nova
tentativa. Não apagar o recibo para repetir. Erro real Gurobi permite preparar
nova tentativa manual com outra saída/recibo/job; este pacote não faz retry.

## 3. Acompanhamento e coleta

Consultar os quatro casos conforme necessário, sem monitor automático:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh status det P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh status det P4
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh status sto P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh status sto P4
```

Somente após o estado terminal de cada caso, coletar sua linha uma vez:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh collect det P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh collect det P4
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh collect sto P3
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-policy-entry-20261202-v1/scripts/npad_mvp3_policy_manual.sh collect sto P4
```

Baixar via MobaXterm cada TGZ e fornecer o SHA emitido. Eles ficam na pasta
do projeto, com nomes `mvp3-P3-det-K4-policy-v1-terminal-JOB.tgz`,por exemplo.
Não sobrescrever archives/recibos/saídas anteriores. Slurm COMPLETED/0:0
sozinho não certifica resultado científico: analisar summary,result e validação.
Sem incumbente utilizável, preservar nulos, limites e estado/censura.

O worker não altera nenhum ledger original e não decide próximo K/perfil.
Após os retornos, a contabilidade por produto/cenário indicará se os vetores
P3/P4 também atendem β90/95 e quais combinados ainda precisam de execução.
