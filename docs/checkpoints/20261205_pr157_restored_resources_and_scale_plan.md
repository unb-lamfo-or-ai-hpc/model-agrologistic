# Restauração PR157, recursos de h215 e plano de escala — 05/12/2026

O autor pediu revisão completa do artigo EN e dos apêndices da PR157 e
esclareceu que a apresentação ES fica fora desta etapa. A revisão começa
pelos PDFs finais da biblioteca, pelo material de transferência DELL5300
e pelo checklist editorial e de leitura dos apêndices. Foram usados os
originais congelados em `manuscript/author-review`. O artigo recupera a
edição completa e acrescenta o novo material da metodologia em diante.
Título, abstract, introdução, pergunta, objetivos e referencial preservam
os 32.417 bytes originais. Mapas, tabelas, figuras, referências e declarações
da edição anterior foram mantidos no artigo. A única alteração em comando
de referências ajusta o nome da mesma base bibliográfica ao compilador.

O suplemento separado mantém as 81 páginas aprovadas e acrescenta o
Apêndice G com seis páginas. A verificação comparou texto e pixels
renderizados de todas as páginas preservadas. O Apêndice A usa o mesmo
PDF original e permanece integral. O artigo tem 42 páginas. Foram
revisados o fluxo, os rótulos, a legibilidade e os resultados das figuras
em Seaborn e Matplotlib. O build do artigo preserva o aviso bibliográfico
herdado de campo de páginas vazio em pera2026. As novas figuras vetoriais
tratam de destino do grão, estoque mensal, custo–serviço combinado com
penalidade de capacidade e admissibilidade/dominância por política.

O registro de recursos em `docs/evidence/mvp3_resources_20261205` usa
17 arquivos com hash conferido: 16 vetores aceitos e o OOM STO/P0/K2.
Contém duração das fases observadas, tempo aos limiares 10%, 5%, 1% e 0,01%,
tamanho da matriz, memória, pedido de alocação e threads do log. Todos
os 16 retornos completos declaram 32 threads ao final e 29 em barreira.
O total do Slurm, MaxRSS e memória alocada pelo Gurobi têm escopos próprios.
Os logs reconstroem a informação disponível, com indicação de observações
terminais, arredondamento e censura. Faltam amostras de memória por fase
e tempos isolados de validação e escrita. O plano integral exige coletá-los
prospectivamente nos próximos casos qualificados.

Os experimentos cronológicos h300, h400 e h500 continuam pendentes e têm
espaço nos dois PDFs. O plano integral em `docs/mvp3_integral_plan_20261205.md`
reconcilia Rev4, S1-M, o contrato acadêmico e a cobertura efetivamente
observada. A ordem futura é h300, h400 e h500, com leitura de cada retorno
antes de ampliar. Preservar a campanha h215 encerrada, seus vetores e
tentativas. PR169 reúne a revisão editorial para develop. As futuras
execuções científicas e o merge requerem autorização do pesquisador.
