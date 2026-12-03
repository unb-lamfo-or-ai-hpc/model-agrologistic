# PR167 pronta para revisão e decisão de merge — 01/12/2026

PR: https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/167
Head: `8c7508112495a17a4f569a4f96d1dd4d585c42bc`.
Base develop: `22fd493fd74f99320b9f2757d9c4927ffb7551bc`.
Estado observado: aberta, Ready (não Draft), sem merge; dez commits.

S1-M/I/Q foi consolidada na própria PR sob o contrato acadêmico, preservando
os sete commits anteriores e todos os originais/v1–v4. Commit901a901 incorpora
implementação, especificação e evidências; 79a2913 e 8c75081 corrigem apenas
dependências históricas de CI e seu registro. Os 60 arquivos de runtime
coincidem com a fonte aceita do NPAD2303214; equações, tolerâncias e parâmetros
não foram alterados nesta retomada. A correção de portabilidade está em teste
mockado, com23 verificações locais aprovadas. Ruff pertinente passou.

## CI do head final

Todos os seis workflows terminaram com sucesso no head8c75081:

- [Quality](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967194): 2689 passed / 78 skips opcionais esperados neste perfil; build aprovado.
- [Scalar R1](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967392): 2785 passed / zero failures, errors ou skips no gate completo; subconjunto prévio409 passed.
- [Pyomo](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967373): success.
- [SCIP](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967476): success.
- [Resources](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967661): success.
- [Effective data](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/actions/runs/46632967396): success segundo o roteamento existente; não significa uma nova execução da coorte NPAD.

Quality e Scalar R1 usam Gurobi13.0.3 para reproduzir contratos MVP2 que exigem
essa versão. O ambiente local e o NPAD não foram modificados; a evidência
numérica MVP3 continua a coorte original de Gurobi14. Não se relaxaram testes,
tolerâncias, o gate de zero skips ou proteções do repositório. As primeiras
falhas de versão e seus logs permanecem no GitHub, sem apagar tentativas.

## Próximo passo e limites

Solicitar aprovação explícita para merge deste head. Não efetuar merge por
inferência da autonomia concedida. A [continuidade mínima](../mvp3_results_continuation_20261201.md)
é preparar uma entrada científica de caso único P0/K1 DET/STO, reutilizando
derivação, solver e validador existentes, e apresentar os comandos humanos NPAD
antes da decisão de execução. O runtime atual ainda retém a barreira geral
S1-I: esta PR consolidada não é um comando científico já liberado.

Depois de cada resultado, seguir K2..6 somente para modos ativos e parar cada
modo no primeiro satisfatório validado. Sem sprint/PR de endurecimento
operacional obrigatório; medir recursos apenas para sustentar as conclusões
que deles dependam. Ainda não existe K_ref real.

Não houve nova qualificação no NPAD, campanha h215, modificação de dados ou
merge. CI existente rodou fixtures públicas de software. Este checkpoint e
seu recibo JSON são registros locais pós-CI, sem novo commit que reabra os
checks do head já aprovado.
