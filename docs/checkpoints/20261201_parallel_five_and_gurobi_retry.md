# Até cinco jobs Agro; sem espera por STO; nova tentativa por erro — 01/12/2026

O pesquisador revogou o bloqueio de lançamento por disponibilidade presumida
de sessão e autorizou até cinco jobs Agrologistic em paralelo. Acrescentou:
"Se houver erro no Gurobi, podemos repetir, mas não frear o lançamento".
Este mandato substitui a política anterior de uma sessão por projeto e a
espera por encerramento do STO como condição para submeter DET/K4.

O comando que exibiu "Aguardar STO 2305292 e a sessão Agro: RUNNING" saiu
antes de sbatch e da criação do recibo K4. Essa recusa não submeteu um job
e não consumiu um novo start. A seção 8 da receita foi corrigida: K4 usa
o ledger de DET v2/K3, sem consulta bloqueante ao estado do STO ou probe de
licença. Pacote, fonte científica, parâmetros, dados e resultados intactos.

Teto Agro: cinco jobs. Teto de trabalho global entre projetos: dez, mantido.
Planejamento passa a cinco Agro/cinco CFL; controlador CFL não foi alterado
e não se afirma que sua configuração já reflita essa divisão. Consultas de
fila são fotografias, não reserva atômica. A antiga divisão 2/8 é histórica.

Não se certifica capacidade técnica de cinco sessões da licença: o último
limite técnico informado era dois, e o pesquisador agora autoriza tentar as
execuções sem usá-lo como bloqueio prévio. Não abrir sessões para qualificar
ou testar disponibilidade; um eventual erro real será tratado no retorno.

Em erro Gurobi, preparar nova tentativa manual sem pedir nova autorização
de rotina, preservando diretório/recibo/log da tentativa anterior e usando
novo diretório e recibo/job para a tentativa seguinte. Não sobrescrever
resultados nem reusar um start consumido. Não há loop de retry ou requeue
automático. O diretório exclusivo do lançador permanece intacto; se um erro
ocorrer, a receita da nova tentativa deverá apontar para uma saída nova.
Não repetir casos com resultado válido apenas para aproveitar vagas.

Sequência científica K=1..6 e parada por modo permanecem: DET/K4 já é elegível
porque K3 foi analisado como não satisfatório. Não antecipar K5/K6 antes do
retorno K4. STO/K1 2305292 pode continuar em paralelo, sem intervenção.
Os cinco slots não obrigam criar experimentos adicionais ou alterar β/α/K.

NPAD continua manual pelo pesquisador; nenhum acesso/submissão foi feito
pelo agente. O comando K4 está pronto, mas não se infere que foi executado.
PR167 permanece integrada, sem novo commit/push/CI ou merge nesta atualização.
