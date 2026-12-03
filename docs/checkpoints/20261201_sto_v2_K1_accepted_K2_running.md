# STO v2/K1 analisado; continuação K2 em execução — 01/12/2026

O arquivo agora está disponível no caminho OneDrive informado. Conferido
localmente o SHA-256:
`2a47512ce95796b95650fb19f1ee8dfeeed5d15cae282120c88cb197685b138c`.
Original `mvp3-P0-sto-K1-results-v2-terminal.tgz`, 51.018.228 bytes,
preservado. A pendência anterior de disponibilidade foi resolvida sem
substituição pelo arquivo v1 nem alteração do original.

Request confirma STO/P0/K1, população 215, job 2305292, fonte v2 6426d1b7,
sem ledger anterior. Root/batch/extern/step 0 COMPLETED/0:0 em 4.318 s.
Node r1i3n4, root 32 CPUs/step 64 CPUs, afinidade 32 CPUs; log informa uso de
32 threads. MaxRSS step 79.061.568 K; pico do solver 90,591 GB decimais,
escopos distintos. Não usar estes dados como benchmark controlado contra DET.

## Cronologia, fonte e validação

Cronologia/caso coincidem exatamente com o relatório local preparado para
os dados reais STO. Todos os nove cenários percorrem os 60 meses corretos.
Baseline corrigida:
`44f9c67270be5c4446c2355ad61ef89b16e6ec7fbed137f932fff4b0eab151ed`.
Caso: `e78b596e21ba8904fb34d161f3227d69d3c04d3ce3cac18a17ed446b211f45ed`.
Cronologia: `a992bde3db13f0f040cd7e1af9a1b865552551af295987183ab89bf1334fcc8f`.
Hashes do ledger e digest da validação conferem; summary/terminal/continuação
são consistentes. A função existente next_K retorna 2 para o ledger recebido.

Gurobi 14.0.0 reportou OPTIMAL sob MIPGap nativo 0,0001. Objetivo
R$ 11.649.879.174.315,785; limite R$ 11.649.526.393.651,605; gap relativo
0,000030281916138448436, ou 0,00302819%. Não é ótimo exato nem censura por tempo.

Validador independente existente accepted, zero verificações falhas,
tolerâncias absoluta 1e-5 e relativa 1e-8. Cobertura densa accepted sem
omissões/extras/duplicados, segundo o relatório original, incluindo 13.560.480
fluxos. Residual máximo de balanço de estoque 8,1491e-10 t; diferença do
objetivo reconstruído zero e diferença máxima de componente de custo
R$ 0,0029296875, dentro das tolerâncias vigentes.

Reutilizada essa validação sem replay integral. Foram lidos recibos pequenos,
log, case e metadados por janela limitada; o JSON de vetores de 3.487.258.586
bytes permanece no arquivo original, sem carregá-lo inteiro em memória.

## Resultado e critério por cenário

As quatro penalidades são positivas em todos os nove cenários, cada um
com probabilidade 1/9. Quantidades físicas esperadas acumuladas nos períodos:

| Componente | Quantidade esperada | Unidade |
| --- | ---: | --- |
| Demanda doméstica não atendida | 58.887.917,3336 | t |
| Estática emergencial | 34.306.568,0096 | t-período |
| Recepção emergencial | 67.427.113,1918 | t |
| Expedição emergencial | 30.802.468,1763 | t |

Atendimento agregado: toneladas esperadas atendidas / demanda esperada,
91,310781%. Não é média simples das porcentagens dos cenários. Taxas
individuais de 89,548924% (oferta baixa/demanda alta) a 94,081261% (oferta
alta/demanda baixa). A decisão de satisfação usa os cenários individualmente,
não apenas essas médias. Quantidades excedem materialmente o limiar de
zeragem 1,00000001e-5; não são ruído numérico.

K1 é solução validada do modelo penalizado, mas não satisfatório para a
referência. STO active/next_K=2/K_ref=null. Não inferir inviabilidade de
outra formulação que proíba folgas ou benefício STO/VSS/EVPI pela diferença
entre objetivos de modelos/casos distintos.

## K2 e continuidade

O pesquisador já apresentou LEDGER_OK_STO_NEXT_K=2, seguido do recibo real
2305552 e sacct RUNNING em 00:00:29, root 32 CPUs/step 64. Contexto é
STO/P0/K2 da receita; confirmar o request/recibo nomeado no retorno.
2305551 foi previsão test-only, não outra submissão. Preservar 2305552;
não repetir o lançamento. A elegibilidade de K2 está agora confirmada também
pela análise local do ledger K1 recebido. Nenhum resultado K2 é inferido.

Próximo: coletar K2 após término, analisar e usar K3 apenas se STO permanecer
ativo. K4 depende de K3, parando no primeiro satisfatório. Comandos já prontos
no [guia STO](../mvp3_sto_k2_k3_k4_manual_20261201.md), sem reconstruir pacote,
requalificar S1-Q, bloquear por sessão presumida ou pedir autorização de rotina.
Limites de trabalho cinco jobs Agro/dez globais permanecem.

DET/P0 permanece satisfied/K_ref=4/next_K=null; o snapshot DET active/K1 no
ledger independente STO não reabre a referência concluída. Resumo por modo:
[estado das referências](../evidence/mvp3_reference_status_20261201.json).
Recibo da análise: [STO/K1 v2](../evidence/mvp3_sto_k1_v2_2305292_review_20261201.json).

Tempos: construção 259,094 s; otimização medida 3.735,544 s; runtime nativo
3.729,413 s; extração 70,338 s; wall 4.305,519 s; Slurm 4.318 s. Avisos
originais permanecem no log; sem status NUMERIC ou falha primal reportada.
Pacote v2, originais/v1 e PR167 integrada intactos. Nenhum solver, novo teste,
ação no NPAD, alteração de código/pacote, commit/push/CI ou merge pelo agente.
