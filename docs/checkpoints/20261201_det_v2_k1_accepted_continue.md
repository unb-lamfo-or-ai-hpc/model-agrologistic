# DET v2/K1 analisado: cronologia confirmada, não satisfatório — 01/12/2026

O pesquisador entregou o retorno terminal do job 2305143 na pasta OneDrive
habitual. SHA-256 local conferido:
`450b5875432e198222ccbbd8f26dadef3392bc43c66ec4cb535573d194ee295f`.
Arquivo `mvp3-P0-det-K1-results-v2-terminal.tgz`, 5.621.095 bytes,
preservado sem modificação. Todos os quatro registros Slurm COMPLETED/0:0,
elapsed 213 s. A identidade agora está confirmada no request: DET/P0/K1,
população 215, fonte v2 6426d1b7, diretório v2, sem ledger anterior.

## Cronologia e aceite da solução

chronology.json é idêntico ao relatório preparado localmente para os dados
reais. Seus 60 meses são consecutivos de 2021-01 a 2025-12; as quatro inversões
foram removidas. O relatório também consta nos metadados do resultado.
O case.json usa a mesma ordem nos limites cumulativos e coincide com a identidade
de caso preparada antes da execução. Fonte, baseline corrigida, caso e ledger
estão consistentes. Não há nova alteração dos dados ou da formulação nesta coleta.

Baseline corrigida:
`e3466e4c63f1d876a68e550a28f764f7b5c40983c0a33b43d5c165ac070c1c8b`.
Caso:
`d21095320bcb49c497b8560322a850488e8ed8a8dc9a9e6065cd5e165644b8fd`.
Cronologia:
`a4b5cb924e35870adc18b640cac0e9c3f57bd06cb9be4df831c9e0b60fda3533`.

Gurobi 14.0.0 reportou OPTIMAL sob tolerâncias, MIPGap configurado nativo
0,0001. Objetivo R$ 10.954.343.102.787,371; limite R$ 10.954.180.094.573,238;
gap relativo 0,000014880692762976768, ou aproximadamente 0,00148807%.
Não é ótimo exato nem retorno censurado por tempo.

Validação independente existente: accepted, zero verificações falhas,
tolerâncias absoluta 1e-5 e relativa 1e-8. Cobertura densa reportada accepted,
sem omissões, extras ou duplicados nos 1.506.720 fluxos e demais vetores.
O digest do relatório coincide com o registrado no ledger; o hash do ledger
e a igualdade de summary/terminal/continuação também foram conferidos.
O maior residual de balanço de estoque reportado é 2,3283e-10 t;
reconstrução do objetivo difere em R$ 0,015625, dentro das tolerâncias vigentes.

Reutilizou-se essa validação do retorno, sem replay integral ou nova otimização.
Foram lidos todos os recibos pequenos, log, case e metadados do resultado por
janela limitada; o JSON de vetores completo tem 312.572.481 bytes e permanece
preservado no arquivo original. Não se afirma uma segunda auditoria dos vetores.
Evidência: [recibo DET v2](../evidence/mvp3_det_k1_v2_2305143_review_20261201.json).

## Critério de satisfação e decisão de K

| Componente | Quantidade física acumulada | Unidade |
| --- | ---: | --- |
| Demanda doméstica não atendida | 62.432.738,8730 | t |
| Capacidade estática emergencial | 27.184.975,9402 | t-período |
| Recepção emergencial | 57.340.372,3621 | t |
| Expedição emergencial | 25.509.259,7833 | t |

Atendimento doméstico: 90,787724%. As quatro quantidades excedem amplamente
o limiar de zeragem 1,00000001e-5. Portanto a solução é aceita como solução
do modelo penalizado, mas **não é satisfatória** para selecionar a referência.
Isso não prova inviabilidade de um modelo com proibição das folgas: não foi
resolvido um problema separado de viabilidade sem penalidades.

O ledger v2 preservado indica DET active, next_K=2, K_ref=null. DET/K2 é o
próximo nível sequencial elegível com esse próprio ledger. Não saltar K,
trocar tolerâncias/penalidades ou usar ledger v1. Os modos continuam
independentes: STO v2/K1 ainda não tem submissão/resultado reportado.

Comparação apenas diagnóstica com o DET v1 preservado: objetivo do caso
corrigido 1,4263% menor; demanda não atendida 3.388.702,9043 t menor;
atendimento 0,5000 ponto percentual maior. São instâncias com predecessores
distintos, não um ganho de método, resultado de sensibilidade econômica ou
comparação de desempenho. As conclusões da pesquisa passam a usar o calendário
corrigido. Nenhum efeito sobre STO v2 pode ser inferido antes do seu retorno.

## Continuidade pronta para execução humana

Manter o mesmo pacote v2, sem reconstrução nem nova qualificação pública.
O próximo STO manual é P0/K1, pela seção 5 da receita v2. DET admite P0/K2,
com o ledger específico abaixo, pela nova seção 6 da mesma receita:

```text
/home/vrrcelestino/model-agrologistic-mvp30/mvp3-results-20261201-v2/P0-det-K1/ledger.json
```

[Comandos completos](../mvp3_single_case_v2_manual_20261201.md).
As duas receitas são independentes e não iniciam o outro modo nem o próximo K.
Nenhuma execução foi realizada pelo agente. Manter parada de cada modo no
primeiro satisfatório validado e não repetir o job 2305143 consumido.

Recursos do retorno: root 32 CPUs; step 64 CPUs no accounting; afinidade 32,
log nativo informa 32 threads. MaxRSS amostrado do step 5.691.700 K.
Tempos: construção 26,175 s; otimização medida 147,034 s; runtime nativo
146,384 s; extração 6,565 s; wall do lançador 206,644 s; Slurm 213 s.
O aviso de bounds grandes permanece no log, sem status NUMERIC ou falha
primal reportada. Não alterar Method/Threads/Seed/MIPGap ou recursos por isso.

PR167 continua integrada em develop no commit d0692bbc. Originais, v1, pacote
v2 e verificações anteriores permanecem intactos. Nesta etapa: leitura local,
análise e documentação; sem solver, novos testes, alterações de código/pacote,
acesso ao NPAD, submissão, commit/push/CI ou merge pelo agente.
