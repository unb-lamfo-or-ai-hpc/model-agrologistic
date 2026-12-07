# STO/K1 terminal; coleta K2 e lançamentos K3/K4 preparados — 01/12/2026

Novo sacct fornecido pelo pesquisador confirma STO/P0/K1 2305292
COMPLETED/0:0 em 01:11:58 (4.318 s) nos quatro registros. Root/batch/extern
32 CPUs, step 64 CPUs. MaxRSS: step 79.061.568 K, batch 12.348 K,
extern 928 K. Isso encerra o estado RUNNING, não certifica resultado científico.

O pesquisador solicitou coleta STO/K2 e execução STO/K3 e K4. Foram preparadas
as receitas completas, sem executá-las. O job 2305292 continua identificado
como STO/K1 pelos recibos anteriores, não K2. Nenhum recibo/resultado K2 foi
fornecido. Busca local na pasta OneDrive encontrou somente o arquivo STO v1,
sem retorno STO v2 disponível para análise nesta etapa.

[Guia solicitado](../mvp3_sto_k2_k3_k4_manual_20261201.md):

1. Coleta terminal STO/K1 fixada no job conhecido 2305292.
2. Coleta STO/K2 usando job-P0-sto-K2.txt, se já existir.
3. Submissão manual STO/K3 com ledger STO/K2.
4. Submissão manual STO/K4 com ledger STO/K3, após resultado K3.
5. Submissão manual STO/K2 caso ainda não exista, após analisar K1 e somente
   se seu ledger indicar active/next_K=2.

Antes de cada nova submissão, a receita reutiliza case_state do lançador
congelado para confirmar o próximo K do modo STO, em leitura no login, sem
engine/licença. O launcher ainda fará seus próprios checks no compute.
Não submeter se o ledger estiver ausente, indicar outro próximo K ou estiver
satisfied/held/exhausted. Não iniciar K3/K4 em paralelo entre si, pois o segundo
depende do resultado do primeiro pelo protocolo de parada. Esta condição é
científica; a antiga espera por STO/licença presumida permanece revogada.

Mesmos stage/pacote v2, ambiente, recursos e licença apenas no filho. Até
cinco jobs Agro e dez globais continua como teto, sem exigir preencher vagas.
Erros Gurobi permitem nova tentativa manual com saída/recibo novos, preservando
a anterior; nenhum loop automático. Não reescrever ou repetir tentativas válidas.

DET/P0 permanece satisfied/K_ref=4/next_K=null. A análise de STO não reabre
DET com um snapshot antigo no ledger independente. Não houve novo resultado
STO, K_ref_STO, execução K2/K3/K4 ou job adicional inferido nesta etapa.
PR167 permanece integrada; nenhum solver, ação no NPAD, alteração do pacote,
commit/push/CI ou merge pelo agente. Somente preparação e documentação local.
