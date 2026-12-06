# Apresentação ES revisada para 14/12/2026 — 01/12/2026

O pesquisador solicitou revisão da apresentação ES Rev4, conforme a metodologia
vigente, com resultados observados e espaço para os testes futuros de alpha/beta.
O conteúdo do documento original foi tratado como fonte, não como autorização
para executar experimentos. A conversa permanece em PT-BR; a apresentação e
suas notas estão em espanhol ES.

## Entrega editorial

Apresentação editável salva em Spaces, com 43 slides, um gráfico nativo e 13
tabelas nativas. Page: `page_6a6df9b6907481919b829b03d54a576b`.
ArtifactRef: `artifact_external_aa3e2ea8-cde5-45e5-bf4d-f55daebf98c2`.
Estado final confirmado pela sessão: versão 13, succeeded, 43 slides e 43 notas.

O PDF ES Rev4 de 24/11 permanece intacto na pasta OneDrive original. A estrutura
foi reconstruída em elementos editáveis, mantendo proporção 16:9, paleta azul
marinho/verde-petróleo, títulos e divisórias. Não é uma edição binária do PDF.
Fontes auxiliares, metadados e snapshot canônico do estado final estão em
`docs/presentations/20261201_revision_ES_20261214/`.

Principais conteúdos: quatro penalidades incluindo expedição; capacidade física
e elegibilidade; K=1..6 com parada independente por modo; tolerância e validação
por cenário; referência DET em K4; STO/K1 validado e não satisfatório; referência
STO pendente; políticas P0–P8; análise em custo econômico, serviço e penalização
de capacidade; comparabilidade, censura e cronograma até a reunião.

Slides 25/26 e 32–34 reservam o fechamento STO, mapas/destinação e os resultados
de política. Células pendentes não contêm números simulados. P0 satisfatório já
testemunha o cumprimento de beta=0,90/0,95, justificando avaliar a revalidação
de P1/P2 em vez de computação redundante. Isso não é apresentado como novo solve.

Com DET encerrado em K4, o teto atualizado de A é 4+6=10 casos, e A+B é até
26 casos/208 horas nativas ao limite de 8h por caso. O teto inicial 28/224h
permanece histórico. Revalidar P1/P2 pode reduzir novas otimizações. Nenhum
teto é uma obrigação de completar tabelas ou uma previsão do consumo real.

## Calendário proposto, sem lançamento por esta entrega

| Janela de dezembro | Prioridade |
| --- | --- |
| 1–3 | Fechar referência STO ou diagnóstico da sequência limitada |
| 3–4 | Preparar contrastes e disposição científica de P1/P2 e referências diferentes |
| 4–9 | Avaliar alpha e perfis combinados, conforme referências e disponibilidade |
| 9–11 | Interpretar A1–A5 e preparar figuras de resultados |
| 12–13 | Fechar o corte e revisar as cifras da apresentação |
| 14 | Reunião dos coautores |

São metas, não garantia de conclusão de toda a matriz. Confirmar vigência da
licença na janela pretendida, sem presumir prorrogação do vencimento histórico.
Repetições, up-scale e tuning permanecem condicionais a perguntas concretas.

## Último estado recebido do NPAD

Job STO/K2 `2305552`: RUNNING em 00:55:03, conforme o pesquisador; root/batch/
extern com 32 CPUs e step com 64. Não há retorno científico K2. O código 0:0
provisório não é aceitação terminal. Não foi consultado ou modificado o NPAD.
Resumo em `docs/evidence/mvp3_reference_status_20261201.json` atualizado para
esse informe. DET/P0 Kref=4 continua encerrado, sem DET K5/K6.

## Verificação e limites da entrega

Todos os 43 slides foram renderizados e inspecionados individualmente. Páginas
afetadas por correções de legibilidade, unidades, tabelas e orçamento foram
renderizadas novamente. As cifras derivam dos reviews v2 já aceitos, com
arredondamento explícito e distinção entre percentagem de gap e fração.

Sem otimização, execução no NPAD, alteração de jobs, commit/push, CI ou merge.
PR167 integrada e todos os dados/recibos/resultados originais permanecem
preservados. Esta entrega editorial não modifica o contrato científico nem
autoriza automaticamente a etapa B.
