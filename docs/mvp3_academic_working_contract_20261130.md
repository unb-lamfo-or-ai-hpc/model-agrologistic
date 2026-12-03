# MVP3.0 — contrato de trabalho para um MVP acadêmico

Mandato vigente: 30/11/2026. O pesquisador definiu que o MVP3 é um protótipo
de pesquisa, sem implantação ou operação real prevista. O trabalho deve
priorizar resultados científicos robustos e avanço da investigação. Este
contrato substitui as exigências operacionais excessivas do planejamento
anterior, inclusive as portas gerais de S1-O e de requalificação integral.
Os registros anteriores permanecem evidência histórica.

## 1. Critério de conclusão

Uma etapa está suficientemente concluída quando responde à pergunta proposta,
possui evidência verificável proporcional à conclusão e explicita as limitações
relevantes. Não é necessário torná-la um sistema de produção. Uma verificação
adicional deve identificar o erro científico que pode detectar, a decisão que
depende dela ou a falha concreta que precisa resolver. Sem essa finalidade,
não é uma etapa obrigatória nem motivo para adiar o próximo experimento.

## 2. Núcleo obrigatório de robustez científica

- **Formulação e dados:** coerência entre equações, implementação, unidades,
  períodos, probabilidades e parâmetros. Preservar β/α/K e a aplicação única
  dos fatores, os quatro componentes de penalidade/custo e as hipóteses dos
  reforços. Recepção/expedição exigem instalação existente ou candidato aberto
  com capacidade estática física, segundo a S1-M. Não alterar tolerâncias ou
  hipóteses para obter aceitação de resultados.
- **Validação de cada resultado utilizado:** reconstruir a partir das decisões
  exportadas os balanços, capacidades, ativação, atendimento, custos e objetivo,
  com as tolerâncias já definidas. Usar o validador existente; uma validação
  conclusiva por resultado basta, sem várias camadas equivalentes de replay.
  Verificar faltas/duplicações nos vetores e penalidades por componente/cenário.
- **Interpretação correta:** distinguir ótimo sob tolerâncias, incumbente com
  gap, infeasibilidade comprovada, limite de tempo e falha de execução. Preservar
  nulls e censura; não tratar ausência de solução como inviabilidade. Aceite de
  um controle de penalidade positiva não significa satisfação do caso real.
- **Rastreabilidade suficiente:** guardar a versão ou snapshot de código,
  identificação dos dados, configuração, log, status/gap, decisões relevantes
  e relatório de validação do experimento. Preservar originais e resultados
  anteriores. Reutilizar identificações e verificações já concluídas enquanto
  os arquivos correspondentes não mudarem; não repetir inventários completos
  ou hashes de todo o projeto em cada consulta ou etapa documental.
- **Comparações defensáveis:** manter bases de comparação e escopos claros;
  avaliar sensibilidades/estabilidade quando necessárias à pergunta científica,
  sem impor replicações, seeds, solvers ou campanhas extras automaticamente.
  Limitações de procedência/cobertura dos dados devem ser declaradas sem exigir
  certificação de fontes externas como condição universal para pesquisar.

## 3. Verificação proporcional e reaproveitamento

A qualificação pública S1-Q do job 2303214 permanece aceita: 16 modelos nativos
e 16 controles sem solver. Seu aceite não será reaberto por mudança documental,
organização de PR ou refinamento operacional sem efeito nos resultados.
Ela valida o comportamento coberto pelos controles, sem substituir a validação
dos resultados científicos reais.

Mudanças que afetem formulação, construção do modelo, dados, extração, validador
ou critérios de aceitação exigem verificação direcionada ao efeito da mudança.
Uma nova execução pública só será necessária se houver uma incerteza relevante
que a análise ou os controles locais não resolvam. Não exigir automaticamente
reexecução de toda a coorte, nova auditoria completa ou múltiplas qualificações
do ambiente por qualquer alteração de bytes. Alterações de lançamento só exigem
verificação adicional quando puderem mudar o caso executado, seus parâmetros,
seu resultado ou a evidência usada.

Não construir novas camadas de admissão, wrappers, mecanismos de retry,
orquestração ou certificação para reproduzir controles existentes. Usar os
scripts e ambientes disponíveis e corrigir apenas necessidades concretas.
Os mecanismos existentes não serão removidos nem modificados durante a pausa.

## 4. Preparação operacional mínima

A antiga S1-O deixa de ser uma sprint/PR obrigatória de endurecimento
operacional. Seu conteúdo necessário é absorvido pela preparação simples de
cada experimento: entrada/código/configuração corretos, ambiente e licença
utilizáveis, recursos e limites adequados, comando humano e preservação da saída.
Uma falha concreta é diagnosticada de forma localizada, sem transformar o
diagnóstico numa campanha independente de qualificação.

Não são portas gerais: certificação de implantação, disponibilidade contínua,
recuperação automática, auditoria binária reiterada, pico exato de memória ou
prova de utilização dos quatro CPUs. No job 2303214, a máscara0x10 e as leituras
MaxRSS são ressalvas registradas, não impedimentos para analisar futuros
resultados matemáticos/econômicos. Se uma conclusão depender de desempenho,
paralelismo ou memória, medir o necessário para sustentá-la; quando a medida
não bastar, limitar essa conclusão sem bloquear as demais.

## 5. Continuidade, PRs e autorizações

Na retomada, priorizar o menor incremento revisável que permita os experimentos
da pesquisa. Reutilizar a S1-M/I/Q já realizada; não reconstruir a infraestrutura.
PR167 permanece preservada como fundação, sem necessidade de encerrá-la agora.
Não criar obrigatoriamente uma PR por cada camada de controle. A organização
da integração será revista na retomada, sem avançar a minuta/PR nesta pausa.

Checks existentes exigidos pelo repositório e aprovação de merge continuam
valendo quando houver integração. CI remoto e publicação de PR não passam a
ser condições científicas extras para analisar evidência ou preparar um
experimento autorizado; não relaxar proteções do repositório para integrar.

O protocolo científico permanece K=1,2,3,4,5,6, apenas para modos ativos, com
parada de cada modo no primeiro resultado satisfatório validado. P1–P8 seguem
condicionados às referências e à pergunta científica. Não criar execuções para
completar tabelas ou satisfazer simetria administrativa entre DET e STO.

Esta revisão não autoriza novas execuções. NPAD continua humano; comandos são
preparados quando solicitados e experimentos/recursos permanecem no escopo
autorizado. Cada merge exige aprovação explícita. Não reiniciar claims ou jobs
consumidos nem repetir uma tentativa ambígua automaticamente. As restrições
atuais sobre h215 e demais execuções permanecem até um novo mandato.

## 6. Retomada em 01/12/2026

O pesquisador retomou explicitamente a PR167 com máxima autonomia. Consolidar
o incremento S1-M/I/Q já qualificado na própria PR, preservando os commits e
evidências anteriores, sem exigir PR ou sprint operacional adicional. Revisão,
checks proporcionais e publicação dos commits na PR estão no escopo retomado.
As regras científicas acima permanecem. Não repetir a coorte NPAD aceita nem
iniciar campanha científica por esta retomada da PR. NPAD continua humano e
cada merge exige autorização própria. A pausa de 30/11 permanece registrada
como histórico, substituída por este mandato de 01/12.

## 7. PR167 integrada e execução manual sob controle do pesquisador

O head8c75081 da PR167 foi explicitamente autorizado e integrado em develop
no commitd0692bbc. O pesquisador solicitou o código pronto para sua própria
execução manual. Preparar a entrada de caso único e os comandos, sem pedir
novamente aprovação da CLI que ele controla. O agente não executa modelos
ou ações no NPAD; outros merges continuam exigindo autorização própria.
O pacote de caso único e a receita estão em
[execução manual](mvp3_single_case_manual_20261201.md).

## 8. Orçamento de jobs compartilhado com CFL — 01/12/2026

O pesquisador determina repartir o teto de 10 jobs entre model-agrologistic
e cfl-gurobi-gnn, para o mesmo usuário vrrcelestino. Adotar no planejamento
até 10 jobs não terminais no total, incluindo pendentes e retidos, sem
multiplicar o limite por projeto/partição. A QOS reporta MaxJobsPU=10 e
MaxSubmitPU=100; o teto de fila 10 é a regra conservadora de trabalho.

Divisão inicial escolhida para a fase atual: 2 slots Agrologistic e 8 CFL,
pois Agrologistic avança um K por modo. Comunicar o mesmo orçamento no outro
projeto antes de presumir reserva efetiva; não foi alterado seu controlador.
Redistribuição depende do alinhamento do planejamento comum, preservando
jobs/claims e o total <=10. Consultar a fila global antes de novas submissões;
uma consulta não reserva slots nem garante exclusão de submissões concorrentes.
Não enfileirar K futuros, cancelar jobs ou criar retry para aproveitar vagas.
Ver [regra e consulta manual](npad_shared_job_budget_20261201.md).

## 9. Gurobi: duas sessões simultâneas compartilhadas — 01/12/2026

Histórico: a condição de serialização desta seção foi substituída pela seção 10.

O pesquisador informa limite de duas sessões Gurobi em paralelo. Aplicar à
soma de Agrologistic, CFL e outros usos da mesma licença, independentemente
do teto Slurm. Planejamento inicial: uma sessão por projeto; DET/STO Agro
em série enquanto CFL usa sua sessão. A divisão de jobs 2/8 não amplia licença.
Coleta/análise sem solver podem continuar em paralelo.

Antes de futuro solve, coordenar a sessão e sua liberação com o outro projeto;
não presumir disponibilidade por squeue/ps nem abrir ambientes para testá-la.
Considerar sessões abertas, não só optimize. Uma segunda sessão no mesmo
projeto depende de alinhamento que evite consumo/abertura concorrente no outro.
Não há reserva automática ou exclusão implementada no v2/controlador CFL.
Preservar jobs/claims atuais, sem cancelamento, retry ou alteração de licença;
não inferir violação histórica por estados Slurm. Ver o
[checkpoint](checkpoints/20261201_gurobi_two_sessions_shared.md).

## 10. Cinco jobs Agro e repetição por erro Gurobi — mandato posterior de 01/12

O pesquisador desbloqueia o limite anterior e autoriza até cinco jobs Agro
em paralelo. Determina que possível erro Gurobi não freie o lançamento e
autoriza nova tentativa se ocorrer. Retirar a espera por STO e a regra de
uma sessão por projeto das futuras receitas. Não certificar capacidade de
licença não verificada nem abrir sessão extra para testá-la.

Manter teto de dez jobs somados com CFL; planejamento atual cinco Agro/cinco
CFL, sem alteração do controlador CFL por este chat. Em erro real Gurobi,
preparar nova tentativa manual sem nova autorização de rotina, com nova
saída/recibo/job, preservando a tentativa anterior. Não sobrescrever ou
reutilizar start consumido; não implementar retry/requeue automático.

K sequencial e parada no primeiro satisfatório por modo continuam. K4 pode
ser submetido com ledger K3 mesmo enquanto STO/K1 roda; K5 aguarda análise K4.
NPAD permanece sob execução humana e cada merge exige aprovação própria.
Ver [checkpoint vigente](checkpoints/20261201_parallel_five_and_gurobi_retry.md).

## 11. Autorização de CLI e merge — última instrução de01/12/2026

Após a análise do retorno STO/K2 job2306130, o pesquisador determinou:
**solicitar autorização para merge e execução na CLI**. Essa instrução
substitui prospectivamente as dispensas anteriores para comandos CLI.
Não executar novos comandos de shell/solver/scheduler sem autorização.
A preparação documental e dos comandos permanece autônoma. NPAD continua
sob execução humana. Não reutilizar uma autorização de outro experimento
ou de outro merge. O preparo de K3 não constitui autorização de lançamento.
Nesta entrega não há merge proposto; K3 está pronto para autorização.

## 12. Retomada após pausa longa — 02/12/2026

O pesquisador retomou explicitamente com autonomia,fornecendo o retorno
STO/K3 job2306597 para análise e preparação da continuidade. O checkpoint
de pausa longa existe e permanece como histórico. K3 foi aceito,mas não
satisfatório; próximo nível científico é K4. A autorização anterior de K3
foi consumida por2306597 e não admite repetição ou novo nível automaticamente.

Preservar a análise/preparação local solicitada nesta retomada. A instrução
de solicitar autorização para CLI e merge permanece: novos experimentos
científicos CLI continuam sob autorização própria e execução humana no NPAD.
Não executar modelos em nome do pesquisador,nem merge por inferência.
DET está encerrado emKref4; K4 STO preparado usa o ledger K3 e os mesmos
parâmetros científicos,384GiB/intel-512/32CPUs/8h nativas/12h Slurm.
Leia `docs/checkpoints/20261202_resume_sto_K3_accepted_next_K4.md`.


## 13. Retomada e referências encerradas — 02/12/2026

O pesquisador retomou com autonomia para analisar2307824 e preparar a
continuidade, sem merge. A pausa anterior é histórica. DET e STO têm Kref4;
não executar K5/K6. Reutilizar vetores/limites P0 para perfis β já satisfeitos,
identificando a origem e sem inventar solve novo. Priorizar quatro contrastes
α em K4 e só então combinados que exigirem computação própria. Isto não muda
as definições de α/β nem os requisitos de validação científica.

A análise e preparação local solicitadas foram realizadas sem solver. A
janela científica seguinte permanece sob autorização CLI própria e execução
manual no NPAD; nenhuma autorização é presumida a partir de seu preparo.
Merge continua exigindo aprovação distinta. Ver o checkpoint
`checkpoints/20261202_sto_reference_K4_satisfied_stageA_closed.md`.


## 14. Janela β/K1 e pausa — decisão final de02/12/2026

O pesquisador autorizou quatro casos independentes em K1:DET90,STO90,
DET95,STO95,α ausente,submetidos manualmente em cadeia sequencial no NPAD.
Essa decisão substitui para esta janela a dispensa automática de95 por
reutilização e a proposta de somente dois jobs. A autorização já existe;
não pedir novamente para os mesmos quatro inícios. Não inclui merge.
Manter emergências penalizadas,fonte/dados/tolerâncias e limites por caso.
Não presumir inviabilidade de β90/K1 a partir do ótimo P0 ou de timeout.

Depois desses resultados,decidir avanço K; não pré-enfileirar K2/K3.
Pacote v2 e novas saídas preservam v1 e todos os originais. Após entrega,
pausar sem monitoramento automático até retorno explícito; o pesquisador
mantém controle manual dos jobs já autorizados. Ver o checkpoint
`checkpoints/20261202_pause_beta_four_K1_manual_ready.md`.
