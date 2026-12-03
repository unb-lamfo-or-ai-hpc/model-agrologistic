# HISTÓRICO SUPERADO — usar a entrega v2 dos quatro casos K1

A última decisão manda executar DET90,STO90,DET95,STO95 em K1,em cadeia.
Usar `docs/mvp3_beta_four_K1_manual_20261202.md` e o ZIP v2; não lançar v1.
O plano condicional abaixo foi substituído para a janela inicial.

# Busca auxiliar β/K — execução manual autorizada em02/12/2026

O pesquisador autorizou β90/K1 separadamente em DET/STO, parada no primeiro
K com vetor validado, avanço condicional para K2 e investigação β95 aproveitando
resultados anteriores. Não pedir novamente autorização para esses ramos já
autorizados. O NPAD permanece sob comando manual humano. Nenhum merge autorizado.

Esta é uma busca de **atendimento com capacidade emergencial permitida e
penalizada**, com α ausente. Não altera a definição original Kref4 ou os ledgers
P0 encerrados. O resultado deve informar custo,penalidades,status/gap e atendimento
por produto/cenário. A restrição β é rígida; a referência de quatro componentes
zero não é o critério de parada desta busca auxiliar.

## Pacote e upload pelo MobaXterm

Arquivo local:
`C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\output\mvp3-beta-frontier-20261202-v1.zip`.

SHA-256:
`f26accbf3abc7a70dea6f8a6900a3f6c1e110834f1c4c8a0a1b1289ea0d550d3`.

Enviar pelo painel SFTP do MobaXterm para
`/home/vrrcelestino/model-agrologistic-mvp30/`. Não usar scp PowerShell ou
criar arquivos diretamente em `/home/vrrcelestino`. O pacote12.579bytes contém
a entrada β,um helper preservado,dois scripts Bash,os testemunhos K3 e manifesto;
reutiliza a fonte e as entradas do `mvp3-single-case-20261201-v2` já instalado.
Não substituir pacotes,arquivos ou diretórios anteriores.

Recursos mantidos: DET intel-256/192GiB;STO intel-512/384GiB;32CPUs,
1nó/1tarefa,8h solver/12h Slurm,sem tuning,MIPGap/Seed nativos não alterados.
Licença existente selecionada somente no filho. Até5Agro/dez jobs totais
compartilhados com CFL; consultar fila antes de submeter. Não há espera por
suposta disponibilidade de duas sessões nem mudança no controlador CFL.

## 1. Preparar e conferir sem solver

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
PY=/home/vrrcelestino/venv313_g14/bin/python
ZIP="$BASE/mvp3-beta-frontier-20261202-v1.zip"
ENTRY="$BASE/mvp3-beta-frontier-20261202-v1"
test "$(id -un)" = vrrcelestino
test -f "$ZIP"
printf '%s  %s\n' 'f26accbf3abc7a70dea6f8a6900a3f6c1e110834f1c4c8a0a1b1289ea0d550d3' "$ZIP" | sha256sum -c -
test ! -e "$ENTRY"
"$PY" -X utf8 -I -B -m zipfile -e "$ZIP" "$ENTRY"
"$PY" -X utf8 -I -B -c 'import hashlib,json,pathlib,sys; p=pathlib.Path(sys.argv[1]); m=json.loads((p/"beta-package.json").read_bytes()); assert all(hashlib.sha256((p/n).read_bytes()).hexdigest()==h for n,h in m["files"].items()); print("BETA_PACKAGE_FILES_VERIFIED; NO_SOLVER")' "$ENTRY"
bash -n "$ENTRY/scripts/npad_mvp3_beta_job.sh"
bash -n "$ENTRY/scripts/npad_mvp3_beta_manual.sh"
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check det P1 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check sto P1 1
)
```

Os checks devem retornar K1,P1,beta0,9,alpha=null,fonte6426d1b7,
`optimizer_called=false` e os ledgers de referência DET9ceb2e40/STO7149d237.
Esses ledgers são apenas âncoras imutáveis de dados/fonte; não são reabertos.
Se a pasta de entrada já existir,não reextrair por cima; verificar sua origem.

## 2. Primeira janela — somente β90/K1, DET e STO

Podem ser submetidos em paralelo, respeitando a fila compartilhada. Cada
script refaz o check e conta a fila,sem reservar capacidade ou modificar jobs.
Executar cada submit uma vez e guardar o recibo. Não há test-only nesta receita.

```bash
squeue -u vrrcelestino -o '%.18i %.24j %.12T %.10M %.6D %R'

bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit det P1 1

bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit sto P1 1
```

Saídas e recibos em `mvp3-beta-results-20261202-v1/P1-det-K1` e `P1-sto-K1`,
distintos de P0 e da janela α. Saída ou recibo existente impede novo início.
Em retorno ambíguo/pedido sbatch rejeitado,preservar o recibo mesmo vazio e
conferir scheduler antes de nova tentativa; não apagá-lo para repetir.

A retransmissão pendente do TGZ STO/P4/2309702 não bloqueia esta janela
independente. Não executar novamente nem recoletar aquele job para resolver
problema de transferência. Originais v1–v4 e todas as tentativas são preservados.

## 3. Acompanhar e coletar os dois casos

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh status det P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh status sto P1 1
```

Depois do encerramento de cada caso,coletar sua linha uma vez:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh collect det P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh collect sto P1 1
```

Baixar os TGZ pelo MobaXterm com seus SHA para análise. Nomes incluem perfil,
modo,K,versão e job,por exemplo `mvp3-P1-det-K1-beta-v1-terminal-JOB.tgz`.
Slurm COMPLETED/0:0 sozinho não confirma atendimento ou ótimo. Preservar
limites,gaps,nulos,vetores e arquivos em qualquer retorno,inclusive falhas.

## 4. Como decidir a continuidade

`summary.json` inclui `decision`, `target_beta_met`, `beta_095_met`,
`proven_lower_K_infeasible`,contas por produto/cenário e `next_action`.

- **target_met:** vetor aceito cumpre β em todas as linhas; parar a busca
  daquele β. Em K1,é o mínimo da grade1..6. Incumbente validado de time-limit
  pode demonstrar atendimento,mas não ótimo de custo; manter gap/censura.
- **target_met e beta_095_met=true em P1:** o mesmo vetor prova β95 e o mesmo
  K mínimo; reutilizar. A função objetivo permanece, e o limite inferior P1
  continua válido no subconjunto β95. Sem novo job/status/tempo nativo P2.
- **target_met e beta_095_met=false em P1:** investigar P2/β95 no mesmo K,
  usando a pasta P1 como predecessor. Não avançar K por esse motivo.
- **native_infeasible:** somente status nativo inequívoco INFEASIBLE/código3,
  sem solução, permite avançar um K do mesmo β. A impossibilidade β90 também
  exclui β95 naquele K; terminar a busca90 antes da fase95.
- **hold_unresolved/falha sem summary:** parar para análise. Timeout sem
  incumbente,OOM,erro de licença,INF_OR_UNBD ou validação rejeitada não provam
  inviabilidade e não autorizam K maior. Não há retry/requeue automático.

Não executar todos os exemplos seguintes. Escolher somente o ramo respaldado
pelos resultados; o worker recusa predecessores incompatíveis ou redundância.
A autorização já cobre esses ramos condicionais; não requer nova pergunta de
rotina,mas cada comando continua manual e os arquivos anteriores permanecem.

### β90/K2 — apenas após β90/K1 nativamente inviável

Exemplo DET; para STO,trocar as duas ocorrências `det` por `sto`:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit det P1 2 /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-results-20261202-v1/P1-det-K1
```

### β95/K1 — após β90/K1 aceito,mas sem testemunho95

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit det P2 1 /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-results-20261202-v1/P1-det-K1
```

### β95/K2 — dois caminhos possíveis

Após β95/K1 nativamente inviável:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit det P2 2 /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-results-20261202-v1/P2-det-K1
```

Ou após β90/K2 aceito e sem testemunho95,com K1 já excluído pela cadeia90:

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v1/scripts/npad_mvp3_beta_manual.sh submit det P2 2 /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-results-20261202-v1/P1-det-K2
```

Os mesmos exemplos valem para STO com a substituição de modo em comando e
pasta. Para acompanhar/coletar um ramo,usar `status`/`collect` com seu modo,
perfil e K; predecessor não é necessário para essas consultas/coletas.

Se K2 for nativamente inviável,reutilizar o testemunho P0/K3 já validado para
β90/95; não executar novo K3. O pacote contém `known-K3-witnesses.json` com
origem e limites. K3 só será declarado mínimo quando os K menores estiverem
conclusivamente excluídos para aquele β. Sem K4,K5,K6 novos nesta busca.
