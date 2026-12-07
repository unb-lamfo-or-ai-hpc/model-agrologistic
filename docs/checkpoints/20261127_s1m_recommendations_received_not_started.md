# MVP3.0 — recomendações recebidas; S1-M não iniciada

Data do registro: 27/11/2026 (America/Sao_Paulo).

## Instrução vigente do pesquisador

> Ainda não inicie a S1-M. Registre apenas as recomendações anexas do chat
> 01.01 no checkpoint para sua posterior análise crítica no prosseguimento
> com a S1-M.

Este checkpoint registra o recebimento de recomendações, sem iniciar a S1-M,
produzir seus entregáveis ou realizar a análise crítica reservada à continuação.
As expressões de aprovação e continuidade presentes no documento de origem
são recomendações daquele chat, não uma autorização de implementação ou execução
concedida pelo pesquisador nesta solicitação.

## Fonte preservada

- Título: **Agrologistic MVP3.0 — Decisões científicas para encerramento da S1-M**.
- Origem informada pelo pesquisador: chat 01.01.
- Anexo recebido: `C:\Users\cvict\.codex\attachments\5a043b7c-cba7-4f10-92f0-69f6051ce448\Texto colado.txt`.
- [Cópia integral original](../evidence/mvp3_s1m_recommendations_20261127_original.txt),
  preservada byte a byte, incluindo redação, fórmulas e formatação recebidas.
- SHA-256 do anexo e da cópia:
  `efa0f45fda4e57fef394e13a0b24249846e18a0c680e79ad7d4e202f9fd2f190`.

O resumo abaixo serve à localização das recomendações. Em caso de dúvida de
redação ou escopo, consultar a cópia integral; o resumo não substitui a fonte.

## Recomendações recebidas para análise futura

Todos os itens abaixo têm o estado **recebido; análise crítica futura pendente**.
Não constituem decisões implementadas nem resultados experimentais.

| Identificador da fonte | Recomendação registrada |
| --- | --- |
| S1M-01 — Folga | Uma única formulação experimental com expedição penalizada; `lambda_H = 45.000 BRL/t`. Existentes podem utilizar a folga; candidatos somente quando ativados e com capacidade física positiva instalada. Especificar vínculo linear válido sem limites arbitrários. Preservar massa e proibir operações em instalações fechadas. A folga identifica necessidade adicional, sem atestar disponibilidade física. Não criar uma segunda campanha com expedição rígida; preservar a formulação histórica documentalmente. |
| S1M-02 — Resíduos | Buscar zero nas quatro penalidades dentro das tolerâncias numéricas qualificadas, sem percentuais de falta como substituto de zero. Priorizar demanda doméstica, examinando produto, cenário e distribuição mensal; decompor armazenagem, recepção e expedição em suas unidades. Resíduos materiais não são plenamente satisfatórios, e a ausência de penalidade zero não implica fracasso de toda a pesquisa. |
| S1M-03 — Qualidade | Exigir validação independente; não exigir antecipadamente gap de 0,01% para reconhecer um plano admissível. Registrar os níveis de 10%, 5%, 1% e 0,01% como qualidade do objetivo total. Distinguir existência de um plano validado, ótimo certificado e mínimo global de K. Definir a referência pelo menor K investigado que produza um plano validado com resíduos nulos; preservar a censura e a classificação dos encerramentos. |
| S1M-04 — K adaptativo | Referência própria da nova formulação em K=1; sondagem proposta em K=3, 4 e 6; até dois valores intermediários adicionais por modo, conforme a seção 4 da fonte. K=6 é limite inicial: parar e diagnosticar antes de propor nova faixa. Os valores são proposta de sondagem, sujeita a exame de admissibilidade, não estimativa empírica de K_ref. Não usar busca binária nem presumir monotonicidade das penalidades. |
| S1M-05 — DET/STO | Investigar os mesmos níveis iniciais nos dois modos e identificar separadamente os níveis satisfatórios. Priorizar o menor K comum investigado que passe nos dois modos, inclusive para a Etapa B. Se não existir referência comum satisfatória, preservar os resultados separados e explicitar a limitação de comparabilidade; K comum não elimina diferenças dos dados DET/STO. |
| S1M-06 — Eficiência | Propor dominância empírica por custo econômico menor, serviço doméstico maior e penalidades de capacidade menores. Estas últimas somam armazenagem, recepção e expedição, excluindo a penalidade de demanda para reduzir redundância com serviço. K, alpha e beta identificam políticas; investimento e exportação permanecem interpretativos, sem preferência automática por valores maiores. Preservar o objetivo escalar e não reivindicar fronteira global de Pareto. |

A fonte também recomenda combinar gráficos custo–serviço, mapas de calor por
`(K, alpha)` e representações de investimentos e exportações. Essas recomendações
ficam apenas registradas; nenhuma figura ou apresentação será preparada agora.

## Retomada futura

O planejamento discutido anteriormente e o mandato **AGRO-MVP3-S1M-20261127 —
REVISÃO 3** constituem contexto, sem constituir autorização para iniciar a S1-M.
O próximo prosseguimento dependerá de instrução explícita do pesquisador.

Quando autorizado, consultar esta fonte integral e a Revisão 3 antes de realizar
a análise crítica e concluir a especificação, os vínculos de ativação e o
orçamento finito. Eventuais divergências devem ser avaliadas nessa continuação;
este registro não as resolve nem altera o planejamento metodológico oficial.

## Estado preservado e limites

- **S1-M não iniciada.** Nenhuma decisão de aprovação das seis recomendações foi
  inferida do pedido de registro.
- PR167 e seus resultados históricos permanecem preservados; este checkpoint
  não altera seu estado nem transfere a qualificação da formulação histórica
  para a formulação proposta.
- Permanecem preservados o runtime qualificado `74ba024`, os 32 controles
  públicos v4 aceitos e as tentativas v1/v2/v3, sem repetição de qualquer início.
- Nenhuma alteração em código, datasets, workbooks, plano metodológico,
  manuscritos ou apresentações; nenhuma implementação, otimização, teste de
  otimização, execução HPC, CI remota, publicação ou merge por este registro.
- Somente o checkpoint, a cópia da fonte e o apontador em `PROJECT_STATE.md`
  integram o registro local. Sem commit, push ou atualização remota de PR.

O [checkpoint v4 anterior](20261126_s1_native_public_v4_accepted.md) permanece
como evidência histórica. Sua orientação de continuação não deve ser interpretada
como autorização para ultrapassar o atual pedido restrito de registro.
