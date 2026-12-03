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

## Pergunta adicional em02/12/2026 — β em K menores

Os vetores P0 mostram β90/95 por produto/cenário a partir de K3 nos dois
modos. K1/K2 ficam abaixo; isso não prova inviabilidade com β explícito.
Investigar Kβ é uma extensão separada da referência sem penalidades Kref4.
A janela α permanece intacta; nenhuma execução nova foi autorizada.
Ver `mvp3_beta_service_frontier_20261202.md` e sua evidência vetorial.

## Atualização em02/12/2026 — DET P3/P4 aceitos

P3/2309699 e P4/2309700 validados,serviço100%;tetos soja60%/50% ativos,
com excesso estático penalizado. K4 fixo permanece. DET P5/P7 reutilizam P3;
P6/P8 reutilizam P4, pois falta doméstica zero prova β90/95. Sem novos solves
DET nesta janela. STO2309701/2309702 aguardam retorno científico.
Ver `docs/checkpoints/20261202_det_policy_P3_P4_accepted_beta_reuse.md`.
O plano de preparação abaixo é histórico onde esses retornos o superam.

# MVP3 — etapa B após fechamento das referências — 02/12/2026

S1-M/I/Q aceitas e PR167 já integrada em develop. S2-A está concluída:
DET/P0/K4 e STO/P0/K4 satisfatórios, sem K5/K6. Trabalhar agora em **K=4
fixo por modo**, mantendo a mesma fonte, calendário, oferta/demanda, custos,
unidades, cenários e limites nativos. Preparação mínima de entrada CLI não
constitui nova sprint de infraestrutura nem exige nova coorte pública.

## Desenho e reaproveitamento

β impõe piso de atendimento no horizonte **por produto e cenário**;α impõe
teto da exportação sobre a oferta no mesmo recorte. Não são metas por
cliente/período, probabilidades ou médias entre cenários. P0 não impõe piso
β nem teto α adicional. As duas políticas permanecem restrições rígidas.

| Perfil | β | α | Ação atual por modo |
|---|---:|---:|---|
| P0 | — | — | referência original K4, já aceita |
| P1 | 0,90 | — | vetor P0 satisfaz as novas linhas; reutilizar |
| P2 | 0,95 | — | vetor P0 satisfaz as novas linhas; reutilizar |
| P3 | — | 0,60 | nova otimização proposta |
| P4 | — | 0,50 | nova otimização proposta |
| P5 | 0,90 | 0,60 | verificar vetor P3 antes de novo solve |
| P6 | 0,90 | 0,50 | verificar vetor P4 antes de novo solve |
| P7 | 0,95 | 0,60 | verificar vetor P3 antes de novo solve |
| P8 | 0,95 | 0,50 | verificar vetor P4 antes de novo solve |

A contabilidade dos fluxos originais mostra100% de atendimento em todas as
20linhas produto/cenário. α60% é excedido em1linha DET e6STO;α50% em1DET
e9STO. Todas são soja; milho fica abaixo dos tetos. O máximo é63,2041% no
DET e69,6034% no STO. Isto caracteriza os contrastes relevantes sem nova
sondagem de licença ou ensaio nativo.

Reutilizar um vetor preserva investimentos, fluxos, estoques, objetivo e
evidência original; acrescenta apenas a checagem das novas linhas. Identificar
o método como **reutilização de vetor validado**, com job original e sem
tempo/status nativo inventados. A diferença de objetivo dos vetores
reutilizados é zero por construção; não constitui estimativa exata do
efeito de β em todos os ótimos possíveis.

Se F_novo está contido em F_P0, a função objetivo não mudou e x_P0 é
factível para as novas linhas, então L_P0 <= z*_novo <= f(x_P0). Logo o
limite inferior original e o vetor reutilizado preservam um certificado de
intervalo com o gap original (DET0,00421573%;STO0,00372312%), sob as mesmas
tolerâncias. Registrar a origem desse limite como **transferido por inclusão
de conjuntos factíveis**, nunca como limite produzido por um solve P1/P2.
Não afirmar ótimo exato nem certificação nativa nova. O mesmo argumento só
pode ser aplicado aos combinados depois de verificar o vetor P3/P4 completo
e suas novas linhas β, sem alterações de parâmetros/objetivo.

## Primeira janela proposta

Quatro execuções distintas: DET/P3,DET/P4,STO/P3,STO/P4. Até quatro jobs Agro
nesta janela, dentro do teto de cinco Agro/dez totais compartilhados com
CFL; consulta global humana imediatamente antes de cada submissão não reserva
capacidade. Não alterar o controlador CFL nem presumir disponibilidade de
sessões por um snapshot. O bloqueio antigo de duas sessões foi revogado.

DET: intel-256/192GiB. STO: intel-512/384GiB. Ambos32CPUs,1nó/1tarefa,
8h de solver/12h Slurm; perfil automático original Threads=0/Method=-1,
sem tuning, seed/MIPGap/tolerâncias nativas não alterados. Manter384GiB
STO apesar da memória menor em K4, pois a política pode mudar a dificuldade.

Cada saída usa nova pasta e novo recibo. O worker lê o ledger P0/K4 como
referência imutável e **não chama record_result** nem reabre a busca K.
Mesma validação física/econômica/política já existente no núcleo científico.
Sem solução utilizável ou com censura, preservar status/limite/gap e nulos;
não inferir inviabilidade por timeout/OOM nem fabricar resultados.
Erro Gurobi admite preparo de tentativa manual nova preservando a anterior,
conforme contrato; não há retry/requeue automático.

Execução permanece sob autorização própria e comando manual do pesquisador.
Nenhum modelo desta janela foi executado pelo agente. Merge fora do escopo.

## Calendário até a reunião de14/12/2026

- **02–04/12:** executar manualmente a primeira janela autorizada e analisar
  retornos, conforme fila/recursos; são datas de planejamento, não promessa
  de conclusão do NPAD.
- **04–08/12:** verificar β nos vetores α aceitos; executar somente combinados
  ainda necessários, com autorização própria. Separar custo econômico das
  quatro penalidades e registrar atendimento, exportação, estoques e investimentos.
- **09–11/12:** consolidar tabelas/figuras e atualizar a apresentação em
  español ES. Comparar DET/STO com escopo correto; VSS/EVPI exige experimentos
  específicos e não é obtido pela simples diferença dos objetivos atuais.
- **12–13/12:** revisão científica dos resultados disponíveis; congelar o
  corte e declarar honestamente pendências/censuras para14/12.

Integrar posteriormente uma PR enxuta com a entrada de políticas, evidências
e síntese de resultados quando estiverem prontos. Não abrir nova sequência de
PRs por camada operacional. Nenhuma PR nova foi publicada, nenhum merge feito.
