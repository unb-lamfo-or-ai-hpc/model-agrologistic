# Pausa | Série STO/P0/K4 no NPAD

O pesquisador confirmou a submissão manual da série v2 e pediu a pausa.
O pacote verificou o manifesto da base normalizada v2 e os três casos
STO/P0/K4, com α e β ausentes. O SHA-256 do pacote é
`e2d46b5bb63b956f051dd8786f6dd0dcdc1270461b0f43fd9c64e63675408665`.

## Recibos e último estado informado

| Caso | Job | Dependência | Estado na consulta fornecida |
| --- | ---: | --- | --- |
| h300 | 2316808 | Primeiro da série | `RUNNING` há 1min10s, step Python há 47s |
| h400 | 2316809 | `afterany:2316808` | `PENDING` |
| h500 | 2316810 | `afterany:2316809` | `PENDING` |

O identificador 2316807 corresponde ao teste de agendamento. O recibo
`CHAIN_SUBMITTED` identifica as três submissões consumidas. O Slurm
mostrou `ReqMem=960G` para os três jobs, equivalente a 983.040 MiB
solicitados por nó em `amd-3tb`. Na consulta de h300, `AllocCPUS`
mostrou 32 na alocação e 64 no step. Afinidade efetiva, threads do
Gurobi, memória consumida e resultado dependem do retorno coletado.
Os limites são de 8 h nativas e 12 h Slurm por caso.

As tentativas v1 2316792, 2316793 e 2316794 foram preservadas como
falhas no batch antes do step Python. O v2 usa novos diretórios e
recibos. Os jobs já submetidos seguem na sua dependência, inclusive
após término não bem-sucedido do predecessor. Durante a pausa,
retomar a análise somente quando o pesquisador voltar com instruções
ou evidência. Os retornos terminais ainda estão pendentes.

## Checklist na retomada

- [x] Conferir pacote v2 e base cronológica.
- [x] Registrar os três IDs reais, os pedidos de recursos e as dependências.
- [ ] Consultar os IDs existentes com `status`.
- [ ] Coletar cada caso terminal e transferir seu TGZ e SHA-256 pelo MobaXterm.
- [ ] Conferir o arquivo, aplicar o GRBLogTools offline e cruzar Slurm,
      telemetria, gap e validação independente. Conservar os retornos parciais.
- [ ] Incorporar os resultados aceitos ao artigo e ao Apêndice G.

```bash
S=/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-scale-20261206-v2/scripts/npad_mvp3_sto_scale.sh
bash "$S" status
# Executar a coleta de cada caso após o respectivo término.
bash "$S" collect 300
bash "$S" collect 400
bash "$S" collect 500
```

Os recibos estão em
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-scale-20261206-v2-results/`,
um `job.txt` por escala. O
[guia da série](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e2779082069723bac411590baa0e7f64cba20ff2/docs/mvp3_sto_scale_manual_20261206.md)
e o [pós-processador](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e2779082069723bac411590baa0e7f64cba20ff2/scripts/postprocess_mvp3_return.py)
estão na PR #170.

## Tratamento dos resultados

O artigo na PR #169 explicita a referência h215 STO/P0/K4 em Intel Xeon
com 384 GiB e a série AMD com 960 GiB. Tempo, memória e marcos de gap
serão reportados por configuração. Speedup, eficiência paralela e
efeito isolado de população exigem hardware e alocação pareados.
A réplica h215 STO/K2 da PR #171 continua sendo um controle
instrumentado separado. As três PRs seguem abertas para `develop`.
