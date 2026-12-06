# h215 | Repetição instrumentada de STO/P0/K2

O job 2305552 atingiu o limite de memória de uma alocação de 192 GiB.
Sua repetição 2306130, com 384 GiB, produziu um vetor aceito com gap de
0,009205%. O MaxRSS do step foi 265,37 GiB e o pico declarado pelo Gurobi
foi 358,10 GB decimais. A nova tentativa mede o mesmo caso e preserva
os dois retornos e seus registros. Esta é a exceção h215/K2. A campanha
de escala usa K=4 e as referências P0 já apuradas continuam encerradas.

O pacote contém apenas código. No NPAD ele usa o bundle v2 e o ledger K1
já existentes. O script confere os hashes desses artefatos e exige que
o caso derivado tenha o mesmo hash de entrada matemática do job 2306130.
O pacote v1 verificou os hashes no NPAD e parou no pré-check por comparar
o código atual com o selo do ledger histórico. O v2 valida esse ledger
contra os bytes e a versão originais. Ele registra a proveniência da
réplica em `replication.json`, sem reemitir o ledger ou alterar a busca
de referência. Mantêm-se 384 GiB,
`intel-512`, 32 CPUs, seleção automática de método e threads, prazo de
8 h nativas e alocação de 12 h. O comando reserva a saída da nova tentativa.

## 1. Transferência manual e verificação

Pelo MobaXterm, envie `mvp3-sto-k2-telemetry-source-20261205-v2.zip` e
`mvp3-sto-k2-telemetry-source-20261205-v2.zip.sha256` à pasta do projeto.
Execute o bloco abaixo uma vez no terminal do NPAD.

```bash
(
set -euo pipefail
umask 077
cd /home/vrrcelestino/model-agrologistic-mvp30
name=mvp3-sto-k2-telemetry-source-20261205-v2
sha256sum -c "$name.zip.sha256"
mkdir "$name"
unzip -q "$name.zip" -d "$name"
bash "$name/scripts/npad_mvp3_sto_k2_telemetry.sh" check
)
```

## 2. Execução manual do único job

```bash
bash /home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-k2-telemetry-source-20261205-v2/scripts/npad_mvp3_sto_k2_telemetry.sh submit
```

O subcomando gera um recibo novo. A alocação efetiva é do usuário
`vrrcelestino`. O Slurm pode mostrar a associação de conta padrão.

## 3. Acompanhamento e coleta manual

```bash
S=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-k2-telemetry-source-20261205-v2/scripts/npad_mvp3_sto_k2_telemetry.sh
bash "$S" status
bash "$S" collect
```

Use `collect` em estado terminal. Baixe pelo MobaXterm o TGZ identificado
no SHA-256. O pacote de retorno inclui os dados parciais se houver falha.
O arquivo `replication.json` identifica o ledger histórico e o caso repetido.

### Retorno 2315696 do pacote v2

O Slurm retornou duas linhas iguais de estado para o job principal.
Use o coletor corrigido `scripts/npad_collect_mvp3_case.sh` como um
arquivo separado na pasta do projeto do NPAD. A coleta admite registros
repetidos quando estado e código de saída concordam. O TGZ mantém todas
as linhas do Slurm, incluindo os steps e os tempos de CPU disponíveis.

```bash
B=/home/vrrcelestino/model-agrologistic-mvp30
RUN="$B/mvp3-sto-k2-telemetry-r2-20261205-v2"
SRC="$B/mvp3-sto-k2-telemetry-source-20261205-v2"
bash "$B/mvp3-collect-terminal-20261206.sh" "$RUN" P0-sto-K2 \
  "$B/mvp3-P0-sto-K2-telemetry-r2-v2-terminal-2315696.tgz" \
  /home/vrrcelestino/venv313_g14/bin/python \
  "$SRC/scripts/summarize_mvp3_resources.py" 2315696
```

A execução já terminou. Após transferir o TGZ e o SHA-256, use o
pós-processamento offline documentado na PR #170, com `--case P0-sto-K2`
e `--job 2315696`.

## Leitura da telemetria

- O relógio monotônico do processo registra carregamento, preparação,
  construção, otimização, extração, validação independente e
  gravação. O arquivo de amostras informa intervalos de 5 s e amostras
  nas transições. Os máximos observados são acompanhados da contagem por
  fase. Uma fase interrompida tem duração final desconhecida.
- Os eventos registram a primeira observação de 10%, 5%, 1% e 0,01% do
  gap em atualizações de incumbente e bound e o tempo nativo correspondente.
  `terminal_gap_threshold` fornece um limite superior de tempo observado.
  Limiar ausente fica censurado. Validação do vetor terminal e progresso
  do callback são evidências distintas.
- O log fornece o teto de threads, a declaração de barreira e a contagem
  final quando disponíveis. O monitor também registra afinidade e threads
  do processo. Compare MaxRSS do Slurm, RSS amostrado, uso do cgroup e
  atributos do solver nos respectivos escopos. A matriz original,
  presolve, raiz, Work e contagens acompanham o retorno quando observados.
- A réplica mede fases antes indisponíveis. Diferenças para 2306130 podem
  refletir o nó, a busca ou o custo de observação. Use as métricas
  comuns para comparação e identifique os campos inéditos como tal.
