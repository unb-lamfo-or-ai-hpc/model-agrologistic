# PR168 — correção proporcional dos testes de importação — 03/12/2026

CI inicial no head36d2567: analytical,Pyomo e SCIP passaram; Quality/Scalar
falharam nos mesmos13asserts dos testes novos que exigiam ausência global de
`gurobipy` em sys.modules. A suíte completa já carregava esse módulo em outros
testes. Quality tinha2734passed/78skipped;Scalar2830passed,além de409passed
no bloco nativo separado. Não houve falha numérica relatada nesses13casos.

Os testes agora bloqueiam novas importações nativas durante sua própria
execução, mesmo quando o módulo já está em cache. Duas regressões colocam
um objeto sintético em sys.modules e confirmam preflight sem solver e rejeição
de nova tentativa de importação. Não remover checks, ignorar falhas, alterar
parâmetros científicos, repetir resultados ou requalificar S1-Q por isso.

A correção altera somente testes e este registro. Fonte científica6426d1b7,
casos, vetores e originais permanecem iguais. O novo head requer CI própria.
PR169 editorial permanece Draft dependente; não apagar o branch-base antes
de seu retarget para develop após o merge funcional. Não foi feito merge.
