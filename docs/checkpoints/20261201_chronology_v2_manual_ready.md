# Cronologia DET/STO corrigida; pacote v2 pronto — 01/12/2026

O pesquisador autorizou a correção temporal, testes locais sem solver e preparo
do pacote/comandos para execução manual no NPAD, sem merge. Mantém-se o contrato
acadêmico: resolver a inconsistência científica concreta, sem repetir a coorte
S1-Q nem introduzir uma nova sprint de qualificação operacional.

## Correção entregue

`src/logic/mvp3_chronology.py` cria uma derivação explícita em memória a partir
da baseline neutra original selada. Exige meses YYYY-MM únicos e consecutivos,
ordena os 60 períodos de janeiro/2021 a dezembro/2025 e recalcula a identidade
dos inputs com a ordem corrigida. Não preenche meses nem inventa quantidades.
O relatório registra ambas as ordens, as quatro inversões removidas, a identidade
original, a corrigida e seu próprio hash. O estoque inicial original antecede
janeiro/2021. O primeiro e último mês já eram esses no v1.

O lançador chama essa derivação após carregar o bundle original e antes de
`prepare_case`. Assim, limites cumulativos e predecessores de estoque passam
a usar o calendário correto. `chronology.json` acompanha cada saída; o summary
e o resultado completo também identificam a derivação. P0 e K são aplicados
depois da correção, uma única vez. Não há ordenação silenciosa no loader
histórico nem alteração de todos os casos antigos do repositório.

Foram preservados todos os campos de dados fora de períodos/metadados: valores,
chaves, probabilidades, unidades, rede/OSRM, parâmetros, custos e inventário
inicial. Os 56 módulos científicos originais do pacote v1 continuam byte a
byte iguais; foi adicionado um módulo. O builder matemático e o validador não
foram alterados. Não foram mudadas penalidades, tolerâncias, β/α/K ou recursos.
O novo fingerprint de fonte e a baseline corrigida impedem continuar ledger v1.

Identidades das baselines corrigidas:

- DET: `e3466e4c63f1d876a68e550a28f764f7b5c40983c0a33b43d5c165ac070c1c8b`.
- STO: `44f9c67270be5c4446c2355ad61ef89b16e6ec7fbed137f932fff4b0eab151ed`.

## Verificação local proporcional

Passaram 34 testes finais, zero falhas/erros/skips, em 35,30 s, com importação
de gurobipy/HiGHS/SCIP/CPLEX bloqueada. Os testes incluem preservação do original,
recusa de meses inválidos/ausentes/duplicados, coeficientes do predecessor no
builder simbólico, balanço com estoque positivo na virada do ano, recálculo dos
limites cumulativos, exportação da cronologia pelo lançador e rejeição de ledger
v1. O teste de balanço mostra que os mesmos vetores corretos falham com a ordem
antiga; não pretende validar custos de um vetor deliberadamente modificado.

Os dados reais DET e STO do pacote v1 foram carregados e derivados localmente,
com preparo/verificação de P0/K1 sem construção de modelo nativo. Todos os
limites cumulativos foram calculados independentemente mês a mês, no cenário
DET e nos nove STO; todos os demais campos e metadados do original permaneceram
intactos. A soma independente usa as tolerâncias existentes, sem relaxá-las.
Ruff, help do lançador, sintaxe do batch e dos cinco blocos Bash da receita
passaram. A tentativa inicial de Bash foi bloqueada pelo sandbox Windows;
a repetição autorizada foi exclusivamente `bash -n`, sem execução do batch.

Evidências:

- [Dados reais](../evidence/mvp3_chronology_real_inputs_20261201.json).
- [Pacote pronto](../evidence/mvp3_chronology_package_v2_20261201.json).
- XML local: `tmp/chronology-final-20261201.xml`.

## Pacote e comandos

Pacote privado: `tmp/mvp3-single-case-20261201-v2.zip`, 6.872.904 bytes,
68 membros. SHA-256:
`7b0451e945492b03f69970fd38908c081388a0b582db166eea71e45e78126e28`.
Fingerprint da fonte científica:
`6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b`.
O manifesto vincula os arquivos exatos. Os oito arquivos do bundle original
foram copiados byte a byte do ZIP v1 preservado; nada da licença foi incluído.
Código/data privados no ZIP continuam fora do Git público.

A [receita completa v2](../mvp3_single_case_v2_manual_20261201.md) cobre upload
MobaXterm, verificação, extração exclusiva, submissão DET/K1 uma vez, STO/K1
separado, acompanhamento e coleta terminal. Todos os novos diretórios estão
abaixo de `/home/vrrcelestino/model-agrologistic-mvp30`, com sufixo v2.
Não há upload/criação diretamente em `/home/vrrcelestino`. Mesmo ambiente
venv313_g14 e mesmos recursos/limites do v1. Licença apenas no filho Python.
O batch não informa account de grupo nem cria novos mecanismos de admissão.

## Originais, STO ainda em execução e continuidade

DET v1 2304980 permanece coletado e preservado, com sua validação original e
ressalva temporal. Não usar seus números como estimativa da instância corrigida.
Seu ledger active/next_K=2 permanece intacto, mas não deve alimentar o v2.

Último relato do pesquisador para STO v1 2304983: RUNNING em 00:11:15.
O arquivo `mvp3-P0-sto-K1-results.tgz` gerado nessa ocasião, SHA
`357fcfa1a0b236383c2367851d39194c2a6a5767ad9290087f04deb49c710d98`,
é snapshot parcial informado, não coleta terminal nem resultado analisado.
Não foi inspecionado localmente nesta preparação. A receita de coleta terminal
usa nome novo com versão e `terminal`, recusa job ativo e não sobrescreve esse
arquivo. Não cancelar, alterar, reiniciar ou ressubmeter 2304983.

Cada modo corrigido começa em K1; analisar o primeiro retorno corrigido antes
de avançar. Apenas active admite o próximo K sequencial, até 6; parar no
primeiro satisfatório validado. Satisfied/held/exhausted não avançam. Não há
resultado corrigido nem K_ref observado ainda. Uma execução v2 é uma nova
instância identificada, não repetição de claim v1 consumido.

PR167 continua integrada em develop no commit d0692bbc. A correção está no
checkout da branch codex/mvp3-single-case-20261201, com base local 775fa96,
e no snapshot exato do pacote v2, sem novo commit/push/CI/merge nesta entrega.
Checkout anterior, entradas originais, resultados e pacotes v1, S1-Q aceita
e tentativas históricas v1–v4 permanecem preservados. O agente não executou
solver, modelos numéricos ou comandos no NPAD.
