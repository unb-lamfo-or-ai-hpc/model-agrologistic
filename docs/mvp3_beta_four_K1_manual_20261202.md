## Encerramento em03/12/2026 — quatro casos β/K1 aceitos

STO95/2309974 retransmitido,SHAf56c8c42 correto,validado accepted. Todos os
quatro casos2309971-2309974 aceitos. Mínimo K=1 para90/95 em DET/STO na
grade1..6 com emergências permitidas. Não executar K2/K3 para essa busca.
Todos os submits/coletas consumidos; não repetir comandos históricos abaixo.
P0 Kref4 preservado; pendência do antigo STO/P4 é distinta. Ver
`docs/checkpoints/20261203_beta_K1_all_four_accepted_closed.md` e
`docs/evidence/mvp3_beta_K1_all_four_summary_20261203.json`.

## Retomada em03/12/2026 — mínimos β comprovados em K1

DET90/2309971,STO90/2309972 e DET95/2309973 aceitos:K mínimo1 na grade1..6,
com emergências permitidas;sem K2/K3 para esses alvos. STO95/2309974 coletado,
mas o TGZ local32MiB está truncado(SHA41bad35c vs f56c8c42,gzip EOF).
Baixar novamente o mesmo arquivo remoto para novo destino local,sem repetir submit,
collect ou solver. A pausa foi encerrada; a pendência é de transferência.
Ver `docs/checkpoints/20261203_beta_K1_three_accepted_STO95_transfer_pending.md`.
Os planos e instruções de pausa abaixo são históricos onde superados.

# SUBMETIDO — retomar no item3 após a pausa — 02/12/2026

Recibos humanos: DET90=2309971 -> STO90=2309972 -> DET95=2309973 ->
STO95=2309974,dependências afterany. ZIP/manifesto/checks conferidos no NPAD.
**Não repetir os itens1e2 ou o lançador.** Ainda sem estado atual/resultado
científico informado. Retomar pelo item3,consultar e coletar cada caso
terminal uma vez no item4. Checkpoint:
`checkpoints/20261202_pause_beta_K1_jobs_2309971_2309974_submitted.md`.

# Histórico da entrega: quatro casos β em K1 — 02/12/2026

**Decisão final do pesquisador:** executar DET/90%,STO/90%,DET/95%,STO/95%,
todos em K1,α ausente,sequencialmente. Depois dos quatro retornos,decidir
como avançar. Essa decisão substitui o preparo anterior de somente dois
casos e a dispensa automática dos testes95. Os resultados90 continuarão
disponíveis para comparação,mas os dois casos95 serão otimizações próprias.
Nenhum K2/K3 é enfileirado. Não iniciar o pacote v1 em paralelo ao v2.

## Pacote pronto

Arquivo local:
`C:\Users\cvict\.codex\worktrees\agro-mvp3-s1-native\agro-gurobi-20261112\output\mvp3-beta-frontier-20261202-v2.zip`

SHA-256:
`6ea4455832eec81bf0f181d20d370f6328eedd59e02196c1711692a428cfaa47`.

Enviar o ZIP pelo SFTP do **MobaXterm** para
`/home/vrrcelestino/model-agrologistic-mvp30/`. Não usar scp PowerShell
ou criar/enviar arquivos diretamente em `/home/vrrcelestino`. O pacote
13.347bytes contém somente scripts e manifesto. Fonte científica e entradas
continuam no `mvp3-single-case-20261201-v2` existente; originais, pacotes
anteriores e ledgers P0 não são alterados.

| Ordem | Modo/perfil | β | K | Partição | Memória |
|---|---|---:|---:|---|---|
| 1 | DET/P1 | 0,90 | 1 | intel-256 | 192GiB |
| 2 | STO/P1 | 0,90 | 1 | intel-512 | 384GiB |
| 3 | DET/P2 | 0,95 | 1 | intel-256 | 192GiB |
| 4 | STO/P2 | 0,95 | 1 | intel-512 | 384GiB |

Todos:1nó,1tarefa,32CPUs,8h solver/12h Slurm; configuração automática
anterior preservada,sem tuning. Licença existente selecionada apenas no
processo filho. Capacidade emergencial permanece permitida e penalizada.
Não foi imposto requisito adicional de zerar as quatro penalidades.

## 1. Upload, extração e check sem solver

Após o upload,executar no terminal NPAD. Se a pasta de entrada já existir,
parar e conferir sua origem; não sobrescrever/reextrair por cima.

```bash
(
set -euo pipefail
umask 077
BASE=/home/vrrcelestino/model-agrologistic-mvp30
PY=/home/vrrcelestino/venv313_g14/bin/python
ZIP="$BASE/mvp3-beta-frontier-20261202-v2.zip"
ENTRY="$BASE/mvp3-beta-frontier-20261202-v2"
test "$(id -un)" = vrrcelestino
test -f "$ZIP"
printf '%s  %s\n' '6ea4455832eec81bf0f181d20d370f6328eedd59e02196c1711692a428cfaa47' "$ZIP" | sha256sum -c -
test ! -e "$ENTRY"
"$PY" -X utf8 -I -B -m zipfile -e "$ZIP" "$ENTRY"
"$PY" -X utf8 -I -B -c 'import hashlib,json,pathlib,sys; p=pathlib.Path(sys.argv[1]); m=json.loads((p/"beta-package.json").read_bytes()); assert all(hashlib.sha256((p/n).read_bytes()).hexdigest()==h for n,h in m["files"].items()); print("BETA_FOUR_K1_PACKAGE_VERIFIED; NO_SOLVER")' "$ENTRY"
bash -n "$ENTRY/scripts/npad_mvp3_beta_job.sh"
bash -n "$ENTRY/scripts/npad_mvp3_beta_manual.sh"
bash -n "$ENTRY/scripts/npad_mvp3_beta_four_K1.sh"
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check det P1 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check sto P1 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check det P2 1
bash "$ENTRY/scripts/npad_mvp3_beta_manual.sh" check sto P2 1
)
```

Esperado: quatro `checked_not_executed`,K1,β correto,alpha=null,
`initial_four=true`,fonte6426d1b7 e `optimizer_called=false`.
Referências imutáveis P0/K4: DET ledger9ceb2e40 e STO7149d237. O worker
deriva os novos casos em K1 a partir do baseline cronológico, sem reabrir
ou editar os ledgers. O helper K4 serve apenas para conferir a âncora de
fonte/dados. Testes locais verificaram a passagem de K1/P1 e K1/P2 ao caso.

## 2. Submeter a cadeia uma única vez

```bash
squeue -u vrrcelestino -o '%.18i %.24j %.12T %.10M %.6D %R'

bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_four_K1.sh
```

O lançador confere os quatro casos e exige espaço para quatro jobs
não terminais:até5Agro/dez totais com CFL. A consulta não reserva capacidade
nem altera seu controlador. Não foi reintroduzido o bloqueio antigo de
duas sessões. Há quatro chamadas explícitas de sbatch,sem test-only.

O primeiro job inicia conforme recursos. Os demais usam `afterany` do job
imediatamente anterior: DET90 → STO90 → DET95 → STO95. Assim,um resultado
inconclusivo não impede outro caso independente,mas nunca provoca avanço K,
repetição ou ajuste automático. `afterany` apenas ordena; não certifica
viabilidade científica. Requeue está desabilitado em todos.

O comando imprime os quatro IDs reais e dependências. Guardá-los e informar
no chat antes da pausa,se possível. Recibos e saídas novos em
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-results-20261202-v2/`.
Não repetir o lançador: ele recusa a pasta de resultados existente. Se houver
submissão parcial ou saída ambígua,preservar todos os recibos,inclusive vazios,
e conferir os IDs no scheduler; não apagar diretórios nem executar o lançador
novamente. A recuperação dos casos restantes deve respeitar esses recibos.

Cada caso mantém seus limites próprios. Quatro alocações sequenciais podem
consumir até48h Slurm,mais espera por recursos; a pausa superior a12h não
garante que todos tenham terminado. Não há monitoramento pelo agente.

## 3. Consultar após a pausa

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh status det P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh status sto P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh status det P2 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh status sto P2 1
```

## 4. Coletar uma vez cada caso terminal

Executar a linha correspondente somente após o encerramento daquele caso.
O coletor verifica o estado e recusa sobrescrever accounting/TGZ existente.

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh collect det P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh collect sto P1 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh collect det P2 1
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-beta-frontier-20261202-v2/scripts/npad_mvp3_beta_manual.sh collect sto P2 1
```

TGZ emitidos na pasta do projeto com nomes
`mvp3-P1-det-K1-beta-v2-terminal-JOB.tgz`,por exemplo. Baixar via MobaXterm
e enviar caminhos/SHA. Preservar todo retorno,mesmo falha,OOM ou timeout.
Slurm COMPLETED/0:0 sozinho não prova sucesso científico.

## Decisão científica após os retornos

Verificar β por produto e, no STO,em cada cenário. Vetor validado que cumpra
o piso em K1 demonstra o mínimo da grade1..6 para aquele alvo,com emergências
permitidas. Um incumbente de time-limit pode demonstrar atendimento,sem
demonstrar ótimo de custo; manter status,gap e limites reais.

Resultado abaixo do piso,timeout sem incumbente,erro de licença,OOM ou
INF_OR_UNBD não provam inviabilidade. Avanço para K2 só após classificação
concludente,por decisão na retomada. K3 já possui testemunhos P0 aceitos
para90/95,mas isso não prova que K1/K2 sejam inviáveis. Não reabrir Kref4.

Hipótese: as emergências penalizadas podem tornar β90/K1 viável com custo
maior,apesar do P0/K1 não cumprir o piso por produto/cenário. A inviabilidade
não deve ser presumida. O experimento mantém as capacidades emergenciais
e seus vínculos de ativação; exigir emergência zero seria outro teste.

O TGZ STO/P4/2309702 com transferência incompleta permanece como pendência
separada. Não repetir seu submit/collect. Nenhum novo merge autorizado.
