# Retomada: STO/K4 satisfatório; referências DET/STO encerradas — 02/12/2026

O pesquisador retomou explicitamente e solicitou análise do retorno e preparo
da continuidade com autonomia, preservando tentativas anteriores e sem merge.
A pausa de `20261202_pause_sto_K4_2307824_running.md` está encerrada como
estado de trabalho; seu registro permanece como histórico. Nenhuma execução
científica nova foi realizada pelo agente.

## Retorno aceito

Job real **2307824**, STO/P0/K4, população215, fonte científica v2
`6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b`.
Archive original `mvp3-P0-sto-K4-results-v2-m384-terminal.tgz`, SHA-256
`d3c3daf569db1aaccec959e68910a3e8c26ed3888e12f212c59c7c2f010a8c69`,
50.826.351bytes, conferido sem alteração. Request/caso/calendário corrigido,
baseline e recibos K1–K3 correspondem ao experimento preparado.

| Indicador | STO/P0/K4 |
|---|---:|
| Estado nativo | OPTIMAL sob tolerâncias |
| Objetivo | R$388.746.932.328,7615 |
| Limite inferior | R$388.732.458.822,4710 |
| Gap relativo em porcentagem | 0,0037231178% |
| Validação independente original | accepted; zero falhas |
| Atendimento doméstico | 100% em todos os nove cenários |
| Falta / excesso estático / emergência de recepção / expedição | zero dentro da tolerância, em cada cenário |
| Critério S1-I | satisfatório |
| Ledger STO | satisfied / K_ref=4 / next_K=null |

As quantidades declaradas das quatro componentes são zero. Resíduos físicos
reconstruídos máximos são, respectivamente,4,101e-9t,5,821e-11t-período,
5,020e-10t e9,168e-10t, abaixo do limiar fixo1,00000001e-5. Mantidas
tolerâncias absoluta1e-5 e relativa1e-8. O custo econômico reconstruído
é R$388.746.932.328,7725; diferença de arredondamento de R$0,011 frente ao
objetivo não representa penalidade positiva ou inconsistência material.

Root/batch/extern/step COMPLETED/0:0. Tempo Slurm00:50:41 (step00:50:40),
intel-512/r1i3n12,384G,32CPUs no root e64 no step. MaxRSS do step
41.960.596KiB=40,0167GiB. Pico informado pelo Gurobi42,6648GB decimais;
essas medidas têm escopos distintos. Tempo nativo2452,8961s. O menor uso de
memória deste caso não justifica reduzir os384GiB planejados dos próximos
STO: K2 já exigiu aproximadamente265GiB. Não inferir desempenho comparável
entre nós, casos ou projetos.

A revisão local conferiu SHA, recibos, cobertura completa dos vetores,
certificado original, somas físicas/econômicas e ledger selado. Reutilizou a
validação independente concludente da própria execução; não repetiu toda a
validação vetorial, qualificação S1-Q ou otimização. As contas de políticas
abaixo leram os fluxos originais em streaming sem carregar o JSON de3,49GB.

## Encerramento de S2-A

**DET e STO têm K_ref=4. Não executar K5/K6 em nenhum modo.** K4 é o primeiro
inteiro observado satisfatório da sequência1,2,3,4, sob o solver e tolerâncias
congelados; não é prova de impossibilidade física absoluta em K menores.
O snapshot DET antigo no ledger STO não reabre DET. Mantidos os ledgers
originais separados; o resumo entre modos não é um novo ledger executável.

São oito casos científicos P0 válidos (quatro por modo), mais a tentativa
STO/K2 OOM2305552 preservada. K2 retry2306130, K32306597, K42307824,
originais v1/v2 e demais tentativas permanecem intactos.2307823 foi test-only.
Nunca repetir o início consumido2307824. PR167 já integrada em develop
(`d0692bbc656b77c9bb39d6dc98be00f2d3e58201`); nenhum novo merge autorizado.

## Continuidade preparada

Contagem original por produto/cenário:2linhas DET e18linhas STO;β90% e95%
atendidos por P0 em todas elas. Reutilizar o vetor como testemunho dos
perfis P1/P2, com origem explícita e sem inventar novo solve. Como a função
objetivo permanece igual e apenas se acrescentam restrições, o limite
inferior P0 continua válido para esses perfis; junto com o vetor factível,
fornece intervalo de qualidade, sem afirmar ótimo exato nem efeito causal
de β exatamente nulo.

α60% é violado pela soja DET e em6dos9cenários de soja STO;α50% é violado
pela soja DET e em todos os9cenários de soja STO. Milho não viola esses
tetos em P0. Máximos exportação/oferta: DET63,2041%;STO69,6034%.
Portanto a próxima janela proposta tem quatro casos novos, todos em K4:
DET/P3,DET/P4,STO/P3,STO/P4. Não se altera o perfil científico; reduz-se
somente a computação redundante. Após esses retornos, conferir os pisos β
nos vetores e executar perfis combinados apenas quando necessário.

Código e comandos manuais próprios foram preparados sem alterar o núcleo
científico v2, entradas ou saídas P0. Não há jobs novos submetidos, CI, push,
commit, merge, importação nativa ou solver local. A janela exige autorização
própria de execução científica CLI e controle manual do pesquisador no NPAD;
o pedido atual de análise/preparo não consome nem presume essa autorização.

Verificações direcionadas:11testes sem solver passaram; Ruff passou; ambos
os scripts Bash passaram `bash -n`, sem executar seus comandos. Conferidos
manifesto, hashes do pacote, referências encerradas e contas por produto/cenário.
Pacote final `output/mvp3-policy-entry-20261202-v1.zip`,6.846bytes, SHA-256
`16b4f3ed6d57d4d5a2bd7824d647636a3156d926b9e7194731d7815927da1587`.
Entrada nova usa fonte/dados v2 existentes no NPAD e não altera os ledgers.

Evidências e plano:

- `docs/evidence/mvp3_sto_k4_mem384_2307824_review_20261202.json`
- `docs/evidence/mvp3_reference_alpha_beta_accounting_20261202.json`
- `docs/evidence/mvp3_reference_status_20261201.json`
- `docs/mvp3_stageB_policy_continuation_20261202.md`
- `docs/mvp3_policy_manual_20261202.md`

Apresentação de14/12 em español ES: atualizar futuramente o corte com as
referências aceitas e os resultados α/β efetivamente disponíveis. Não
preencher resultados pendentes, não converter a diferença DET/STO em VSS/EVPI.
