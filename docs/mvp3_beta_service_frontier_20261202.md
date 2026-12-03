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

## Última decisão em02/12/2026 — quatro casos K1 antes da pausa

Autor explicitamente escolheu quatro solves independentes,DET90,STO90,
DET95,STO95,todos K1/α ausente,sequenciais; avanço decidido após retornos.
v2 pronto,nenhum ID β informado. Não executar v1 ou pré-enfileirar K2.
Após entrega,pausa >12h,sem monitoramento/merge. Ver
`docs/checkpoints/20261202_pause_beta_four_K1_manual_ready.md` e
`docs/mvp3_beta_four_K1_manual_20261202.md`.

# β e capacidade em K menores — análise dos vetores existentes — 02/12/2026

O pesquisador perguntou se β90/95 deve ser investigado em K3 ou menor e qual
é o menor K capaz de atender90% da demanda. Esta análise usa somente resultados
originais P0 e não autoriza nem executa nova otimização. A dispensa de novos
solves β em K4 é válida para aquele corte, mas não resolve esta pergunta.

## Critério atual e evidência já disponível

β é piso de atendimento no horizonte por produto e, no STO, em cada cenário.
Não basta verificar atendimento agregado entre produtos ou em esperança.
Foram agregados os registros originais de falta dos seis casos P0/K1–K3,
com conferência dos SHA, não negatividade, índices distintos e reconciliação
das somas com os certificados de validação já aceitos. Não houve nova
validação vetorial integral, alteração de entradas ou uso de solver.

| K | Menor atendimento por produto DET | Menor atendimento por produto/cenário STO | Testemunho atual de β90/95 |
|---|---:|---:|---|
| 1 | 77,522792% | 74,500221% | nenhum dos dois pisos |
| 2 | 89,473742% | 86,444394% | nenhum dos dois pisos |
| 3 | 100% | 99,376416% | ambos os pisos, nos dois modos |

O produto crítico em K1/K2 é soja. No STO, o recorte crítico é oferta baixa
e demanda alta, também em K3. No DET/K2 faltam29.237.756,0679t de soja,
enquanto β90 permite até27.776.020t; o vetor atual excede esse limite em
1.461.736,0679t. A média entre milho e soja esconde essa insuficiência.

Se a pergunta for apenas90% do volume doméstico agregado, o P0/DET/K1 já
atinge90,787724%. P0/STO/K1 atinge91,310781% na razão entre serviço esperado
e demanda esperada, mas o pior cenário agregado fica em89,548924%. Esses
indicadores não equivalem à política β vigente.

**K3 é o menor K já demonstrado pelos vetores P0 para β90 e β95 por produto/
cenário.** Os vetores K3 podem ser reutilizados como testemunhos dos perfis
P1/P2 naquele K, com a mesma lógica de origem/limite transferido e sem
fabricar solve nativo. Isso não se estende automaticamente aos perfis α ou
combinados em K3, cujas linhas adicionais não foram verificadas nesse corte.

## Menor observado versus menor viável

Os P0 minimizam custo mais penalidades; não maximizam o atendimento nem
impõem β90/95. Um ótimo P0 com atendimento abaixo do piso não prova que esse
piso seja inviável naquele K. A restrição β pode provocar outra alocação,
com maior custo e maior uso de capacidade emergencial. Portanto ainda não
há prova de que o mínimo viável seja3; o mínimo na grade permitida1..6 está
entre1e3 para ambos os pisos e modos, com os testemunhos atuais.

Kref=4 da etapa A significa primeiro resultado P0 observado com as quatro
componentes zero dentro da tolerância. Kβ é outra pergunta, de atendimento.
O modelo permite capacidade emergencial penalizada; admitir seu uso ou exigir
emergências nulas muda o significado da capacidade necessária. Registrar
emergências e custos junto com qualquer Kβ, sem confundi-lo com Kref.

## Investigação auxiliar proposta, ainda não executada

Manter a janela α em K4 e seus jobs/retornos intactos. Para obter o mínimo
viável com β explícito e α ausente, preparar uma busca auxiliar separada:

1. Começar por K1, por modo, impondo β90 e mantendo dados, custos e validação.
2. Se houver vetor aceito que cumpra todas as linhas β, K1 é o mínimo da
   grade1..6 para esse objetivo; parar. Observar também o piso95 nesse vetor.
3. Só declarar K1 insuficiente com evidência concludente de inviabilidade da
   política, não pelo retorno P0, timeout, OOM ou ausência de incumbente.
   Caso necessário, testar K2; K3 já fornece testemunho validado reutilizável.
4. Para β95, usar o mínimo β90 como limite inferior de K na mesma formulação
   e verificar o piso mais forte. Vetor viável para95 também prova90, mas não
   certifica por si só o ótimo de custo do perfil90.

Não exigir quatro penalidades zero para aceitar um teste que pergunta apenas
atendimento com emergências permitidas. Se o objetivo científico for atender
90/95 sem emergências, definir essa condição explicitamente em um experimento
auxiliar próprio; não alterar silenciosamente os resultados ou a referência.

O worker entregue para políticas é fixo em K4. Ele não admite esta busca sem
uma entrada auxiliar explícita, novas saídas e autorização própria de execução
científica CLI. Não reabrir/editar ledgers P0 nem reutilizar inícios consumidos.
Sem nova implementação, execução NPAD ou merge nesta análise.

Evidência: `docs/evidence/mvp3_beta_by_K_existing_vectors_20261202.json`.
