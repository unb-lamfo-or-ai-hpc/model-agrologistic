# Orçamento compartilhado de jobs NPAD — 01/12/2026

O pesquisador determinou que model-agrologistic e cfl-gurobi-gnn devem dividir
um teto de 10 jobs do usuário vrrcelestino. Este orçamento vale antes de
qualquer nova submissão, sem reabrir qualificações científicas já aceitas.

Resultado científico atual: DET/P0 v2 satisfeito em K4, nenhum próximo K.
Não preencher vagas com DET/K5/K6. STO/K1 2305292 ainda sem retorno terminal,
último relato RUNNING 00:57:37. Ver o
[checkpoint DET](checkpoints/20261201_det_reference_K4_satisfied.md).

**Mandato posterior vigente:** até cinco jobs Agro em paralelo, dentro dos dez
compartilhados, planejamento cinco Agro/cinco CFL. O pesquisador revogou o
bloqueio por sessão presumida/STO e autoriza tentar os casos e repetir em erro
Gurobi, com nova saída/recibo e preservação da anterior. Sem probe prévio ou
retry automático. A seção de duas sessões abaixo é histórica; não condiciona
o lançamento atual. Ver o
[checkpoint vigente](checkpoints/20261201_parallel_five_and_gurobi_retry.md).

## Histórico substituído: duas sessões e serialização

O pesquisador informa máximo de duas sessões simultâneas, somando os dois
projetos e outros usos da mesma licença. Planejamento inicial: uma sessão
Agrologistic e uma CFL. A divisão de jobs 2/8 abaixo não corresponde a sessões.
DET/STO Agro passam a executar em série sob esse acordo, mantendo suas
sequências de K independentes; coleta/análise sem solver podem prosseguir.

Um job pendente pode iniciar sozinho; não é uma trava da licença. squeue e
ps não medem sessões abertas, nem o número de modelos/threads equivale a
sessões. Considerar ambientes ainda abertos mesmo fora de optimize. Antes
de outro solve, coordenar a vaga e sua liberação pelos registros existentes,
sem abrir Env/Model de teste. Uma sessão adicional para um projeto depende
de alinhar a ausência de consumo/abertura concorrente no outro.

Não há reserva/exclusão global implementada no pacote v2 ou no controlador
CFL. Não cancelar jobs, repetir claims, alterar licença ou criar retry para
impor esse planejamento. Não inferir violação histórica nem ocupação atual
por estados Slurm isolados. Ver o
[checkpoint das duas sessões](checkpoints/20261201_gurobi_two_sessions_shared.md).

| Recurso, planejamento anterior | Agrologistic | CFL | Total |
| --- | ---: | ---: | ---: |
| Jobs não terminais | 2 | 8 | 10 |
| Sessões Gurobi simultâneas | 1 | 1 | 2 |

## Limites reportados e regra adotada

O sacctmgr fornecido pelo pesquisador mostra QOS preempt com MaxJobsPU=10,
MaxSubmitPU=100, MaxTRESPU=cpu=1000 e Flags=DenyOnLimit. A associação fornecida
é ufrn/sxdsouza/vrrcelestino, com QOS/default preempt e sem valores explícitos
nos campos de limite de jobs dessa linha. Campos vazios não anulam limites
da QOS, de partições ou de níveis superiores.

Segundo a [documentação oficial Slurm](https://slurm.schedmd.com/resource_limits.html),
MaxJobsPerUser restringe jobs em execução; MaxSubmitJobsPerUser restringe a soma
em execução e pendentes. Portanto a saída não significa limite técnico de
apenas 10 jobs submetidos, nem são 10 por projeto. CPU=1000 é outro teto por
usuário na QOS reportada; disponibilidade e demais limites continuam aplicáveis.

**Regra de trabalho adotada para atender ao mandato:** no máximo 10 jobs
não terminais somados entre os dois projetos, contando executando, pendentes
e retidos. É uma política de trabalho conservadora em relação ao MaxSubmitPU
reportado. Não usar os 100 para acumular uma fila adicional fora desse acordo.
Outros jobs do mesmo usuário também precisam ser abatidos do teto global.

Não multiplicar o orçamento por partição, diretório, projeto, account ou
ambiente Python. Continuar usando o usuário vrrcelestino, sem introduzir
account explícito de grupo nas receitas. Não modificar QOS/associação.

## Repartição de planejamento nesta fase

| Projeto | Orçamento atual de jobs não terminais |
| --- | ---: |
| model-agrologistic | 5 |
| cfl-gurobi-gnn | 5 |
| Total | 10 |

O pesquisador autoriza cinco jobs Agro; os cinco restantes são o planejamento
para CFL no teto compartilhado de dez, sem alteração do controlador CFL.
O antigo planejamento 2/8 e a serialização 1/1 foram substituídos. A capacidade
técnica da licença não foi recertificada; erros reais terão nova tentativa
manual preservada. O protocolo não admite enfileirar K posteriores antes
da análise do anterior, mesmo havendo vagas globais.

Redistribuição pode ocorrer no planejamento comum conforme a demanda real,
mantendo soma <=10 e sem retirar recursos ou cancelar jobs em andamento.
Não presumir empréstimo de vagas apenas porque um snapshot mostra espaço:
o outro controlador pode estar submetendo simultaneamente. Comunicar a mesma
repartição ao projeto CFL antes de usá-la como reserva efetiva. O agente deste
chat não alterou seu código, controlador ou arquivos, nem enviou mensagens
ao outro chat. Não se alega que o limite 8 já esteja aplicado no controlador.

## Consulta manual única antes de futuras submissões

```bash
(
set -euo pipefail
test "$(id -un)" = vrrcelestino
squeue -r -u vrrcelestino -o '%.18i %.12T %.40j %.6C %.6D %R'
TOTAL=$(squeue -h -r -u vrrcelestino -o '%i' | wc -l)
printf 'Jobs não terminais visíveis do usuário: %s / teto de trabalho 10\n' "$TOTAL"
if (( TOTAL >= 10 )); then
    printf 'Sem vaga global: aguardar término; não submeter outro job.\n'
    exit 1
fi
)
```

Essa consulta não submete nem reserva vaga e não é uma garantia contra
submissões concorrentes do controlador CFL. Além do total, respeitar os dois
limites Agrologistic e a repartição comum. Não automatizar retry/resubmissão.
Contar jobs raiz; não contar batch/extern/step do sacct como novos jobs.
O -r expande tarefas de arrays em linhas individuais, caso existam.

A saída ps de PID 1222223 e seu filho 1348116 é evidência de processos do
controlador/worker CFL, não de quantos jobs Slurm ele ocupa. Não converter
PIDs em slots nem concluir que há vaga por haver apenas um filho visível.
O último relato confirma STO/K1 2305292 RUNNING em 00:35:12 e DET/K3
2305326 COMPLETED/0:0 em 00:05:06, com retorno científico já analisado.
O segundo não ocupa mais fila no relato terminal; ambos os casos estão identificados.
Não houve snapshot global atual
da fila CFL nesta mensagem, logo a ocupação total atual não foi inferida.

## Texto para levar ao chat CFL

> Adotar orçamento compartilhado NPAD de vrrcelestino para model-agrologistic
> e cfl-gurobi-gnn: teto de trabalho de 10 jobs não terminais no total,
> incluindo RUNNING/PENDING/held. O pesquisador agora autoriza até cinco jobs
> Agro paralelos; planejar cinco Agro/cinco CFL. Retirado o bloqueio de novos
> lançamentos por sessão Gurobi presumida; em erro real, nova tentativa manual
> preservando a anterior, sem loop automático. Não abrir sessões de teste.
> Os dois chats devem usar o mesmo acordo antes de tratar vagas
> como reservadas. A QOS reportada tem MaxJobsPU=10 e MaxSubmitPU=100:
> o teto de fila 10 é nossa regra de trabalho. Consultar a fila global e
> não contar PIDs ou steps como jobs. Preservar controlador, jobs, claims
> e resultados atuais; limitar somente futuras submissões, sem cancelamento,
> duplicação ou sobrescrita. squeue não mede nem reserva sessões Gurobi;
> a política anterior de uma sessão por projeto foi revogada pelo pesquisador.

Não foi implementado um coordenador distribuído ou alterado o pacote científico
v2. O controle imediato é o planejamento comum e a execução manual já existente.
