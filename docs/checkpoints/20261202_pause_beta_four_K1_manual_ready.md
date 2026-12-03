# Pausa após preparo de quatro casos β/K1 — 02/12/2026

## Última decisão explícita

O pesquisador decidiu executar **quatro casos independentes em K1**:
DET/β90,STO/β90,DET/β95,STO/β95,todos com α ausente. Depois dos resultados,
decidir como avançar. A pausa prevista será superior a12h. Esta janela final
substitui a proposta intermediária de somente dois casos e a dispensa dos
solves95 por reutilização automática. Não pedir nova autorização para esses
quatro casos já autorizados; execução NPAD continua manual pelo pesquisador.

O agente preparou a cadeia fixa,mas **nenhuma submissão humana ou ID de job
β desta janela foi informado ainda**. Não inferir execução a partir do pacote
ou da autorização. Nenhum modelo ou comando NPAD foi executado pelo agente.

## Entrega final pronta

Pacote `output/mvp3-beta-frontier-20261202-v2.zip`,13.347bytes,SHA-256
`6ea4455832eec81bf0f181d20d370f6328eedd59e02196c1711692a428cfaa47`.
Transferência manual pelo MobaXterm para
`/home/vrrcelestino/model-agrologistic-mvp30/`,nunca diretamente para home.
Manual completo:`docs/mvp3_beta_four_K1_manual_20261202.md`.

O lançador `npad_mvp3_beta_four_K1.sh` faz quatro chamadas explícitas de sbatch,
uma só vez,com dependências `afterany` em cadeia:

1. DET/P1/K1,β0,90,intel-256/192GiB.
2. STO/P1/K1,β0,90,intel-512/384GiB,após1.
3. DET/P2/K1,β0,95,intel-256/192GiB,após2.
4. STO/P2/K1,β0,95,intel-512/384GiB,após3.

32CPUs,1nó/1tarefa,8h solver/12h Slurm por caso; parâmetros científicos
automáticos mantidos,licença somente no filho. `afterany` ordena os quatro
casos independentes,sem certificar seu resultado. Um caso inconclusivo não
impede os seguintes desta janela,mas não causa avanço de K ou retry.
No máximo uma execução Agro da cadeia por vez; quatro jobs contam na fila.
Exigir quatro vagas no orçamento cinco Agro/dez totais compartilhados com CFL.
A consulta de fila não reserva capacidade,não certifica licença nem altera CFL.

Nenhum K2/K3 é enfileirado. Não há loop de K,requeue ou retry automático.
Não repetir o lançador se a pasta de resultados já existir; preservar recibos
mesmo vazios em qualquer submissão parcial. Guardar os quatro IDs reais e suas
dependências. Saídas/recibos novos em `mvp3-beta-results-20261202-v2`.
Não iniciar a preparação v1 em paralelo; ela permanece histórica preservada.

Quatro alocações sequenciais podem consumir até48h Slurm mais espera; uma pausa
de mais de12h não garante que todas tenham terminado. Não monitorar enquanto
o pesquisador estiver ausente. A pausa não interrompe os jobs já submetidos.

## Verificações proporcionais concluídas

19testes locais sem solver passaram,incluindo K1/P1/P2 nos dois modos e
propagação do perfil ao caso,regra de parada,censura e licença no filho.
Ruff passou;os três scripts Bash passaram `bash -n` sem executar seus comandos.
O ZIP e todos os membros reproduzem o manifesto. Quatro checks isolados
executados a partir do pacote distribuído confirmaram K1,beta0,90/0,95,
alpha=null e ausência de chamada ao otimizador. Fonte científica original
6426d1b7 e dados v2 preservados; nenhuma coorte nativa S1-Q foi repetida.

O sinalizador explícito `initial_four` admite P2/K1 como teste independente
autorizado,mesmo que P1 já satisfaça95%. Isso não relaxa as condições físicas,
custos ou restrições β; somente distingue esta janela do fluxo condicional
anterior. Os casos95 serão solves próprios,sem inventar logs/status/tempos
de uma reutilização. Não executar K2 com esse sinalizador.

## Hipóteses e interpretação

β é piso por produto e cenário,no horizonte inteiro. Os P0/K1 existentes
ficam abaixo desse piso,ainda que a média agregada supere90%. Isso não prova
inviabilidade de β90/K1: a penalização finita permite capacidade emergencial,
e impor β pode alterar a solução com custo maior. Manter essa hipótese aberta.
Exigir emergência zero seria experimento distinto e não foi acrescentado.

Vetor validado que satisfaça o alvo em K1 prova o mínimo da grade1..6 para
esse alvo,com emergências permitidas. Um incumbente de time-limit pode provar
atendimento sem provar ótimo de custo; preservar status,gap e limites. Falha,
OOM,timeout sem incumbente ou INF_OR_UNBD não são prova de inviabilidade.
Avanço para K2 será decidido na retomada,com evidência concludente e sem
reabrir as referências originais DET/STO Kref4. K3 tem testemunhos P0 já
aceitos para90/95,mas não é mínimo viável provado com β explícito.

## Evidência anterior preservada e retomada

P0/DET e STO permanecem satisfatórios em Kref4,sem K5/K6. DET/P3/P4 e
STO/P3 aceitos em K4;reutilizações condicionais dos combinados seguem válidas
naquele corte. STO/P4/2309702 continua pendente de retransmissão íntegra:
TGZ local43.778.048bytes,SHA c89601e0 divergente do esperado e09d925f,gzip EOF.
Não repetir submit/collect/solver para resolver transferência. Ler também
`docs/checkpoints/20261202_sto_P3_accepted_P4_transfer_incomplete.md`.

Preservar PR167 já integrada,originais,v1–v4,K2 OOM2305552,retry2306130,
todos os ledgers P0 e os quatro inícios/coletas α consumidos.

Após esta entrega,pausar até retorno explícito. Sem novo código,testes,
análises,presentação,PR,commit/push,CI,CLI científica,HPC,merge ou monitoramento
automático. A submissão/coleta manual dos quatro casos já autorizados fica
sob controle do pesquisador; novos recibos enviados no chat podem ser
registrados documentalmente,sem inferir aceitação científica.

Na retomada:ler este checkpoint,obter recibos e estados atuais,coletar cada
caso terminal uma vez,conferir SHA e validação antes de interpretar. Nenhuma
nova autorização de merge foi concedida. Evidência do preparo:
`docs/evidence/mvp3_beta_four_K1_manual_ready_20261202.json`.
