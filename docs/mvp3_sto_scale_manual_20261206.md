# NPAD | Série STO/P0/K4 em h300, h400 e h500

Os três casos mantêm K=4, P0, β e α ausentes, 60 meses em ordem
cronológica e nove cenários equiprováveis. Os casos usam o K de
referência de h215 para comparar as escalas. Cada caso tem seu
próprio pedido, recibo e resultado.

| Caso | Armazéns existentes | Candidatos | Variáveis estimadas |
| --- | ---: | ---: | ---: |
| h300 | 146 | 154 | 25.269.544 |
| h400 | 146 | 254 | 42.322.944 |
| h500 | 146 | 354 | 63.696.344 |

O pacote usa a base normalizada v2 já instalada no NPAD. As três
derivações foram verificadas offline. O processo filho no nó de cálculo
revalida a entrada matemática de cada caso antes de construir o modelo.
Ele usa o mesmo motor instrumentado da réplica h215 e o perfil de
referência Gurobi 14, com método e threads automáticos e 8 h nativas.
A licença é definida no ambiente desse processo filho.

Cada job solicita um nó, uma tarefa, 32 CPUs, 983.040 MiB (960 GiB) e até 12 h em
`amd-3tb`. Usar a mesma classe de partição para os três casos facilita
a comparação entre eles. O h215 de referência rodou em Intel, e essa
diferença deve acompanhar a comparação de tempos. A memória é uma
alocação planejada. O h500 tem cerca de 4,5 vezes as colunas de h215, e
o controle STO/K2 de h215 chegou a 265,87 GiB de uso amostrado no cgroup.
O pedido revisado cabe no envelope solicitado pelo pesquisador. O risco
de OOM permanece, especialmente em h500.

A série v1 (2316792, 2316793 e 2316794) terminou em falha no batch
antes do step Python. No v2, o caminho compartilhado do pacote é
passado ao batch como argumento, inclusive quando o Slurm executa a
cópia no spool. O step seleciona 32 CPUs dentro da máscara permitida
pelo Slurm e registra a máscara herdada e a usada. O valor de CPUs
da alocação Slurm permanece no retorno como uma medida distinta.

## 1. Transferir e verificar

Transfira pelo MobaXterm `mvp3-sto-scale-20261206-v2.zip` e
`mvp3-sto-scale-20261206-v2.zip.sha256` à pasta do projeto. No NPAD:

```bash
(
  set -euo pipefail
  umask 077
  cd /home/vrrcelestino/model-agrologistic-mvp30
  name=mvp3-sto-scale-20261206-v2
  sha256sum -c "$name.zip.sha256"
  mkdir "$name"
  unzip -q "$name.zip" -d "$name"
  bash "$name/scripts/npad_mvp3_sto_scale.sh" check
)
```

## 2. Submeter a série uma vez

```bash
S=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-scale-20261206-v2/scripts/npad_mvp3_sto_scale.sh
bash "$S" submit 983040
```

O script confere a capacidade planejada da fila e faz um `sbatch --test-only`.
O argumento de `submit` é o pedido de memória por nó em MiB. A partição
permanece `amd-3tb` para as três escalas.
Em seguida, submete h300 retido, cria h400 com `afterany:h300` e h500 com
`afterany:h400`, confere os três recibos e libera h300. A dependência
`afterany` permite ao próximo caso entrar na fila após qualquer estado
terminal do anterior, inclusive OOM ou timeout. A série ocupa até três
posições na fila e executa um caso por vez. O orçamento de parede,
excluindo fila, é de até 36 h. Em caso de falha parcial na submissão,
consulte os recibos usando `status` antes de qualquer recuperação.

## 3. Acompanhar

```bash
S=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-scale-20261206-v2/scripts/npad_mvp3_sto_scale.sh
bash "$S" status
```

O status usa `sacct --units=M` para conferir o pedido de memória em MiB.
Os recibos ficam em `mvp3-sto-scale-20261206-v2-results/h300/job.txt`,
`h400/job.txt` e `h500/job.txt` dentro do diretório de resultados.

## 4. Coletar cada retorno terminal

```bash
S=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-scale-20261206-v2/scripts/npad_mvp3_sto_scale.sh
bash "$S" collect 300
bash "$S" collect 400
bash "$S" collect 500
```

Cada comando imprime o caminho e SHA-256 do TGZ para baixar via
MobaXterm. É possível coletar um caso enquanto o seguinte executa.
Os retornos incluem log nativo, validação disponível, duração e RSS
amostrado por fase, marcos de gap, horas de CPU reportadas pelo Slurm
e contadores de pico do cgroup quando registrados. Em caso de OOM ou
timeout, preservam-se os dados produzidos até a interrupção.

O pós-processamento offline executa o GRBLogTools sobre cada TGZ e
mantém separados o estado Slurm, a validação do vetor e as observações
do log. Em todas as escalas, o diretório de caso no TGZ é `P0-sto-K4`.

```bash
python -I -B scripts/postprocess_mvp3_return.py \
  --archive "$TGZ" --sha256 "$SHA256" --job "$JOB_ID" \
  --case P0-sto-K4 --output "$DIRETORIO_NOVO_DE_ANALISE"
```

[Slurm, dependências de jobs](https://slurm.schedmd.com/sbatch.html#OPT_dependency).
