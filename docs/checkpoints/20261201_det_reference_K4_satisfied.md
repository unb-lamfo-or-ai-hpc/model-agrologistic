# Referência DET/P0 v2 satisfeita em K4 — 01/12/2026

**Resultado: K_ref_DET=4, status satisfied, next_K=null. Parar DET: não
submeter K5/K6.** Trata-se do primeiro resultado satisfatório validado
observado na sequência K1–K4, sob os dados/configuração/tolerâncias vigentes.
Não é uma prova independente de menor K com viabilidade sem folgas nem
certificado de ótimo exato. Não extrapolar a STO, outras populações ou perfis.

## Evidência original e consistência

Arquivo original `mvp3-P0-det-K4-results-v2-terminal.tgz`, recebido na pasta
OneDrive habitual, 5.595.252 bytes, preservado. SHA-256 local conferido:
`8ff3295d2a7e9279a3df067c45c76c833b5d7958746d1fb8e6eb4ab0110de576`.
Request confirma job 2305484, DET/P0/K4, população 215, fonte v2 6426d1b7
e ledger de DET/K3. Seu vínculo agora está confirmado, não apenas inferido.
Slurm root/batch/extern COMPLETED/0:0 em 226 s, step 0 em 225 s.

Conferidos identidade da cronologia/baseline corrigida, configuração matemática
e solver iguais a K3, disponibilidade e capacidades de referência inalteradas,
preservação exata dos recibos K1–K3, hashes de ledger/extensão de caso e digest
da validação. Summary/terminal/continuação consistentes. A função existente
next_K aplicada ao ledger recebido retorna None para DET.

Caso K4: `20112ed9b9fa69d817a32d1e56a903ebc03dcb4387caea4e7ae341c85eb38596`.
Input efetivo K4:
`f6568f2b8441fd06dbc39744fe4ff48904d56d2c66aa4d2ba2ffa1073e0c793e`.
Baseline cronológica e3466e4c e cronologia a4b5cb92 mantidas.

## Resultado e parada

Gurobi 14.0.0 reporta OPTIMAL sob MIPGap nativo 0,0001. Objetivo
R$ 383.452.651.898,3524; limite R$ 383.436.486.561,9271; gap relativo
0,00004215732071551342, ou 0,00421573%. Sem censura por tempo.
Validação independente existente accepted, zero verificações falhas,
tolerâncias absoluta 1e-5 e relativa 1e-8. Cobertura densa accepted, sem
omissões/extras/duplicados, segundo o relatório original. Residual máximo de
estoque 2,3283e-10 t; diferença de reconstrução do objetivo R$ 0,00201416015625,
dentro das tolerâncias. Reutilizada essa validação, sem replay integral.

| K | Atendimento doméstico | Demanda não atendida (t) | Estática emergencial (t-período) | Satisfatório |
| --- | ---: | ---: | ---: | --- |
| 1 | 90,787724% | 62.432.738,8730 | 27.184.975,9402 | Não |
| 2 | 95,685817% | 29.237.756,0679 | 14.227.846,3252 | Não |
| 3 | 100% | 0 | 4.239.442,5743 | Não |
| 4 | 100% | 0 | 0 | Sim |

No K4 as quatro folgas declaradas e seus custos são zero. Resíduos físicos
acumulados: demanda 3,90e-9 t; estática 2,55e-11 t-período; recepção
4,31e-10 t; expedição 6,55e-10 t. Todos abaixo do limiar 1,00000001e-5,
sem relaxar critérios ou substituir valores materiais por zero. Atendimento
doméstico reportado 100%. O objetivo é custo total sem penalidades positivas
neste retorno, sob as hipóteses de custos dos dados, não uma calibração empírica.
Da solução K3 para K4, objetivo penalizado cai 34,8831%; a comparação inclui
eliminação da penalidade estática de K3, não apenas economia de operação.

## Continuidade STO e organização do resultado

STO/K1 2305292 permanece RUNNING no último relato em 00:57:37.
Não inferir seu resultado ou antecipar seu K2. A seção 4.4 da
[receita v2](../mvp3_single_case_v2_manual_20261201.md) fornece coleta STO/K1
fixada no job 2305292, somente após término. Não requer solver ou nova licença.
STO seguirá sua própria sequência K1..6, parando no primeiro satisfatório.

O ledger DET pode mostrar STO active/K1 sem recibos porque não é inventário
global de jobs. Igualmente, um retorno STO com snapshot antigo DET não deve
reabrir o modo DET já satisfeito. Resultados de cada modo são consolidados
sem reescrever seus ledgers originais. Resumo científico:
[estado das referências](../evidence/mvp3_reference_status_20261201.json).
Recibo completo da análise:
[DET/K4](../evidence/mvp3_det_k4_v2_2305484_review_20261201.json).

Manter pacote v2 e verificações anteriores, sem requalificação ou reconstrução.
Nenhum P1–P8 ou outra população foi iniciado. Até cinco jobs Agro/dez globais
continua sendo teto, não motivo para executar DET/K5/K6. Não há erro Gurobi
a repetir neste resultado. PR167 segue integrada em develop d0692bbc,
sem novo merge; código incremental/pacote v2 permanecem preservados.

Tempos K4: construção 26,003 s; otimização medida 159,972 s; runtime nativo
159,337 s; extração 6,586 s; wall 219,734 s; Slurm 226 s. Root 32 CPUs,
step 64 no accounting; log informa 32 threads. MaxRSS step 5.553.948 K;
pico solver 4,968 GB decimais, escopos distintos. Aviso de bounds grandes
preservado, sem status NUMERIC ou falha primal reportada.

Análise de recibos pequenos/metadados por janela limitada; vetores de
312.548.851 bytes preservados no arquivo original. Somente análise e
documentação local, sem nova otimização, replay completo, acesso ao NPAD,
submissão, alteração de código/pacote, commit/push/CI ou merge pelo agente.
