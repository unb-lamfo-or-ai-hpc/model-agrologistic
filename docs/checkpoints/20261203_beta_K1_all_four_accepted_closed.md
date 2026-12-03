# Janela β/K1 encerrada: quatro retornos aceitos — 03/12/2026

A retransmissão de STO/β95/2309974 foi concluída no mesmo caminho local pelo
pesquisador. O arquivo agora tem51.192.819bytes e reproduz o SHA informado:
`f56c8c422e58a176ace058325dace83d4c1415d76c881206dcb863b341fae19f`.
A extração do TGZ terminou sem erro. O registro anterior de arquivo truncado
permanece preservado como histórico; não houve novo job ou nova coleta.

## Resultados dos quatro casos em K1,α ausente

| Caso | Job | Menor serviço por produto/cenário | Serviço agregado | Gap percentual | Custo econômico(R$ bilhões) |
|---|---:|---:|---:|---:|---:|
| DET/β90 | 2309971 | 90% | 95,901504% | 0,0000834201% | 390,483608 |
| STO/β90 | 2309972 | 90% | 95,901504% | 0,0014171683% | 392,205292 |
| DET/β95 | 2309973 | 95% | 97,950752% | 0,0018830868% | 395,399734 |
| STO/β95 | 2309974 | 95% | 97,950752% | 0,0013425900% | 397,506696 |

Todos native OPTIMAL sob tolerâncias,com validação independente accepted,
zero falhas e vetores completos. Pisos β atendidos em cada produto/cenário;
milho100% e soja no piso solicitado. Atendimento agregado é medida diferente
do mínimo por produto/cenário. Mesma fonte6426d1b7,população215,baseline
cronológico v2 e parâmetros científicos originais,sem tuning.

No quarto caso,18linhas β verificadas e os quatro registros Slurm
COMPLETED/0:0,tempo1h00min04s,384G,root32CPUs/step64CPUs,r1i3n14,
MaxRSS52.384.576KiB=49,9578GiB. Objetivo penalizado
R$12.683.039.383.092,10;limite inferior R$12.682.869.101.877,44.

A revisão local reutilizou a validação concludente dos vetores originais e
conferiu fonte/caso/configuração/calendário,recibos,cobertura,linhas β,
probabilidades e contas. Não repetiu otimização,coorte nativa ou validação
vetorial integral. A cópia correta foi lida em streaming com memória limitada.

## Conclusão e custos de emergência

**K mínimo da grade1..6=1 para β90 e β95,tanto em DET quanto em STO,com
capacidades emergenciais permitidas. Encerrar as quatro buscas;sem K2/K3
para encontrar seus mínimos de atendimento.** P0 DET/STO Kref4 permanece
encerrado e preservado,com critério distinto de quatro componentes zero.

Quantidades de emergência dos vetores aceitos; STO em esperança com pesos1/9:

| Caso | Falta(t) | Excesso estático(t-período) | Recepção emergencial(t) | Expedição emergencial(t) |
|---|---:|---:|---:|---:|
| DET90 | 27.776.020,0000 | 101.215.052,6668 | 57.340.372,3621 | 25.509.259,7833 |
| STO90 | 27.776.020,0000 | 101.563.366,6428 | 67.429.492,7090 | 30.633.290,5051 |
| DET95 | 13.888.010,0000 | 147.369.326,2045 | 57.340.372,3620 | 25.165.106,5967 |
| STO95 | 13.888.010,0000 | 147.530.196,1520 | 67.429.947,5522 | 30.275.673,7900 |

O piso95 admite5% de falta por produto/cenário. Excesso estático é exposição
acumulada,não toneladas distintas ou capacidade instalada. A viabilidade K1
usa emergências e não demonstra suficiência da capacidade regular sem elas.

Elevar90para95 aumentou o custo econômico dos vetores em R$4,916126bilhões
no DET(+1,258984%) e R$5,301404bilhões no STO(+1,351691%). São diferenças
descritivas de componentes,não diferenças entre ótimos econômicos separados.
Os intervalos de qualidade do objetivo total penalizado não se sobrepõem:
o aumento do ótimo penalizado fica entre R$816,224866–816,459963bilhões no
DET e R$807,645267–807,983840bilhões no STO,sob os limites/tolerâncias nativos.
Não interpretar diferenças DET/STO como VSS/EVPI.

## Continuidade

Consolidar resultados existentes e integrar a implementação/evidências em
`develop` conforme revisão e autorização de merge próprias. Manter revisão
editorial EN e apresentação ES separadas,com os resultados efetivamente
validados. Não executar novos modelos apenas para preencher K maiores.
Um teste sem emergências seria uma pergunta nova,não autorizada por este retorno.

Pendência separada:antigo STO/P4/2309702 do corte α/K4 teve transferência
truncada na última análise; não confundir com o STO95/2309974 agora resolvido.
Nenhum novo retorno íntegro desse caso α foi confirmado nesta revisão.

Todos os quatro starts/coletas β consumidos; preservar originais,v1–v4,
ledgers P0 e PR167 já integrada. Sem ação NPAD,novo solver,CFL,commit/push,
CI ou merge durante esta análise do retorno. A integração e a atualização
editorial solicitadas posteriormente têm seus próprios registros.

Evidências:
`docs/evidence/mvp3_beta_K1_all_four_summary_20261203.json`,
`docs/evidence/mvp3_beta_P2_sto_K1_2309974_review_20261203.json` e
`docs/evidence/mvp3_beta_STO95_2309974_transfer_resolved_20261203.json`.
