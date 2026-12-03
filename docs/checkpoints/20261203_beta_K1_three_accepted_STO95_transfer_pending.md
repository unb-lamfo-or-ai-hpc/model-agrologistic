# Retomada — três casos β/K1 aceitos; STO95 aguarda arquivo íntegro — 03/12/2026

O pesquisador retomou explicitamente com autonomia e forneceu os quatro TGZ
coletados. A pausa anterior está encerrada como estado de trabalho; seu
checkpoint e todos os originais permanecem históricos. Nenhum novo modelo,
job,coleta NPAD,teste nativo ou merge foi executado pelo agente.

## Resultados localmente aceitos

| Caso | Job | Menor serviço por produto/cenário | Serviço agregado | Gap percentual | Custo econômico sem penalidades |
|---|---:|---:|---:|---:|---:|
| DET/β90/K1 | 2309971 | 90% | 95,901504% | 0,0000834201% | R$390.483.607.919,06 |
| STO/β90/K1 | 2309972 | 90% | 95,901504% | 0,0014171683% | R$392.205.291.817,10 |
| DET/β95/K1 | 2309973 | 95% sob tolerâncias | 97,950752% | 0,0018830868% | R$395.399.733.985,60 |

Todos native OPTIMAL sob tolerâncias,com validação independente accepted e
zero falhas;α ausente,K1,população215,mesma fonte6426d1b7 e mesmos dados
cronológicos v2. Os SHA fornecidos conferem integralmente. Accounting original
root/batch/extern/step COMPLETED/0:0. Tempos Slurm5min04s,59min32s e5min11s;
MaxRSS step6,505GiB,50,469GiB e6,507GiB,respectivamente. Sem comparação
causal de desempenho entre nós ou DET/STO.

A revisão reutilizou a validação independente original dos vetores completos,
conferiu fonte/caso/calendário/configuração,linhas β,recibos e aritmética.
O caso,removendo apenas o perfil β,se reproduz pelo hash como o caso P0/K1
já aceito. As somas por produto reconciliam os totais por cenário. Não houve
repetição de validação vetorial integral ou qualificação pública. Arquivos
grandes foram lidos com memória limitada,sem carregar todos os vetores em RAM.

Milho recebe100% nos três retornos;soja fica no piso90/95. No STO/β90 o
piso é cumprido em cada um dos nove cenários,não apenas em esperança.
Custos econômicos descrevem os vetores aceitos. Os gaps certificam o objetivo
total penalizado,não um ótimo ou erro relativo da componente econômica isolada.

## Capacidade emergencial e interpretação científica

| Caso | Falta doméstica(t) | Excesso estático(t-período) | Emergência recepção(t) | Emergência expedição(t) |
|---|---:|---:|---:|---:|
| DET/β90 | 27.776.020,0000 | 101.215.052,6668 | 57.340.372,3621 | 25.509.259,7833 |
| STO/β90,esperança | 27.776.020,0000 | 101.563.366,6428 | 67.429.492,7090 | 30.633.290,5051 |
| DET/β95 | 13.888.010,0000 | 147.369.326,2045 | 57.340.372,3620 | 25.165.106,5967 |

O piso permite falta de até10% ou5% por produto/cenário. Portanto falta
positiva é compatível com a política. Excesso estático mede exposição
acumulada em tonelada-período,não capacidade instalada ou toneladas distintas.
No STO as quantidades acima são ponderadas por probabilidades1/9.

Objetivos penalizados:DET90 R$11.173.236.224.465,05;STO90
R$11.875.223.835.376,91;DET95 R$11.989.686.866.330,24. Separar essas
penalidades convencionais dos custos econômicos observados; o uso elevado
de emergências explica a viabilidade na formulação atual.

**Mínimo K da grade1..6 comprovado:1 para DET90,STO90 e DET95.**
Não executar K2/K3 para buscar o mínimo desses três alvos. O retorno P0
abaixo de β em K1 expressava a solução escolhida por custo e penalidades,
não uma prova de inviabilidade. A hipótese de impossibilidade de β90/K1
não se confirmou na formulação com capacidades emergenciais permitidas.
Isso não prova que a capacidade regular K1 suporte o serviço sem emergências.

P0 DET/STO Kref4 permanece encerrado,pois selecionou o corte com as quatro
componentes zero. Kβ=1 e Kref=4 respondem a perguntas diferentes. Não abrir
K5/K6 nem alterar emergências,penalidades,unidades ou dados para forçar outra
conclusão. Um eventual experimento sem emergências exige definição científica
e autorização própria; nenhum foi preparado ou executado nesta entrega.

## STO/β95/K1 — job2309974: transferência local truncada

Arquivo:`mvp3-P2-sto-K1-beta-v2-terminal-2309974.tgz`.
Tamanho local33.554.432bytes(32MiB),inalterado nas duas leituras.

- SHA esperado informado pelo pesquisador:
  `f56c8c422e58a176ace058325dace83d4c1415d76c881206dcb863b341fae19f`.
- SHA local,confirmado:
  `41bad35c7bb4fd3bd33783d9a2b6cdc03253162210aa37f3284d0b7fdab6b8bd`.
- Leitura gzip:`EOFError`,após2.302.672.896bytes descomprimidos.

Não classificar status nativo,gap,serviço,tempo ou viabilidade desse quarto
caso. O problema comprovado é do arquivo local,não de execução do solver.
A coleta terminal foi reportada; o accounting completo ainda não foi recebido
em arquivo íntegro. Não inferir o resultado a partir dos outros três.

Preservar a cópia atual e baixar novamente pelo MobaXterm o **mesmo TGZ já
coletado**,para nova subpasta/nome local,por exemplo `retransfer-2309974`.
Caminho remoto:
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-P2-sto-K1-beta-v2-terminal-2309974.tgz`.
Informar o novo caminho local quando a transferência terminar. Não repetir
submit,lançador,collect ou solver. Só aceitar o novo arquivo após reproduzir
o SHA esperado; nova tentativa de transferência não é novo experimento.

## Continuidade

1. Completar a recepção e análise do STO95/K1; decidir somente então o que
   falta para encerrar a janela. Os três mínimos comprovados já estão parados.
2. Consolidar a tabela de custo/atendimento/emergências com P0/K1–K4 e os
   cortes α/K4. Não converter diferenças de objetivo DET/STO em VSS/EVPI.
3. Preservar a pendência anterior STO/P4/2309702: na última análise seu arquivo
   local também estava truncado. Não foi recebida nova confirmação íntegra
   dessa cópia; resolver por retransmissão do mesmo TGZ,sem repetir o job.

PR167 continua integrada em develop; nenhum novo merge ou PR publicado.
Todos os quatro inícios e coletas β estão consumidos,originais v1–v4 e
ledgers P0 intactos. Sem consulta/alteração de fila ou controlador CFL.
O estado de trabalho é retomado,com a análise do quarto arquivo pendente
de transferência; não há monitoramento ou nova execução automática.

Evidências individuais:
`docs/evidence/mvp3_beta_P1_det_K1_2309971_review_20261203.json`,
`docs/evidence/mvp3_beta_P1_sto_K1_2309972_review_20261203.json`,
`docs/evidence/mvp3_beta_P2_det_K1_2309973_review_20261203.json`.
Resumo:`docs/evidence/mvp3_beta_K1_partial_summary_20261203.json`.
