# Teto de jobs compartilhado com CFL — 01/12/2026

Complemento posterior: o pesquisador informa duas sessões Gurobi no total.
Planejar uma por projeto; a divisão de jobs 2/8 não amplia esse teto.
DET/STO Agro em série enquanto CFL ocupa sua sessão. Sem alteração dos
jobs/controlador ou probes. Ver o
[checkpoint complementar](20261201_gurobi_two_sessions_shared.md).

O pesquisador informa que o limite de 10 jobs deve ser repartido entre
model-agrologistic e cfl-gurobi-gnn. Registrado no contrato acadêmico e na
[regra de orçamento compartilhado](../npad_shared_job_budget_20261201.md).

Saída QOS recebida: preempt, MaxJobsPU=10, MaxSubmitPU=100, MaxTRESPU=cpu=1000,
Flags=DenyOnLimit. Associação ufrn/sxdsouza/vrrcelestino, QOS/default preempt.
Distinção confirmada em documentação oficial: limite de execução simultânea
10 versus running+pending 100. Adota-se o teto de trabalho solicitado de
10 não terminais somados, mais conservador, incluindo pendentes/retidos.

Escolha inicial de planejamento para esta fase: Agrologistic 2, CFL 8,
em razão de Agrologistic avançar somente um K por modo. Essa escolha deve
ser comunicada ao outro projeto para tornar a reserva comum; não foi aplicada
automaticamente no controlador CFL. Não atribuir essa divisão específica ao
pesquisador ou à QOS. Redistribuir apenas com alinhamento do orçamento total,
sem cancelamento de jobs, novos mecanismos de retry ou alteração da QOS.

PID 1222223 e filho 1348116 identificam processos, não ocupação Slurm.
A ocupação CFL/global não é conhecida a partir dessa saída. Os últimos
dois jobs aqui acompanhados, 2305292 e 2305326, continuam preservados e
consomem conservadoramente o orçamento Agrologistic no planejamento atual;
seus modos/K ainda não foram explicitados. Não inferir estados novos da fila
nem razão de pending a partir dos limites da QOS.

As receitas agora remetem à consulta global e ao orçamento antes de qualquer
futura submissão. Submissões anteriores e jobs pendentes não são repetidos
para aplicar a regra. Não reduzir recursos ou interromper campanhas em curso.
O mesmo pacote científico v2, resultados K1/K2 e regra K=1..6/parada por modo
permanecem inalterados. PR167 segue integrada, sem novo merge.

Somente documentação e consulta à documentação pública do Slurm nesta etapa:
nenhum acesso ao NPAD, ação no controlador CFL, mensagem ao outro chat,
solver, alteração de código/pacote, commit/push/CI ou merge pelo agente.
