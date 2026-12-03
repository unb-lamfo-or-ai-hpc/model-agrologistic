# Gurobi: duas sessões compartilhadas; atualização dos jobs — 01/12/2026

O pesquisador informa limite de duas sessões Gurobi em paralelo. Adotar
esse teto somando Agrologistic e CFL, incluindo outros usos da mesma licença.
Não é um limite por projeto/nó/ambiente. O limite é relato do pesquisador;
nenhuma consulta à licença, probe ou leitura de credenciais foi feita.

Planejamento inicial: uma sessão Agrologistic e uma CFL. O orçamento de
jobs Slurm 2/8 permanece apenas para fila e não autoriza duas sessões Agro
enquanto CFL usa uma terceira. DET/STO Agrologistic devem executar em série
sob essa divisão; seus critérios científicos de K continuam independentes.
Coleta/análise sem solver pode prosseguir em paralelo.

squeue/ps não medem sessões de licença abertas. Contar ambientes ativos,
não só optimize, threads ou jobs. Pendência de um job não serializa licença:
ele pode iniciar automaticamente quando escalonado. Antes de futuro solve,
alinhar a vaga com o outro projeto usando os registros existentes; não abrir
Env/Model de teste. Emprestar a segunda sessão a um projeto exige coordenar
a ausência de consumo/abertura concorrente pelo outro. Nenhuma reserva ou
exclusão global foi implementada no pacote v2/controlador CFL.

Não cancelar/interromper jobs, alterar a licença ou repetir claims para
impor a nova regra. Não inferir violação histórica só pelos estados Slurm.
Não se conhece o número global atual de sessões a partir dos dados recebidos.

## Novo sacct informado durante esta atualização

- 2305292: RUNNING em 00:29:40 nos quatro registros, root 32 CPUs/step 64.
- 2305326: COMPLETED/0:0 em 00:05:06 (306 s) nos quatro registros;
  root/batch/extern 32 CPUs, step 64 CPUs. MaxRSS: step 22.396.740 K,
  batch 12.452 K, extern 952 K.

O retorno científico de 2305326 aguarda coleta. O contexto sugere DET/K3,
a confirmar pelo recibo nomeado/request; a seção 4.2 da receita v2 atende
K3 se o recibo identificar esse job. Não inferir objetivo/gap/satisfação
ou K_ref a partir de COMPLETED/0:0. Modo/K de 2305292 também permanece
sem confirmação explícita. Nenhum próximo K deve iniciar antes do resultado
do anterior e da coordenação de sessão, mesmo com vaga Slurm disponível.

Contrato e [orçamento compartilhado](../npad_shared_job_budget_20261201.md)
atualizados. Pacote v2, dados e evidências anteriores intactos. Somente
registro documental local; sem solver, NPAD, ação em controlador/threads,
commit/push/CI ou merge pelo agente.
