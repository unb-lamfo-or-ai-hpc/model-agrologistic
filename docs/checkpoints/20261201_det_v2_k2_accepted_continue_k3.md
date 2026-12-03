# DET v2/K2 analisado; continuidade em K3 — 01/12/2026

Retorno original: `mvp3-P0-det-K2-results-v2-terminal.tgz`, recebido na pasta
OneDrive habitual, 5.597.010 bytes. SHA-256 local conferido:
`e30136e0052b484e83703de3b522228c8f62c76da1c0d13aa86268cbe4dd6053`.
Arquivo preservado. Request confirma job 2305301, DET/P0/K2, população 215,
fonte v2 6426d1b7 e ledger anterior de DET v2/K1. Slurm: todos os quatro
registros COMPLETED/0:0 em 477 s.

## Continuidade científica verificada

Cronologia e baseline corrigida coincidem com K1. Os limites de disponibilidade
e capacidades de referência permanecem iguais; o K do caso passa a 2.
ModelConfig e perfil do solver são iguais aos de K1, exceto caminho do log.
O histórico K1 no ledger foi preservado exatamente. O hash do ledger, o digest
da validação, o digest da extensão de caso e a consistência de summary/terminal
foram conferidos. Nenhuma baseline v1 entrou na continuação.

Baseline: `e3466e4c63f1d876a68e550a28f764f7b5c40983c0a33b43d5c165ac070c1c8b`.
Caso K2: `7a10e8494b22ced4617fb7531e18acda2891ef1b43b5a616adf72e06289d8b54`.
Input efetivo K2: `ef63a38c53e87b67af8c6119cbacb1260af0eb53761306cc576232a29ab00136`.

Gurobi 14.0.0: OPTIMAL sob tolerâncias, MIPGap nativo 0,0001.
Objetivo R$ 3.651.165.679.728,5127; limite R$ 3.650.921.022.692,5063;
gap relativo 0,00006700792499357068, ou aproximadamente 0,00670079%.
Não é ótimo exato nem retorno censurado por tempo.

Validador independente existente: accepted, zero verificações falhas,
tolerâncias absoluta 1e-5 e relativa 1e-8. Cobertura densa accepted, sem
faltas/extras/duplicados, segundo o relatório original. O máximo residual
de balanço de estoque reportado é 2,9104e-10 t; a reconstrução do objetivo
difere em R$ 0,001953125, dentro da tolerância vigente.

## Resultado e comparação com K1 corrigido

| Indicador | K1 v2 | K2 v2 |
| --- | ---: | ---: |
| Atendimento doméstico | 90,787724% | 95,685817% |
| Demanda não atendida (t) | 62.432.738,8730 | 29.237.756,0679 |
| Estática emergencial (t-período) | 27.184.975,9402 | 14.227.846,3252 |
| Recepção emergencial declarada (t) | 57.340.372,3621 | 0 |
| Expedição emergencial declarada (t) | 25.509.259,7833 | 0 |
| Objetivo (R$) | 10.954.343.102.787,37 | 3.651.165.679.728,51 |

No K2, resíduos físicos acumulados de recepção/expedição são aproximadamente
1,31e-10 t e 3,24e-10 t, abaixo do limiar 1,00000001e-5; custos dessas duas
folgas são zero. Portanto estão zeradas **dentro das tolerâncias**, sem
arredondar uma violação material ou alterar o critério.

Da solução obtida em K1 para K2, a demanda não atendida cai 53,1692%, o
atendimento cresce 4,8981 pontos percentuais e o objetivo penalizado cai
66,6692%. Esses são os resultados das duas soluções sob seus gaps; não se
atribui toda a queda do objetivo a economia de operação sem penalidades.
Não afirmar que níveis individuais de cada penalidade devam ser monotônicos.

Apesar do avanço, duas famílias ainda são positivas: atendimento doméstico
e estática emergencial. O resultado é válido para o modelo penalizado, mas
não satisfatório para selecionar K_ref. Isso não prova inviabilidade de
outro problema com todas as folgas proibidas.

## Decisão e comandos

Ledger v2: DET active, next_K=3, K_ref=null, recibos K1 e K2 preservados.
Preparado o comando de uma execução manual DET/P0/K3, usando:

```text
/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2/P0-det-K2/ledger.json
```

O mesmo pacote v2 continua válido, sem reconstrução, instalação ou nova coorte
S1-Q. A seção 7 da [receita v2](../mvp3_single_case_v2_manual_20261201.md) contém
submissão K3; a seção 4.2 contém coleta específica K3 para evitar confusão com
K1. Nenhum K3 foi submetido pelo agente. K4 aguarda o retorno K3; parar no
primeiro satisfatório validado por modo, mantendo K=1..6 sem saltos.

2305292 permanece no último relato RUNNING em 00:11:56, sem modo/K explicitado;
não inferir resultado ou interferir nele. Não tratar o estado STO do ledger
DET como inventário global dos jobs independentes.

Tempos K2: construção 25,992 s; otimização medida 411,026 s; runtime nativo
410,386 s; extração 6,620 s; wall 471,322 s; Slurm 477 s. Root 32 CPUs/step
64 CPUs no accounting; log nativo informa 32 threads. MaxRSS do step 55.337.260 K;
pico do solver 56,630 GB decimais, escopo distinto. O log reporta 1.853 nós
de busca e aviso de bounds grandes. Não há status NUMERIC ou falha primal
reportada; nenhum parâmetro ou recurso foi alterado nesta análise.

Reutilizada a validação do retorno, sem replay integral ou nova otimização.
Leitura de recibos pequenos e metadados por janela limitada, com vetores de
312.550.790 bytes preservados no original. Evidência:
[recibo K2](../evidence/mvp3_det_k2_v2_2305301_review_20261201.json).
Originais, v1, pacote v2 e PR167 integrada estão preservados. Nenhum solver,
NPAD, novo teste numérico, alteração de código/pacote, commit/push/CI ou merge
pelo agente; apenas análise e documentação da continuidade manual.
