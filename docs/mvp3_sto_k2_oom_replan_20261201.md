# STO/K2: diagnóstico de OOM e continuação — 01/12/2026

## Conclusão científica

Arquivo original conferido: `mvp3-P0-sto-K2-results-v2-terminal.tgz`,
12.377 bytes, SHA-256
`6bd3e23f0aeea7d5cb28b6adecd8068fda1bc04a93f0569bab607419d03eceae`.
Job2305552 e request confirmam STO/P0/K2, população215, cronologia v2 e
mesma fonte6426d1b7. Nenhuma alteração dos originais.

O Slurm encerrou a etapa por **OUT_OF_MEMORY**, com dois eventos de oom-kill
no cgroup. Root/batch FAILED1:0 e step0 OUT_OF_MEMORY0:125 em 5.484s.
O MaxRSS do step foi 189.467.808KiB, aproximadamente **180,69GiB**, sob
requisição de192GiB. MaxRSS é uma medida de accounting, não o pico agregado
instantâneo de todos os processos/cgroup. Não há contradição entre essa
leitura inferior a192GiB e o OOM confirmado pelo Slurm.

O modelo foi construído e iniciou optimize. São14.170.754 colunas,
772.837 linhas e52.408.486 não zeros, antes do presolve, com307 binárias.
O log registra até32 threads. A relaxação da raiz/barreira e o crossover
terminaram. O último trecho é busca MIP, com32 nós explorados e54 abertos,
a5.165s nativos. Portanto **não ocorreu na extração JSON nem na validação**.
O custo exato de cada estrutura/algoritmo na memória não foi medido.

Houve incumbentes no log, a última aproximadamente3,693621e12BRL e gap
impresso0,10%. Não há result.json, summary.json, ledger.json ou terminal.json
no pacote. Não há vetor para validação ou salvamento como solução científica.
Essas cifras são trajetória do log, não objetivo/gap terminal aceito.
Ausência de resultado não prova inviabilidade nem fracasso físico de K2.

O último ledger científico válido STO continua sendo K1, active/next_K=2.
**K3 aguarda K2. Não fabricar ledger de avanço ou pular K2.** DET permanece
satisfeito em Kref=4 e não recebe novas execuções K5/K6.

## Nova tentativa mínima preparada

Reutilizar exatamente o pacote v2 já existente no NPAD. Não há novo ZIP
de dados nem mudança de código científico, equações, custos, tolerâncias,
Method=-1, Threads=0, seed ou MIPGap. Manter8h nativas e12h de alocação.

Preparado **um novo início manual de STO/P0/K2**, classe de recurso
`intel-512`,384GiB,1nó,1tarefa,32CPUs/tarefa. A memória é duplicada como
primeira medida pragmática; não é estimativa certificada de suficiência.
A partição maior pode usar outro hardware, portanto comparar resultados
matemáticos é diferente de atribuir ganho de desempenho ao recurso.

Saída nova:
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-sto-K2-m384-r1-20261201/P0-sto-K2`.
O predecessor científico é o ledger aceito de STO/K1. O recibo2305552,
diretório original K2, ZIPs v1/v2 e demais tentativas permanecem intactos.
Não há requeue, retry automático, fila de K futuros ou intervenção em CFL.
Conservar cinco jobs Agro/dez totais, e não escrever diretamente em `/home/vrrcelestino`.

O Gurobi documenta que paralelismo MIP exige cópias e estruturas por thread.
NodefileStart transfere armazenamento de nós para disco, sem controlar toda a
memória do processo; SoftMemLimit mede memória do Gurobi, sem cobrir toda a
memória Python. Nenhum desses parâmetros foi alterado nesta tentativa.
Se384GiB falhar, analisar a nova fase antes de preparar tratamento identificado
com NodefileStart/limite de threads ou outra classe de memória. Não abrir uma
campanha de tuning ou requalificar a coorte S1-Q por antecipação.

## Execução manual completa

Arquivo local pronto:
`output/npad-mvp3-sto-k2-m384-r1-20261201.sh`.
Transferir **somente esse script** pelo MobaXterm para
`/home/vrrcelestino/model-agrologistic-mvp30/`. O pacote privado v2 já está
no destino e não deve ser reextraído ou sobrescrito.

```bash
cd /home/vrrcelestino/model-agrologistic-mvp30
bash -n npad-mvp3-sto-k2-m384-r1-20261201.sh
bash npad-mvp3-sto-k2-m384-r1-20261201.sh submit
```

`submit` verifica a fonte v2, o próximo K pelo ledger K1, o recibo anterior e
o orçamento de fila; mostra os recursos atuais de intel-512; executa test-only
e, se aceito, uma única submissão real. Não especifica account de grupo.
A licença é selecionada apenas no filho pelo worker original. Não executa
Gurobi no login. Uma consulta de fila não reserva slots frente ao controlador CFL.

Não repetir submit depois de obter um recibo, mesmo se o retorno for ambíguo.
Se o Slurm rejeitar os recursos no test-only, não há job real: trazer o erro,
sem substituir partição/memória automaticamente. Nenhum agente submeteu o job.

```bash
bash npad-mvp3-sto-k2-m384-r1-20261201.sh status
```

Após confirmação terminal:

```bash
bash npad-mvp3-sto-k2-m384-r1-20261201.sh collect
```

A coleta gera arquivo novo
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-P0-sto-K2-m384-r1-terminal.tgz`
e seu SHA-256. Baixar manualmente por MobaXterm para a pasta OneDrive usual.
Não repetir a coleta sobre o mesmo nome. O script é somente preparação local;
syntax-check Bash passou, sem solver/NPAD.

## Replanejamento até 14/12

1. Tentar K2 com memória384GiB, sem alterar o perfil científico. Guardar a
   falha original como custo/resultado operacional, sem substituí-la.
2. Após retorno, validar o vetor e as quatro componentes. Se satisfatório,
   encerrar STO. Caso contrário, preparar K3 com **o novo ledger K2** e classe
   de recurso explícita. Os comandos antigos apontando ao K2 original não servem.
3. Em paralelo, avançar sem solver na decomposição física/econômica e nos
   painéis DET/K4; preparar P1/P2 como revalidação do vetor de referência e
   medir as frações exportadas por produto/cenário para planejar alpha.
4. Manter prioridade de1–3/12 para a referência STO, mas sem promessa de prazo.
   Ensaios de política dependem da referência e da interpretação entre modos.
   Reagendar a janela4–9/12 se a referência demandar diagnóstico adicional;
   análise9–11, corte12–13 e reunião14/12 permanecem metas editoriais.
5. O máximo agora inclui até26 casos científicos distintos e **um início OOM
   adicional**, até27 tentativas/216h nativas se todas usassem o limite8h.
   O OOM já consumiu tempo menor; essa conta é teto, não consumo observado.
   Revalidar P1/P2 reduz novas otimizações. Não completar a matriz por simetria.

Evidência agregada:
`docs/evidence/mvp3_sto_k2_v2_2305552_oom_review_20261201.json`.

Fontes consultadas: [tutorial NPAD, Parte3](https://npad.ufrn.br/tutorials/intermediate/introduction_part_3/)
(captura local completa de30/11 relida; página ao vivo indisponível nesta consulta),
[SBATCH oficial](https://slurm.schedmd.com/sbatch.html) e
[Gurobi, redução de memória](https://docs.gurobi.com/projects/optimizer/en/current/concepts/parameters/guidelines.html#reducing-memory-usage).

Sem otimização local, novos modelos públicos, execução NPAD pelo agente,
alteração da PR167, commit/push ou merge.
