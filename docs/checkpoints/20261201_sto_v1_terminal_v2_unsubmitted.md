# STO v1 terminal analisado; v2 ainda não submetido — 01/12/2026

O pesquisador forneceu o retorno terminal STO/P0/K1, job 2304983, e confirmou
explicitamente que os casos v2 ainda não foram submetidos. Este registro
substitui o estado corrente RUNNING, sem reescrever os relatos históricos.

## Evidência recebida

Arquivo original recebido em
`C:\Users\cvict\OneDrive - unb.br\Posdoc\Temp Codex\model-agrologistic\mvp3-P0-sto-K1-results.tgz`.
SHA-256 local conferido:
`6aa44a5024c29a24639b69e113ae091318f9b6ecde417a74300ccac02e050308`.
Tamanho: 53.250.078 bytes. O arquivo permaneceu intacto durante a análise.
Na chegada ainda estava sendo gravado/bloqueado; a leitura posterior confirmou
o hash esperado e tamanho/mtime estáveis. Não se analisou a cópia incompleta.

O hash anterior 357fcfa1 identifica apenas o snapshot parcial informado durante
RUNNING. O pesquisador gerou o terminal no mesmo nome remoto e transferiu a
versão terminal. O hash/relato parcial permanece histórico; não se alega ter
uma segunda cópia local dos bytes desse snapshot parcial.

Foram lidos request, case, ledger, summary, terminal, eventos, log e accounting.
O result.json tem 3.487.247.257 bytes descompactados: seus metadados foram lidos
por uma janela limitada no final do membro, sem carregar os vetores completos
em memória. Reutilizou-se a validação independente já executada no NPAD, sem
repetir solver ou replay integral. O digest desse relatório coincide com o
recibo no ledger original; o digest do próprio ledger e a igualdade entre
summary/terminal/continuação também foram conferidos.

Recibo: [análise STO original](../evidence/mvp3_sto_k1_2304983_review_20261201.json).

## Resultado do caso v1, com ressalva temporal

Todos os quatro registros Slurm estão COMPLETED/0:0 em 49min36s (2.976 s).
Node r1i3n3; root 32 CPUs, step 64 CPUs no accounting. O request reporta
afinidade de 32 CPUs e o log nativo informa uso de 32 threads. MaxRSS do step:
41.494.688 K, medida amostrada. Não é necessário abrir uma nova qualificação
de recursos para classificar esse resultado.

Gurobi 14.0.0, status OPTIMAL sob MIPGap nativo 0,0001, quatro soluções
encontradas; não se trata de ótimo exato. Objetivo R$ 11.840.660.529.687,36;
limite R$ 11.840.496.091.413,361; gap relativo 0,00001388759297555748,
equivalente a aproximadamente 0,00138876%. Não houve censura por tempo.

Escopos temporais distintos: construção 248,155 s; trecho de otimização
2.412,267 s; runtime reportado pelo solver 2.406,112 s; extração 65,060 s;
wall do lançador 2.965,155 s; elapsed Slurm 2.976 s. Não equiparar essas
medidas nem usar DET versus STO como comparação controlada de desempenho.

O validador reportou accepted, zero verificações falhas, tolerância absoluta
1e-5 e relativa 1e-8. Cobertura densa accepted, sem registros faltantes,
extras ou duplicados, inclusive 13.560.480 fluxos, segundo o relatório original.
Não se repetiu a leitura/reconstrução completa desses fluxos nesta análise.
O log conserva avisos de bounds grandes e ajuste interno de Markowitz; não
houve status NUMERIC nem falha primal reportada. Nenhuma afinação foi aplicada.

As quatro penalidades são positivas em todos os nove cenários. Quantidades
esperadas, ponderadas pelas probabilidades originais de 1/9:

| Componente | Quantidade esperada acumulada | Unidade |
| --- | ---: | --- |
| Demanda doméstica não atendida | 62.732.001,2517 | t |
| Capacidade estática emergencial | 30.676.559,4908 | t-período |
| Recepção emergencial | 67.427.113,1918 | t |
| Expedição emergencial | 31.014.230,3343 | t |

Atendimento calculado como toneladas atendidas esperadas / demanda esperada:
90,7436%. Não é média simples das taxas percentuais de cenários. As taxas
individuais vão de 89,1002% (oferta baixa/demanda alta) a 93,2752% (oferta
alta/demanda baixa). Todos esses valores descrevem exclusivamente a instância
v1 com a sequência temporal incorreta.

O case.json confirma os mesmos quatro retornos no calendário da coleta DET,
em todos os cenários. O aceite do validador é relativo a essa ordem declarada;
não remove a ressalva científica já documentada. Preservar o resultado como
diagnóstico da instância v1, sem usá-lo como conclusão sobre o calendário
corrigido ou estimar o efeito da correção sem executá-la.

O ledger original indica active/next_K=2/K_ref=null, mas permanece preservado
sem continuação. Não executar K2 com o v1 nem reutilizar esse ledger no v2.
Não estimar VSS/EVPI ou alegar benefício do STO comparando apenas esses dois
objetivos v1; tal comparação não avalia a mesma decisão nas mesmas realizações.

## Continuidade preparada

Os dois casos v1 estão encerrados e analisados: DET 2304980 e STO 2304983.
Os casos corrigidos v2 estão preparados e **não submetidos**, conforme o relato
explícito do pesquisador. Nenhum job v2 ou resultado corrigido é inferido.

Manter o pacote v2 já entregue, SHA
`7b0451e945492b03f69970fd38908c081388a0b582db166eea71e45e78126e28`,
com os 34 testes locais sem solver e a verificação dos dois modos reais já
concluídos. Não é necessário reconstruir ou requalificar esse pacote por esta
coleta documental. Próximo caso manual: DET/P0/K1 corrigido; analisar o retorno
e depois STO/P0/K1 corrigido, em seus diretórios v2 e com ledgers novos.
K2..6 seguem por modo apenas se active, parando no primeiro satisfatório validado.

[Comandos completos v2](../mvp3_single_case_v2_manual_20261201.md).
PR167 permanece integrada em develop no commit d0692bbc; nenhum novo merge.
O código/pacote v2 e todos os originais permanecem intactos nesta coleta.
Somente leitura e registro documental local: sem solver, testes novos, alteração
de parâmetros, commit/push/CI, submissão, acesso ao NPAD ou merge pelo agente.
