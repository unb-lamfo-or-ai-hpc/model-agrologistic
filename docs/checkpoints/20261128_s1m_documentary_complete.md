# S1-M concluída documentalmente — 28/11/2026

## Autorização e resultado

O pesquisador autorizou concluir a S1-M com autonomia, verificar dados sobre
ativação, tolerâncias e K e registrar documentos quando o ambiente respondesse,
sem otimização, HPC ou merge. Determinou ainda recepção/expedição vinculadas à
existência de capacidade estática e K=1,2,3,4,5,6 com parada no primeiro sucesso.

O ambiente voltou a responder. A [especificação E1–E10](../mvp3_s1m_specification_20261128.md),
o [planejamento de sprints/PRs](../mvp3_sprints_prs_20261128.md), a
[auditoria de dados](../evidence/mvp3_s1m_data_audit_20261128.json) e o
[protocolo documental JSON](../evidence/mvp3_s1m_sequential_protocol_20261128.json)
estão registrados localmente. A S1-M está concluída **como especificação**, sem
qualificação da nova formulação, execução admitida ou aprovação de implementação
inferida desse encerramento.

## Conclusões verificadas e escolhas documentadas

- Os hashes dos dois workbooks v2 coincidem com a qualificação de 24/11.
  Leitura sem alteração/recalculo; não houve auditoria de coordenadas cancelada.
- h215 tem 146 existentes com capacidade estática positiva e 69 candidatos com
  capacidade inicial estática/recepção/expedição zero. Não há mínimo industrial
  de instalação declarado. Abertura binária isolada não habilita uma instalação.
- O vínculo proposto usa disponibilidade acumulada e reforços lineares
  `k_ref*q <= B*k` para as três folgas físicas, com referência fixa em K=1.
  Há prova por dominância para preservar um ótimo sob os coeficientes congelados,
  não identidade de todo o conjunto viável original. As hipóteses e o alcance
  são explícitos na especificação e devem ser revalidados antes da implementação.
  Não se inventou módulo mínimo ou binário adicional de emergência.
- Recepção e expedição emergenciais são excessos penalizados em site habilitado,
  não capacidade instalada. Ambas custam juntas 90.000 BRL/t, igual à falta,
  antes de custos adicionais: emergência não é automaticamente vantajosa.
- O aceite de zero usa a=1e-5, r=1e-8, comparações contra zero e somas por cenário
  sem compensação por resíduos negativos. Vetores densos e valores brutos são
  preservados. Nova formulação e regra agregada ainda exigem qualificação pública.
- Sem solver, a condição necessária de recepção já exclui todas as penalidades
  nulas em K=1: no pico de março/2025, mesmo o limite otimista fica aquém da oferta.
  K necessário >=1,1225408417 no DET e >=1,3536788205 no STO de oferta alta.
  Isso não é INFEASIBLE da formulação penalizada nem prova suficiência de K=2.
- Protocolo inteiro crescente, parada por modo no primeiro satisfatório e sem
  execução de seus K superiores. Se referências diferirem, não continuar o modo
  encerrado para forçar K comum. Sem refinamento ou ampliação automática além de 6.
- Até 12 casos A e, se admitidos, 16 B; teto combinado de 28 casos, 224 horas
  nativas e 336 horas de alocação. Não é quantidade obrigatória ou autorização.
- P0 sem falta já fornece testemunha de viabilidade para P1/P2 (beta isolado),
  sujeita a revalidação; não é nova execução nem comprovação de ótimo econômico.

## Continuação e preservação

Próximo escopo proposto: S1-I, com implementação coerente de dados, formulação,
extração e validador; depois S1-Q e S1-O. Não iniciados nesta etapa. A apresentação
continua adiada; plano TeX EN Rev4 e catálogos históricos foram preservados,
com substituições metodológicas especificadas em documento novo, sem PDF/editorial.

PR167 e o runtime histórico 74ba024 permanecem preservados. Os 32 controles
públicos v4 continuam qualificação da fonte antiga; não qualificam os novos
reforços, qH, memória de produção, capacidade de licença ou ambiente NPAD.
V1/v2/v3/v4 permanecem com seus resultados e inícios consumidos, sem repetição.

Nenhuma otimização, importação de módulo de solver, teste de otimização, HPC,
alteração de fonte de produção/dataset/workbook, atualização remota de PR, CI,
commit, push, merge ou publicação. As verificações desta etapa são leitura,
aritmética, integridade, coerência documental e preservação de hashes.

Este estado sucede os checkpoints de recebimento e de início, que permanecem
históricos. Nenhum K_ref foi observado. Nenhuma aprovação futura é presumida.
