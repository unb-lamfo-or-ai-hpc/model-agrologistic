# Série STO/P0/K4 v2 | h300 e h400 aceitos

Os jobs 2316808 (h300) e 2316809 (h400) terminaram com
`COMPLETED/0:0`. O pós-processamento offline com GRBLogTools 4.0.1
leu os dois TGZs, conferiu os hashes internos dos artefatos de
telemetria e vinculou os resultados às entradas qualificadas do
pacote v2. Os SHA-256 dos arquivos abaixo foram calculados localmente.
A conferência contra os hashes impressos pelo coletor NPAD continua
pendente.

## Resultado e recursos observados

| Medida | h300 · 2316808 | h400 · 2316809 |
| --- | ---: | ---: |
| Validação independente | Aceita | Aceita |
| Critério P0 nos nove cenários em K=4 | Satisfeito | Satisfeito |
| Objetivo penalizado, R$ bilhões | 384,086162 | 379,684519 |
| Bound, R$ bilhões | 384,069435 | 379,669435 |
| Gap final | 0,00435514% | 0,00397284% |
| Variáveis originais | 25.269.544 | 42.322.944 |
| Restrições lineares originais | 1.140.122 | 1.572.222 |
| Não nulos originais | 95.296.086 | 161.736.086 |
| Work reportado | 2.652,22 | 6.369,58 |
| Nós explorados | 1 | 1 |
| Tempo impresso da relaxação da raiz | 1.867,89 s | 4.870,98 s |
| Tempo Slurm do job | 54min36s | 2h06min58s |
| Tempo nativo do Gurobi | 2.524,32 s | 6.405,31 s |
| MaxRSS do step | 71,65 GiB | 118,29 GiB |
| Pico do cgroup do worker | 72,51 GiB | 122,17 GiB |
| Pico de memória do alocador Gurobi | 77,18 GB | 130,81 GB |

O critério P0 exige os quatro componentes dentro da tolerância em
cada cenário. Os dois vetores têm zero declarado para as quatro
penalidades em todos os cenários e os resíduos físicos ficam abaixo
da tolerância. Os gaps e o status ótimo referem-se às tolerâncias
configuradas. O objetivo h400 é R$ 4,402 bilhões menor que o de h300,
cerca de 1,146%. Cada resultado corresponde à sua rede e à formulação
de entrada. O resultado em K=4 não determina a menor capacidade
admissível das populações maiores.

Ambos rodaram no mesmo nó AMD `fat03` em `amd-3tb`, com 960 GiB
solicitados e limite efetivo de cgroup de 960 GiB. O Slurm registrou
32 na alocação e 64 no step. A máscara aplicada ao worker tem 32
CPUs nos dois casos. Os logs declaram teto 32, barreira 29 e
32 threads ao término. O contador `memory.failcnt` ficou em zero
nos dois casos. Entre os retornos observados, h400 tem 1,67 vez
o número de variáveis, 2,54 vezes o tempo nativo e 1,68 vez o
pico do cgroup de h300. A referência h215 em Intel conserva a
comparação computacional descritiva por configuração.

| Fase observada pelo aplicativo, s | h300 | h400 |
| --- | ---: | ---: |
| Construção | 313,35 | 537,04 |
| Otimização | 2.524,59 | 6.405,58 |
| Extração | 82,55 | 141,02 |
| Validação independente | 164,77 | 273,98 |
| Gravação | 115,40 | 189,44 |

Os maiores intervalos entre amostras na construção foram 239,70 s
e 376,33 s. Na otimização foram 5,22 s nos dois casos. Os picos
por fase são observações amostradas com essas limitações. O pico
integral do cgroup é o contador do kernel.

| Limiar | h300, segundos nativos | h400, segundos nativos |
| --- | ---: | ---: |
| 10% | 2.103,67 | 5.297,07 |
| 5% | 2.103,67 | 5.297,07 |
| 1% | 2.103,67 | 5.297,07 |
| 0,01% | 2.507,39 | 6.366,49 |

Os marcos vêm do callback `MIPSOL`. O GRBLogTools recuperou
143/203 linhas de raiz e 4/7 linhas de busca em h300/h400. Os
arquivos derivados de cada caso estão sob `output/` nas pastas
`mvp3-h300-sto-k4-2316808-offline` e
`mvp3-h400-sto-k4-2316809-offline`.

## Proveniência e próximo retorno

| Job | Bytes do TGZ | SHA-256 local |
| --- | ---: | --- |
| 2316808 | 88.952.082 | `f06df1e8b417eba1e6b59e225039d8316a8e6c294ef111aae9db7d6fcd1ff380` |
| 2316809 | 146.790.849 | `daa40e7dfac61bfef5cb6a08d77a9c966bc84246fcc4f24447731d8dd07249ca` |

O job h500 (2316810) estava `RUNNING` em `fat03` há 3h02min43s
na última consulta fornecida. Após o encerramento, coletar o próprio
retorno h500 com o lançador v2 e aplicar o mesmo protocolo. A síntese
da série para o artigo e o Apêndice G aguarda esse terceiro retorno.
