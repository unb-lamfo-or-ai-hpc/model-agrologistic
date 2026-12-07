# STO/K1 v2 informado transferido; novo job K2 em execução — 01/12/2026

Disponibilidade resolvida: o arquivo v2 foi localizado e SHA 2a47512c
conferido; análise concluída, validação accepted mas K1 não satisfatório.
STO active/next_K=2, coerente com o lançamento informado 2305552.
Ver o [checkpoint da análise](20261201_sto_v2_K1_accepted_K2_running.md).
A indisponibilidade registrada abaixo é histórica.

O pesquisador informa retorno `mvp3-P0-sto-K1-results-v2-terminal.tgz`
no OneDrive, com SHA-256 do NPAD:
`2a47512ce95796b95650fb19f1ee8dfeeed5d15cae282120c88cb197685b138c`.
O job original é STO/K1 v2 2305292, já terminal COMPLETED/0:0 em 4.318 s.

Nesta leitura inicial, o caminho local informado ainda retorna FileNotFound.
A busca por esse retorno na pasta de transferência e em Temp Codex não
encontrou o arquivo v2; há o arquivo STO v1 de nome sem `-v2-terminal`.
Não substituir o retorno v2 por esse arquivo antigo, nem registrar hash local
ou validação como conferidos antes da chegada do arquivo correto. Nenhum
conteúdo científico K1 v2 foi analisado nesta atualização.

O pesquisador apresentou LEDGER_OK_STO_NEXT_K=2 e um novo recibo real
2305552; sacct mostra root/batch/extern/step 0 RUNNING em 00:00:29,
root/batch/extern 32 CPUs e step 64 CPUs, sem MaxRSS. O contexto corresponde
ao lançamento STO/K2 da receita. Confirmar caso exato no recibo nomeado ou
request.json do retorno; o preflight mostra elegibilidade K2 sem certificar
o resultado científico por leitura local. 2305551 é previsão test-only,
não segundo job submetido, nem prova do nó/horário alocado ao job real.

Preservar 2305552 e todas as saídas. Não ressubmeter para identificar o caso.
K3 aguarda retorno/validação/ledger K2; os comandos sequenciais já preparados
continuam disponíveis. Cinco jobs Agro/dez globais permanece teto, não razão
para antecipar K. Nenhum erro Gurobi foi reportado neste lançamento.

DET segue satisfied/K_ref=4/next_K=null; não executar K5/K6 ou reabrir DET
por snapshot antigo no ledger STO. O próximo trabalho local é conferir o
arquivo STO/K1 v2 assim que estiver disponível. Não houve solver, teste novo,
acesso ao NPAD, alteração do pacote, commit/push/CI ou merge pelo agente.
