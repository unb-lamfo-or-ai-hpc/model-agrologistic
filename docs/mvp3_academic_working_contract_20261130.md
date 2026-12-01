# MVP3.0 — contrato de trabalho para um MVP acadêmico

Mandato vigente: 30/11/2026. O pesquisador definiu que o MVP3 é um protótipo
de pesquisa, sem implantação ou operação real prevista. O trabalho deve
priorizar resultados científicos robustos e avanço da investigação. Este
contrato substitui as exigências operacionais excessivas do planejamento
anterior, inclusive as portas gerais de S1-O e de requalificação integral.
Os registros anteriores permanecem evidência histórica.

## 1. Critério de conclusão

Uma etapa está suficientemente concluída quando responde à pergunta proposta,
possui evidência verificável proporcional à conclusão e explicita as limitações
relevantes. Não é necessário torná-la um sistema de produção. Uma verificação
adicional deve identificar o erro científico que pode detectar, a decisão que
depende dela ou a falha concreta que precisa resolver. Sem essa finalidade,
não é uma etapa obrigatória nem motivo para adiar o próximo experimento.

## 2. Núcleo obrigatório de robustez científica

- **Formulação e dados:** coerência entre equações, implementação, unidades,
  períodos, probabilidades e parâmetros. Preservar β/α/K e a aplicação única
  dos fatores, os quatro componentes de penalidade/custo e as hipóteses dos
  reforços. Recepção/expedição exigem instalação existente ou candidato aberto
  com capacidade estática física, segundo a S1-M. Não alterar tolerâncias ou
  hipóteses para obter aceitação de resultados.
- **Validação de cada resultado utilizado:** reconstruir a partir das decisões
  exportadas os balanços, capacidades, ativação, atendimento, custos e objetivo,
  com as tolerâncias já definidas. Usar o validador existente; uma validação
  conclusiva por resultado basta, sem várias camadas equivalentes de replay.
  Verificar faltas/duplicações nos vetores e penalidades por componente/cenário.
- **Interpretação correta:** distinguir ótimo sob tolerâncias, incumbente com
  gap, infeasibilidade comprovada, limite de tempo e falha de execução. Preservar
  nulls e censura; não tratar ausência de solução como inviabilidade. Aceite de
  um controle de penalidade positiva não significa satisfação do caso real.
- **Rastreabilidade suficiente:** guardar a versão ou snapshot de código,
  identificação dos dados, configuração, log, status/gap, decisões relevantes
  e relatório de validação do experimento. Preservar originais e resultados
  anteriores. Reutilizar identificações e verificações já concluídas enquanto
  os arquivos correspondentes não mudarem; não repetir inventários completos
  ou hashes de todo o projeto em cada consulta ou etapa documental.
- **Comparações defensáveis:** manter bases de comparação e escopos claros;
  avaliar sensibilidades/estabilidade quando necessárias à pergunta científica,
  sem impor replicações, seeds, solvers ou campanhas extras automaticamente.
  Limitações de procedência/cobertura dos dados devem ser declaradas sem exigir
  certificação de fontes externas como condição universal para pesquisar.

## 3. Verificação proporcional e reaproveitamento

A qualificação pública S1-Q do job 2303214 permanece aceita: 16 modelos nativos
e 16 controles sem solver. Seu aceite não será reaberto por mudança documental,
organização de PR ou refinamento operacional sem efeito nos resultados.
Ela valida o comportamento coberto pelos controles, sem substituir a validação
dos resultados científicos reais.

Mudanças que afetem formulação, construção do modelo, dados, extração, validador
ou critérios de aceitação exigem verificação direcionada ao efeito da mudança.
Uma nova execução pública só será necessária se houver uma incerteza relevante
que a análise ou os controles locais não resolvam. Não exigir automaticamente
reexecução de toda a coorte, nova auditoria completa ou múltiplas qualificações
do ambiente por qualquer alteração de bytes. Alterações de lançamento só exigem
verificação adicional quando puderem mudar o caso executado, seus parâmetros,
seu resultado ou a evidência usada.

Não construir novas camadas de admissão, wrappers, mecanismos de retry,
orquestração ou certificação para reproduzir controles existentes. Usar os
scripts e ambientes disponíveis e corrigir apenas necessidades concretas.
Os mecanismos existentes não serão removidos nem modificados durante a pausa.

## 4. Preparação operacional mínima

A antiga S1-O deixa de ser uma sprint/PR obrigatória de endurecimento
operacional. Seu conteúdo necessário é absorvido pela preparação simples de
cada experimento: entrada/código/configuração corretos, ambiente e licença
utilizáveis, recursos e limites adequados, comando humano e preservação da saída.
Uma falha concreta é diagnosticada de forma localizada, sem transformar o
diagnóstico numa campanha independente de qualificação.

Não são portas gerais: certificação de implantação, disponibilidade contínua,
recuperação automática, auditoria binária reiterada, pico exato de memória ou
prova de utilização dos quatro CPUs. No job 2303214, a máscara0x10 e as leituras
MaxRSS são ressalvas registradas, não impedimentos para analisar futuros
resultados matemáticos/econômicos. Se uma conclusão depender de desempenho,
paralelismo ou memória, medir o necessário para sustentá-la; quando a medida
não bastar, limitar essa conclusão sem bloquear as demais.

## 5. Continuidade, PRs e autorizações

Na retomada, priorizar o menor incremento revisável que permita os experimentos
da pesquisa. Reutilizar a S1-M/I/Q já realizada; não reconstruir a infraestrutura.
PR167 permanece preservada como fundação, sem necessidade de encerrá-la agora.
Não criar obrigatoriamente uma PR por cada camada de controle. A organização
da integração será revista na retomada, sem avançar a minuta/PR nesta pausa.

Checks existentes exigidos pelo repositório e aprovação de merge continuam
valendo quando houver integração. CI remoto e publicação de PR não passam a
ser condições científicas extras para analisar evidência ou preparar um
experimento autorizado; não relaxar proteções do repositório para integrar.

O protocolo científico permanece K=1,2,3,4,5,6, apenas para modos ativos, com
parada de cada modo no primeiro resultado satisfatório validado. P1–P8 seguem
condicionados às referências e à pergunta científica. Não criar execuções para
completar tabelas ou satisfazer simetria administrativa entre DET e STO.

Esta revisão não autoriza novas execuções. NPAD continua humano; comandos são
preparados quando solicitados e experimentos/recursos permanecem no escopo
autorizado. Cada merge exige aprovação explícita. Não reiniciar claims ou jobs
consumidos nem repetir uma tentativa ambígua automaticamente. As restrições
atuais sobre h215 e demais execuções permanecem até um novo mandato.

## 6. Retomada em 01/12/2026

O pesquisador retomou explicitamente a PR167 com máxima autonomia. Consolidar
o incremento S1-M/I/Q já qualificado na própria PR, preservando os commits e
evidências anteriores, sem exigir PR ou sprint operacional adicional. Revisão,
checks proporcionais e publicação dos commits na PR estão no escopo retomado.
As regras científicas acima permanecem. Não repetir a coorte NPAD aceita nem
iniciar campanha científica por esta retomada da PR. NPAD continua humano e
cada merge exige autorização própria. A pausa de 30/11 permanece registrada
como histórico, substituída por este mandato de 01/12.

## 7. PR167 integrada e execução manual sob controle do pesquisador

O head8c75081 da PR167 foi explicitamente autorizado e integrado em develop
no commitd0692bbc. O pesquisador solicitou o código pronto para sua própria
execução manual. Preparar a entrada de caso único e os comandos, sem pedir
novamente aprovação da CLI que ele controla. O agente não executa modelos
ou ações no NPAD; outros merges continuam exigindo autorização própria.
O pacote de caso único e a receita estão em
[execução manual](mvp3_single_case_manual_20261201.md).
