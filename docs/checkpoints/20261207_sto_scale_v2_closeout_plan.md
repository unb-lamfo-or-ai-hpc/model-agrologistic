# MVP3.0 | Fechamento experimental STO e plano de conclusão

O retorno h500 do job 2316810 foi coletado. O TGZ tem 219.276.966 bytes
e SHA-256 `2d369f8334de87c0315817f880e22381f12052cdaf7e5f7e82d4d0a1605e39c6`,
igual ao informado no NPAD. O pós-processamento offline com
GRBLogTools 4.0.1 conferiu a entrada matemática
`cb2d6ba2bbd2a08a5d705f180667e4d4468bfbb09eaa56103cd77919e39eb518`,
o recibo Slurm e os seis hashes internos da telemetria. A validação
independente registrou zero verificações com falha. O retorno atingiu
o critério P0 nos nove cenários, com K=4, α e β ausentes.

## Série de escala observada

| Medida | h300 · 2316808 | h400 · 2316809 | h500 · 2316810 |
| --- | ---: | ---: | ---: |
| Objetivo penalizado, R$ bilhões | 384,086162 | 379,684519 | 373,894602 |
| Bound, R$ bilhões | 384,069435 | 379,669435 | 373,888210 |
| Gap final | 0,00435514% | 0,00397284% | 0,00170957% |
| Variáveis originais | 25.269.544 | 42.322.944 | 63.696.344 |
| Restrições lineares originais | 1.140.122 | 1.572.222 | 2.004.322 |
| Não nulos originais | 95.296.086 | 161.736.086 | 245.456.086 |
| Tempo nativo, s | 2.524,32 | 6.405,31 | 12.254,70 |
| Tempo do job Slurm | 54min36s | 2h06min58s | 3h54min20s |
| Work | 2.652,22 | 6.369,58 | 11.990,62 |
| Tempo impresso da raiz, s | 1.867,89 | 4.870,98 | 9.943,34 |
| MaxRSS do step, GiB | 71,65 | 118,29 | 187,26 |
| Pico do cgroup, GiB | 72,51 | 122,17 | 189,17 |
| Pico do alocador Gurobi, GB decimais | 77,18 | 130,81 | 203,56 |

Os três jobs terminaram `COMPLETED/0:0` com ótimo nas tolerâncias do
Gurobi. Rodaram no AMD `fat03` com limite efetivo de 960 GiB,
afinidade de 32 CPUs, um nó MIP explorado e declarações de threads
32 no cabeçalho, 29 em barreira e 32 no término. O cgroup registrou
`memory.failcnt=0` nos três retornos. Entre h300 e h500, o objetivo
penalizado caiu R$ 10,192 bilhões (2,65%), enquanto o número de
variáveis e o tempo nativo cresceram 2,52 e 4,85 vezes. A raiz
ocupou 81,1% do tempo nativo observado em h500.

| Fase de h500 | Tempo de parede, s |
| --- | ---: |
| Carregamento | 6,18 |
| Derivação do caso | 12,24 |
| Preparação nativa | 13,28 |
| Construção | 806,36 |
| Otimização | 12.254,99 |
| Extração | 217,49 |
| Validação independente | 414,82 |
| Gravação | 289,75 |

Em h500, os marcos de 10%, 5% e 1% foram observados juntos no callback
a 10.675,64 s. O de 0,01% ocorreu a 12.209,61 s. O GRBLogTools
recuperou 245 linhas da raiz e quatro da busca. A série de recursos
tem 2.473 amostras e 100 eventos sem descartes. O maior intervalo
entre amostras na construção foi de 368,56 s. O pico integral do
cgroup vem do contador do kernel. O RSS por fase permanece amostrado.

A comparação h300–h500 descreve o envelope AMD observado. O h215
STO/P0/K4 permanece referência agrícola e tem registro computacional
próprio em Intel Xeon com 384 GiB. Os três retornos STO das populações
maiores demonstram atendimento ao critério P0 em K=4. A campanha
β/α e a comparação entre DET e STO têm cobertura cronológica em h215.

## Checklist de conclusão

- [x] S4a–S4c: coletar e validar h300, h400 e h500 STO/P0/K4.
- [ ] Fechar a proveniência da série. Conferir os dois SHA-256 locais
  de h300 e h400 com os comprovantes do NPAD registrados na coleta.
  Guardar os retornos v1 de batch e o STO/K2 OOM no histórico próprio.
- [ ] S5, síntese científica. Consolidar h215–h500 com custos, validação
  física, investimento instalado, fluxos e serviço. Reconciliar os
  destinos e armazéns antes de atualizar mapas. Consolidar a tabela
  computacional por fase, os quatro marcos de gap, Work, threads e
  memória por fonte. Registrar a cobertura de amostragem e a diferença
  Intel–AMD. Manter a interpretação de dominância nos menus observados
  de h215 com as ressalvas dos intervalos sobrepostos.
- [ ] S5, artigo e suplemento. Substituir as reservas de resultados por
  tabelas e figuras derivadas. Rever discussão, limitações e conclusões,
  preservando os 32.417 bytes protegidos da PR157. Atualizar o Apêndice G,
  conferir A–F e o Apêndice A integral, recompilar o artigo EN e o
  suplemento separado e preparar as fontes editáveis para coautoria.
- [ ] PR171. Corrigir a compatibilidade dos testes β/α com a fonte
  congelada dos pacotes históricos. As suítes `test` e `scalar-native`
  falham no head atual com 17 rejeições `Use the preserved v2 scientific source`.
  O reparo deve preservar hashes e resultados históricos.
- [ ] PR170. As cinco verificações aplicáveis estão verdes na consulta
  atual. Rever a dependência dos instrumentos da PR171 e validar o
  conjunto após integração técnica.
- [ ] PR169. Depois da redação final, atualizar o manifesto pendente de
  Pages que hoje acusa `Reviewed manuscript source drift`. Conferir CI,
  leitura científica dos coautores, pacote final e aprovação da integração.
- [ ] Encerrar o MVP acadêmico após arquivos verificados, interpretação
  revista e integração aprovada. Publicação e depósito têm decisões próprias.

Ordem fiscalizável de integração sugerida, mediante autorização:
PR171, PR170, PR169. Para o escopo acadêmico corrente, as execuções
STO de escala e as políticas em h215 dão cobertura para a síntese.
Contrastes β/α nas populações maiores, DET nessas escalas e ensaios
Intel–AMD pareados são extensões condicionadas a novas perguntas
ou a uma exigência científica dos coautores.

Os artefatos offline h500 estão em
`output/mvp3-h500-sto-k4-2316810-offline/`. Os dois retornos anteriores
e seus comprovantes locais estão descritos no
[registro h300–h400](20261206_sto_scale_v2_h300_h400_accepted.md).
