# S8 · Dimensão da rede, recepção e localização de investimentos

## Atualização da integração e da seleção cadastral

As PRs #184 e #180 foram integradas em `develop` pelos commits `78f9d38` e `559990c`. A #183 foi redirecionada para `develop`. As PRs #181 e #179 mantêm suas revisões de depósito e documentação. A #185 tem o pacote manual do piloto h500/K1 verificado.

O [protocolo S8-C](mvp3_s8_capacity_and_roads_20261215.md) estabelece quatro populações aninhadas, h600, h700, h800 e h900, pela maior capacidade estática cadastrada a partir de h500. Os percentuais da projeção estratificada abaixo correspondem à análise exploratória anterior. O piloto usa a identidade histórica de h500. A malha rodoviária das quatro extensões permanece em qualificação.

## Escopo e ordem de integração

A S8 investiga o efeito da dimensão e da composição da rede em STO/P0/K1. A base comparável é a campanha cronológica já validada em h215 a h500, preservada pelos commits originais e consolidada nas PRs existentes. Os resultados novos da S8 entram nesta PR. As referências abaixo permitem reproduzir o estudo a partir de `develop` enquanto as revisões da base avançam.

| PR | Entrega da revisão atual | Condição para integração |
|---|---|---|
| [#184](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/184) | Auditoria, planilha, figuras, eficiência observada e checagem E0 de h500/K1 | Revisão do conjunto de evidências no commit `79a6d5c`. A preparação da S8 pode ocorrer em paralelo. |
| [#180](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/180) | S6, RP/EV/EEV/WS, VSS e EVPI, telemetria e restauração integral | Integrar antes da #183. A evidência da S6 está no commit `3c3d64c` e seus identificadores de fonte são referências de reprodução. |
| [#183](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/183) | Edição cronológica para submissão | Atualizar o alvo para `develop` após integrar a #180. Consolidar a seleção editorial da #184 e verificar o Apêndice A e o suplemento. |
| [#181](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/181) | Inventário dos dados do MVP3.0 | Pode avançar em paralelo, mantendo a referência imutável da S6. Licença e depósito no Zenodo constituem decisões distintas. |
| [#179](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/179) | Documentação do repositório | Integrar após a #180 e reconciliar as duas alterações de `manuscript/pages_approval.json` para o conteúdo final. |

Para as alterações de publicação já abertas, a #179 muda a entrada de `README.md` no manifesto e a #180 muda oito entradas da edição `mvp3-review`. A lista de hashes do pipeline é igual nos dois ramos. Depois da integração editorial, regenerar o manifesto a partir das fontes efetivas e conferir o conteúdo canônico da edição pública. A sincronização GitHub Pages segue em uma PR de promoção `develop` → `main` após a regularização da ancestralidade. O fechamento da linha de base pode ocorrer independentemente da disponibilidade de vetores S8.

## Evidência nesta PR

A triagem verifica 2.160 combinações de rede, mês e cenário com o mesmo conjunto de entradas normalizadas usado na campanha cronológica. Para cada grupo de origens, compara a oferta obrigatória com o teto otimista de recepção regular nos armazéns acessíveis. Armazéns compartilhados entram uma vez. Os limites mensais são somados e ponderados pelas probabilidades dos nove cenários.

| Rede | Limite esperado de recepção emergencial (Mt em 60 meses) | Déficit do grupo Rio Verde, Sorriso e Pimenteiras do Oeste no pico de março de 2025 (Mt) |
|---|---:|---:|
| h215 | 57,065 | 15,437 |
| h300 | 27,235 | 12,097 |
| h400 | 12,077 | 9,401 |
| h500 | 3,785 | 6,282 |

Somente h215 dispõe de um vetor otimizado validado em STO/P0/K1, com 67,427 Mt de recepção emergencial esperada. Os outros valores são limites inferiores, e a ordenação das penalidades realizadas ainda depende dos vetores. O limite de 6,282 Mt de h500 reforça o diagnóstico individual de E0. Os dois valores descrevem restrições sobrepostas e a comparação usa o limite do grupo.

A projeção cadastral mantém a composição validada de h500 e acrescenta candidatos elegíveis por estratos de UF, tipo e capacidade. A reordenação indica uma troca de Uberlândia por Tupã no último conjunto reproduzido. A projeção conserva o candidato validado de Uberlândia. Mantendo os acessos de h500, o gargalo do grupo em março de 2025 exigiria instalar e tornar acessíveis 31,5% do teto estático adicional estimado de h800 ou 23,2% do de h900. A condição refere-se a uma única componente, mês e grupo. A viabilidade com as quatro penalidades zeradas continua em aberto. h900 é um tamanho intermediário para investigar se o intervalo obtido justificar o refinamento previsto no plano.

## Sequência experimental

1. Confirmar o emparelhamento de fonte, calendário, cenários, política e custos. Recuperar o vetor h215/K1 e as referências K4. Qualificar a execução isolada de h500/K1 para medir a magnitude e a localização das quatro penalidades, com o orçamento de execução da referência quando aplicável. O resultado de h500 é a primeira comparação pareada dentro da mesma rede. Completar h300/K1 e h400/K1 para medir o efeito de dimensão sob K1. Registrar incumbente, limite, gap, validação e custos, capacidades e fluxos por produto, cenário e mês.
2. Reconciliar a ordenação cadastral e qualificar h600, incluindo matrizes rodoviárias, perdas de arcos, cobertura e comparabilidade com h500. Aplicar novamente os limites físicos antes de alocar processamento. Comparar a seleção original com uma variante que preserve arcos anteriores quando a pergunta for o efeito isolado de adicionar candidatos. Usar a evidência de h600 e a estimativa de porte e recursos para decidir entre os tamanhos seguintes da Rev5 e um tamanho intermediário.
3. Para investigar a ausência simultânea de penalidades, verificar as quatro condições físicas sob as tolerâncias congeladas em todos os cenários. Uma testemunha validada estabelece que um tamanho atende ao critério. Um limite necessário positivo ou uma prova de inviabilidade do problema restrito exclui um caso. Registrar como inconclusivo um término por limite de tempo que não produza certificado suficiente. Refinar o menor tamanho observado com atenção às mudanças de conectividade.
4. Comparar instalações, expansões, conversões e acessos rodoviários por custo econômico e toneladas de recepção emergencial evitadas, com recortes de mês, cenário e município. A seleção de localidades para avaliação em campo requer verificar capacidade operacional, custos e identificadores territoriais.

O protótipo HTML entregue localmente serve para explorar a triagem e os resultados arquivados. A revisão final da interface depende da disponibilidade das evidências experimentais. Os procedimentos abaixo reproduzem os cálculos com os arquivos preservados pelo autor.

```powershell
python -B scripts/mvp3_s8/reception_bounds.py <zip-da-base-normalizada-v2> cuts.json
python -B scripts/mvp3_s8/project_candidate_pool.py <cadastro-de-armazens-v2.xlsx> prefix.json
```

Os comandos recebem caminhos de entrada e destinos novos. A triagem usa a biblioteca padrão do Python. A projeção usa pandas e openpyxl. Os arquivos de evidência agregada nesta PR registram resultados calculados offline. A execução científica, os merges e a promoção pública continuam sujeitos à decisão do autor.
