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

## Retorno STO em02/12/2026 — P3 aceito; P4 aguarda arquivo íntegro

STO/P3=2309701 validado,serviço100% nos9cenários,α60% satisfeito;P5/P7
reutilizam o vetor. Recepção/expedição positivas são preservadas nas contas.
STO/P4=2309702 foi coletado,mas o TGZ local está truncado(SHA divergente,
EOF gzip). Regularizar transferência do arquivo existente,sem repetir job
ou collect. P6/P8 STO aguardam esse retorno. Não encerrar toda a janela ainda.
Ver `docs/checkpoints/20261202_sto_P3_accepted_P4_transfer_incomplete.md`.

## Atualização em02/12/2026 — DET P3/P4 aceitos

P3/2309699 e P4/2309700 validados,serviço100%;tetos soja60%/50% ativos,
com excesso estático penalizado. K4 fixo permanece. DET P5/P7 reutilizam P3;
P6/P8 reutilizam P4, pois falta doméstica zero prova β90/95. Sem novos solves
DET nesta janela. STO2309701/2309702 aguardam retorno científico.
Ver `docs/checkpoints/20261202_det_policy_P3_P4_accepted_beta_reuse.md`.
O plano de preparação abaixo é histórico onde esses retornos o superam.

# Planejamento vigente — 02/12/2026: etapa A encerrada; etapa B preparada

PR167 já integrada em develop no merge d0692bbc; não reabrir sua integração.
DET/STO encerraram em Kref4, com oito casos P0 válidos e uma tentativa OOM
preservada. Sem K5/K6. A próxima janela é de quatro casos α (DET/STO P3/P4)
em K4 fixo. P1/P2 reutilizam vetores P0 comprovadamente factíveis para β90/95;
perfis combinados aguardam a contabilidade dos resultados α.
Código/manual preparados, sem execução nova ou merge. Autorização própria
de CLI permanece. Uma PR enxuta posterior pode reunir entrada de políticas
e resultados; sem nova sprint operacional obrigatória.
Calendário e critérios: docs/mvp3_stageB_policy_continuation_20261202.md.
As propostas abaixo permanecem como histórico, sem reabrir pausas ou PR167.

# MVP3.0 — planejamento de sprints e PRs após S1-M

## Retomada da PR167 — 01/12/2026

Consolidar na própria PR167 o incremento S1-M/I/Q e os resultados públicos já
aceitos. A sequência de PRs dependentes proposta antes da revisão do contrato
fica substituída por este incremento único e revisável. Preservar os commits
anteriores, evidências e dados. Não repetir a coorte NPAD2303214 ou exigir
endurecimento operacional. Fazer os checks proporcionais da integração.

Próximo resultado científico pretendido: primeira janela P0/K1 em DET/STO,
com validação física/econômica existente; depois K2..6 somente nos modos ativos,
parando cada um no primeiro satisfatório validado. A execução continua sendo
uma decisão explícita posterior, por comandos humanos no NPAD. Preparação
operacional mínima e integração não exigem sprints/PRs próprias. Esta retomada
não executa h215 nem autoriza merge.

## Mandato vigente: MVP acadêmico e pausa mantida — 30/11/2026

O [contrato acadêmico](mvp3_academic_working_contract_20261130.md) substitui as
portas operacionais excessivas das versões abaixo. S1-Q permanece aceita;
não reabrir sua qualificação sem efeito material sobre resultados. S1-O deixa
de ser sprint/PR obrigatória: absorver a preparação mínima nos experimentos.
Afinidade, telemetria detalhada e pico exato de memória não bloqueiam resultados
matemáticos/econômicos; são necessários somente para conclusões que deles dependam.

Na retomada, usar a implementação e os controles disponíveis para o menor
incremento revisável e os experimentos científicos autorizados, com validação
dos resultados e verificações direcionadas. Não há obrigação de criar uma PR
por camada de controle ou concluir endurecimento operacional antes de avançar.
A organização de PRs será revista então; PR167 e a minuta atual ficam intactas.
CI exigida pelo repositório e autorização própria de merge seguem na integração.

K=1,2,3,4,5,6 e parada por modo no primeiro satisfatório validado permanecem.
Pausa vigente: nenhuma PR, implementação, execução ou nova campanha avança
agora. Este é o único ajuste de planejamento desta entrega; as datas de
retomada e os comandos científicos serão definidos após retorno explícito.

## Histórico: pausa após aceite público da S1-Q — 30/11/2026

O job NPAD 2303214 encerrou com 16 controles nativos ótimos e 16 controles sem
solver aceitos, todos revalidados localmente. O ZIP original, seus 122 hashes
e os 60 arquivos de runtime foram conferidos. Root/batch/extern/step0 encerraram
COMPLETED/0:0; alocação real de um nó e quatro CPUs. A máscara de binding0x10
tem um bit; afinidade efetiva e telemetria de memória seguem como portas S1-O.
Leia o [encerramento e plano](mvp3_s1q_npad_2303214_closeout_20261130.md).

**Pausa solicitada: retomar somente após retorno explícito do pesquisador.**
PR167 permanece aberta em Draft, head/base preservados. Recomenda-se mantê-la
como fundação e preparar, na retomada, uma PR dependente S1-I/Q com código e
evidência já qualificados por bytes. A [minuta](mvp3_s1iq_pr_draft_20261130.md)
está local; não há nova PR publicada ou número reservado. Nenhum commit/push,
CI remoto, alteração de PR ou merge foi feito nesta entrega.

Ordem na retomada: separar o diff e revisar/publicar os incrementos; fechar CI
do head e aprovações próprias de integração; preparar S1-O (recursos, licença,
afinidade, memória e claims novos); somente depois avaliar autorização de S2-A.
K permanece 1,2,3,4,5,6, apenas para modos ativos, parando cada um no primeiro
retorno satisfatório validado. Não há K_ref real ou h215 executado. O catálogo
antigo de 24 casos é histórico. Calendário e reunião serão revistos na retomada;
nenhuma execução, apresentação ou manuscrito avança durante a pausa.

## Historical local S1-Q return update — 30 November 2026

The Windows public observation is accepted by a separate read-only audit:
16 native optima and 16 guard controls. Preserve the original consumed/rejected
terminal; its collector failed on JSON tuple/list comparison, now corrected.
No local rerun or new local environment is needed. The 44 targeted regression
tests passed without solver imports/execution. Earlier test reports are preserved.

Next gate: fresh metadata from the historically existing NPAD venv313_g14,
current scheduler eligibility and one separately reviewed, human-executed public
compute job. See [the protocol](mvp3_s1q_local_return_npad_20261130.md).
The source-only bundle is prepared; no NPAD action has been performed.
S1-Q target qualification remains pending. Proceed to S1-O only after its
actual accepted target receipts; no h215 or scientific K sequence is admitted.
Keep PR167 open Draft as the foundation and preserve every original/v1–v4 file.

## Historical 28 November planning baseline

Data: 28/11/2026. Documento local de planejamento, sem criação/atualização remota
de PR, implementação ou autorização de execução.

Contrato: [S1-M](mvp3_s1m_specification_20261128.md).
Evidência: [auditoria somente de leitura](evidence/mvp3_s1m_data_audit_20261128.json).
O plano EN Rev4 e o catálogo anterior de 24 casos continuam preservados como
versões históricas; seu consumidor atual não foi modificado nesta etapa.

## Sequência e dependências

| Etapa | Entrega / escopo de PR proposto | Condição de passagem |
| --- | --- | --- |
| S1-M | Especificação documental E1–E10, evidência e protocolo finito | Pacote concluído para revisão; sem qualificação numérica implícita |
| S1-I | PR própria: dados/configuração, qH, reforços, custos, exportação e validador | Revisão do contrato e autorização de implementação; não separar migração e leitor de modo incompatível |
| S1-Q | Controles públicos e evidência da fonte alterada | Vetores, parâmetros, tolerâncias, física, custos, ciclos e parada qualificados; execução nativa exige autorização própria |
| S1-O | Preparação de fonte, manifestos, licença, recursos e estados da campanha finita | Qualificação do ambiente-alvo e plano concreto; sem iniciar campanha |
| S2-A | K=1..6, P0, somente modos ativos | Autorização de execução por janela; decisões e recibos, sem repetir inícios |
| S2-B | P1–P8 na referência selecionada, P0 reutilizado | Aceite do relatório A e disposição das comparações; nenhuma execução automática |
| S2-R / S3 | Estabilidade e A1–A5 complementares | Pergunta científica demonstrada e orçamento próprio |
| S4 | h300→h400→h500, alternativas selecionadas | Fonte/dados/recursos e interpretação admitidos por população |
| S5 | Relatório consolidado e trabalho científico posterior | Evidência, limitações e revisão dos autores |

PR167 e seu runtime qualificado permanecem preservados. A base das novas PRs
depende da decisão própria sobre sua integração; não se presume merge. Não há
PR168 ou outro número reservado. Nenhum commit/push/merge é parte desta entrega.

## Prioridade da S1-I

1. Identificar nova formulação e contratos derivados sem sobrescrever v2.
2. Implementar qH e quatro custos, probabilidades e dias uma única vez.
3. Habilitar reforços somente após revalidar as hipóteses de dominância e os
   limites de disponibilidade; manter o denominador em K=1 para preservar
   inclusão dos conjuntos quando K sobe.
4. Cobrir todos os vetores e reconstruir física/custos independentemente;
   separar capacidade física de qK e de granelização.
5. Especificar e testar, sem execução científica, o controle de modos ativos,
   parada no primeiro satisfatório e consumo único de cada caso.
6. Preparar qualificação pública e telemetria de construção, exportação e validação.

Nenhum modelo deve contar y=1,k=0 como instalação física; uma incumbente com
atividade material sem capacidade física resolvida não pode alimentar serviço,
fronteira ou seleção de K_ref como plano aceito.

## Campanha mínima e teto de recursos

A0 é o par K=1 da própria formulação nova. Após cada retorno validado, um modo
satisfatório sai do conjunto ativo. Não executar K superior desse modo para
completar tabelas, parear referências ou refinar o limiar. O outro modo pode
seguir sua sequência finita. Sem sucesso até 6, fechar e diagnosticar.

Referências iguais permitem comparação em K comum. Referências diferentes
permanecem diferentes; nenhuma equivalência é inferida e uma busca extra por
nível comum não faz parte deste protocolo. Políticas em referências próprias
requerem interpretação explícita e disposição antes de executar B.

| Bloco | Número de casos | Teto nativo | Teto alocado |
| --- | ---: | ---: | ---: |
| Primeira janela: K=1 DET/STO | 2 | 16 h | 24 h |
| Cada nível seguinte | 0–2 | 0–16 h | 0–24 h |
| Toda investigação A | 2–12 | 16–96 h | 24–144 h |
| B por modo admitido | 8 | 64 h | 96 h |
| A+B, dois modos | até 28 | até 224 h | até 336 h |

Envelope mantido para planejamento: 192 GiB, TimeLimit=28.800 s e alocação de
43.200 s por caso; CPU/afinidade e capacidade de licença ainda devem ser
verificadas no ambiente-alvo. Não há concorrência, repetição fixa ou novo seed
autorizados. Os marcos de gap não multiplicam os casos. Tempo real pode ser menor;
fila, revisão e coleta são adicionais. Sem K_ref, B fica fora da campanha.

## Cronograma e escopo editorial

O calendário é dirigido pelas condições de passagem, não por 24 semanas fixas.
O marco administrativo de março/2027 orienta a priorização de evidência h215 e
relatório consolidado; não representa compromisso de conclusão de todo up-scale
ou submissão. A reunião prevista para aproximadamente dez dias permanece uma
janela de revisão, sem iniciar atualização da apresentação. Manuscrito, PDFs e
apresentação não integram a S1-M.

## Conferência final para o próximo mandato

- Preservar a diferença entre especificação concluída e formulação qualificada.
- Revalidar todas as premissas antes de usar reforços por dominância.
- Não admitir novas execuções com o catálogo antigo ou com a licença somente
  inferida da qualificação minúscula v4.
- Preservar originais e nulls, sem retries automáticos ou reutilização de claims.
- Manter aprovações de implementação, execução, merge e publicação separadas.
