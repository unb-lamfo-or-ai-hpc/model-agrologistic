# Encerramento do MVP3.0 após a reunião de 14/12/2026

Este plano organiza as entregas da reunião de coautores e adota as três correções do autor. A ordem de execução é **auditoria matemática e econômica → planilha de outputs → figuras → fronteiras empíricas → consolidação editorial → decisão sobre novas instâncias**. A campanha já aceita de h215 a h500 e os comparadores da S6 fornecem a base de evidência. A auditoria pode corrigir a interpretação e a contabilização antes que uma conclusão seja incorporada ao artigo.

**Atualização de 14/12/2026.** E01, E03 e E09 concluídos offline. E02 entregue para revisão dos coautores, com 30 objetivos reconciliados, 12.840 chaves mensais e limites VSS/EVPI conferidos. A prioridade seguinte é preparar as figuras E04/E05/E10 com a planilha revisada e os painéis E06. [Auditoria e planilha de outputs](mvp3_audit_outputs_20261214.md)

**Atualização de 15/12/2026.** E04, E05, E06 e E10 têm atlas, painéis e tabelas de apoio para revisão. Os painéis conferem os 18 menus comuns K4 e seis comparações controladas em DET/STO. A próxima etapa é validar a seleção de figuras com os coautores e integrar as escolhidas à revisão editorial. [Figuras comparativas e eficiência observada](mvp3_figures_20261215.md)

A ata está em revisão pelos participantes. As responsabilidades e os marcos abaixo servem para coordenar o trabalho. Esta primeira entrega formaliza o plano. A versão do modelo, as planilhas de entrada originais, as soluções, os logs e a edição integral da PR #180 permanecem como referências identificáveis. Execuções científicas, alterações na formulação, merges, depósitos públicos e divulgação externa terão decisões próprias. SDD e Benders ficam registrados como possibilidades futuras, de acordo com a prioridade indicada pelo autor.

## Contrato matemático e leitura inicial

O multiplicador $K$ incide sobre os **tetos investíveis de capacidade estática a instalar em candidatos e a expandir em armazéns existentes**. Para uma instalação candidata, $k_i \le K\bar{k}_i y_i$. Para uma expansão, $e_j \le K\bar{e}_j z_j$. As variáveis binárias ativam os respectivos tetos. A capacidade estática inicial, as tarifas unitárias e os limites de granelização seguem seus valores de entrada. A capacidade investida altera recepção e expedição pelos coeficientes de acoplamento e dias operacionais do modelo. Esse efeito será mostrado nas equações e na planilha. [Especificação S1-M](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/mvp3_s1m_specification_20261128.md)

Na série h215/P0, o DET em K=3 atende toda a demanda e ainda apresenta excedente estático. K=4 é o primeiro nível inteiro **observado** que satisfaz simultaneamente o atendimento integral e o critério das quatro penalidades nos modos DET e STO, dentro das tolerâncias congeladas. O atendimento ao piso β no h215/K1 decorre de uma pergunta distinta, com folgas penalizadas disponíveis. Relatar o piso por produto e cenário, acompanhado das quantidades de emergência utilizadas. [Referência DET](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/checkpoints/20261201_det_reference_K4_satisfied.md) · [Referência STO](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/checkpoints/20261202_sto_reference_K4_satisfied_stageA_closed.md)

A consulta inicial ao A4 encontra quatro candidatos com abertura 1 e capacidade instalada e efetiva zero no DET/P0/K4: `76.1812.0005-8`, `76.0399.0006-1`, `56.A873.0015-7` e `76.6628.0006-0`. As colunas de atividade estão vazias nessas quatro linhas do resumo. A auditoria seguirá o contrato de dados do vetor bruto e os relatórios do validador para distinguir zero explícito, zero representado por uma estrutura esparsa e observação indisponível. A hipótese de que uma abertura binária sem capacidade pode ter custo marginal nulo fica em avaliação até conferir os coeficientes efetivos e as linhas que usam o indicador. [A4 e documentação dos arquivos](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/tree/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/evidence/mvp3_a1_a5_20261203)

A síntese aceita sugere uma correção importante à leitura econômica da reunião. De h300 a h500 em STO/P0/K4, as instalações candidatas aumentam de 138 para 251. Entre os incumbentes, o custo de transporte cai aproximadamente **R$ 10,745 bilhões**, o de investimento cai **R$ 0,043 bilhão**, e o de estocagem operacional sobe **R$ 0,596 bilhão**. O objetivo cai cerca de **R$ 10,192 bilhões**. A auditoria deve confirmar a decomposição antes de explicar o mecanismo. A série observada permite medir compensações entre componentes e orientar a procura de um ponto de equilíbrio. Uma inflexão entre populações ou fora da faixa observada exigiria evidência adicional. [Síntese de escala](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/evidence/mvp3_sto_scale_synthesis_20261207.json)

## Sequência de implementação

### Auditoria matemática e econômica — E01, E03 e E09

1. Fixar o caso DET/P0/K4 pelo job, vetor, versão da formulação e hashes. Localizar os quatro candidatos e conferir abertura, capacidade instalada, estoque inicial e final, ocupação máxima, recepção, expedição e folgas ao longo do horizonte. Confirmar a interpretação de campos esparsos com o extrator e o validador. Registrar uma linha por candidato com a evidência de cada observação e as tolerâncias aplicadas.
2. Rastrear no caso efetivo os custos fixos e variáveis de abertura, expansão e granelização. Relacionar cada termo à equação, à implementação nativa e ao pós-processamento. Examinar as ligações entre $y$ e $k$ e entre $z$ e $e$, as regras de operação e os limites físicos. Conferir se a contribuição objetiva dos quatro candidatos é nula, se há implicação física e se o resumo representa corretamente a solução. A conclusão deve discriminar comportamento permitido, problema de extração ou divergência de formulação, conforme a evidência. Qualquer correção científica será proposta após essa classificação.
3. Conciliar o valor de $Z$ com o vetor bruto e os termos originais. Em STO, contabilizar a primeira etapa uma vez e ponderar a operação e as penalidades por cenário. Em DET, usar peso um. Exibir residual, tolerância, origem e situação da reconciliação por caso. Preservar separadamente incumbente, melhor limite e gap. Confrontar os valores unitários das penalidades com o contrato vigente e descrevê-los como experimentais. Uma eventual reponderação offline de vetores fixos informa a composição dos planos observados. Avaliar uma resposta ótima a novos coeficientes é uma pergunta experimental distinta.
4. Conferir os comparadores S6. Verificar identidade das decisões EV fixadas no EEV, nove WS com seus pesos, RP de referência, duas reutilizações, limites e gaps. Reconstruir os intervalos de VSS e EVPI no objetivo penalizado. Apresentar separadamente custo econômico, penalidade e efeito físico sobre a armazenagem emergencial. A interpretação do VSS permanece condicionada ao plano EV selecionado. [Evidência S6](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/tree/3c3d64c476df3728e14cd90e72ba1ff0ea7e3aa0/docs/evidence/mvp3_s6_20261211)

**Critério de aceite.** Cada um dos quatro casos de abertura tem uma classificação sustentada. Cada total publicado tem componentes reconciliados nas unidades originais. Divergências acima da tolerância ou lacunas sem fonte verificável ficam explícitas na tabela e determinam quais afirmações seguem para o artigo.

### Terceira planilha — E02

O primeiro arquivo de trabalho para os coautores será **`agrologistic_outputs_mvp3.xlsx`**, em inglês, separado das duas planilhas de entradas. As v2 permanecem os insumos congelados das execuções e as v3 acrescentam a consulta a K, α e β. O livro de outputs será gerado offline a partir dos artefatos científicos e terá tabelas filtráveis, unidades claras, referências aos arquivos e fórmulas auditáveis nos totais derivados. O workbook e os arquivos tabulares de apoio serão preparados para entrega no Microsoft Teams pelo responsável.

| Grupo de abas | Conteúdo e nível de detalhe |
|---|---|
| **README, Data Dictionary, Experiment Register** | Definições, escopo, unidades, caso e tentativa, população, modo, cenário, fonte, entrada, solver, controles e versão. Distinguir executado/aceito, censurado, falha, reutilização certificada e configuração em estudo. Ligar cada reutilização ao caso-fonte sem duplicar um vetor ou log. |
| **Objective Function, Transportation Costs, Investment Costs, Penalties** | Decomposição em BRL, reconciliação, transporte por família comprovada, investimentos por ação e as quatro penalidades em quantidade física e valor. |
| **Static Capacity, Receiving Capacity, Shipping Capacity, Hub Decisions** | Capacidade inicial, instalada, regular e utilizada, taxa diária e limite do período, folgas e decisão binária. Separar critério de uso material de indicador de abertura. |
| **Domestic Demand, Exports, Monthly Stocks, Mass Balance** | Oferta, demanda, entrega, falta, exportação e estoques. Desagregar por produto, período e cenário conforme evidência disponível e declarar denominadores das taxas. |
| **Stochastic Analysis, Computational Performance** | RP, EV, EEV e WS, pesos, bounds, VSS/EVPI. Dimensões, tempos por fase, memória por escopo, Gurobi threads, afinidade/uso de CPU quando observado, MIP gap e marcos de qualidade. |

Cada linha deve ter chave de caso/tentativa e granularidade declarada. Para os detalhamentos que excedam uma aba, usar tabelas agregadas e apontar para os CSVs ou vetores completos com hash. Marcar cobertura ausente nos retornos históricos e separar zero observado de não aplicável. O catálogo original e as evidências A1–A5, de escala e da S6 são fontes existentes. O registro cresce com novas chaves, evitando transformar indisponibilidade em zeros ou certificar uma configuração planejada como executada. [Catálogo da PR #181](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/181)

O livro deverá exibir três níveis de soma:

- **Investimento:** abertura fixa, capacidade candidata, expansão fixa e variável, granelização fixa e variável, nos termos efetivamente presentes.
- **Custos econômicos:** investimento mais transporte/recebimento e estocagem operacional. Quando o recebimento já estiver embutido no coeficiente de um arco, a eventual extração analítica desse valor é uma abertura do subtotal. Capacidade regular de recepção e expedição derivada de investimento entra também como quantidade física. Só terá rubrica monetária própria quando o modelo possuir esse termo independente.
- **Objetivo:** custo econômico mais falta doméstica, excedente estático, excedente de recepção e excedente de expedição, monetizados separadamente. Estoque ao final de um período, tonelada-período de excesso estático e toneladas recebidas/expedidas conservam suas unidades físicas.

**Critério de aceite.** Conferir casos por chave e volume de linhas com as fontes. Reconciliar cada objetivo e testar somas, unidades e pesos independentemente dos painéis. Leitores devem conseguir partir de uma figura e chegar às linhas do workbook e ao manifesto do caso.

### Figuras e telemetria — E04, E05 e E10

| Figuras da ata | Implementação |
|---|---|
| **F01, F02, F04 e F05** | Evolução de $Z$ e do custo econômico, decomposição de transporte/estocagem/investimento, abertura/expansão/granelização e barras apiladas sem somar subtotais duas vezes. Incluir a variação entre populações com os componentes de sinal conhecido. |
| **F03, F06, F07 e F08** | Separar custos de capacidade quando houver rubrica independente, quantidades físicas e penalidades. Mostrar capacidades iniciais, instaladas, efetivas e utilizadas por tipo, e contar abertura com e sem instalação. |
| **F09 e F10** | Estoques mensais de soja e milho por cenário e esperança. Mapas de investimento e disponibilidade com coordenadas verificadas. Mostrar fluxos/corredores somente para rotas e agregações comprovadas no vetor e no grafo, com unidade, recorte e distinção entre conexão e trajeto rodoviário. |
| **F11** | Fronteiras descritas na etapa seguinte. |
| **F12** | Dimensões, ambiente, tempo por fase, memória por fonte, threads e qualidade/MIP gap. Distinguir Intel e AMD, relógio nativo e tempo de aplicação, medida Gurobi e medida do sistema. Reutilizar os logs e o GRBLogTools quando houver cobertura. |

As figuras terão fonte tabular e script, legendas claras e chamadas no texto. Acompanhar cada visual com um parágrafo introdutório e outro de interpretação no artigo ou suplemento. A leitura econômica confrontará diferenças observadas em investimento, operação e penalidades. O relato indicará se o contraste permite avaliar um possível ponto em que a economia de transporte deixaria de compensar o investimento adicional.

### Fronteiras empíricas — E06

1. Montar painéis **K** com modo, população e controles β/α fixados, **β** nos casos com o mesmo K e α, e **α** nos casos com o mesmo K e β.
2. Fazer a comparação combinada em menus com as mesmas condições de admissibilidade e preservar o K de origem de cada vetor. Usar certificados de reutilização com o vínculo original. Manter DET e STO em painéis distintos. Tratar o efeito de aumentar a população como um contraste entre redes, explicitando quando muda o conjunto admissível de arcos.
3. Avaliar custo econômico, serviço e penalidades de capacidade em coordenadas auditadas. Conservar as quatro quantidades físicas no suporte. Usar dominância por intervalos somente quando o pior valor pertinente de uma alternativa for pelo menos tão favorável quanto o melhor da outra em todas as dimensões, com melhora estrita em alguma. Os intervalos representam a consistência numérica da reconstrução. Classificar sobreposições como ordem não resolvida. Indicar extremos e possíveis pontos de compromisso somente quando o conjunto observado e a escala das medidas sustentarem essa leitura. [A1–A5 e procedimento de comparação](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/tree/e4d5c56b28d033ff78bc084a169f3e9cf325a5ba/docs/evidence/mvp3_a1_a5_20261203)

### Instâncias de referência, interpretação e artigo — E07, E12, E14 e E15

- **Benchmark.** Empacotar, na medida permitida pelos direitos de distribuição, entradas normalizadas, identificação de armazéns e vértices, topologia/arcos, políticas e cenários, convenções de unidades, hashes e resultados de referência h215–h500. Identificar dependências e partes de acesso restrito com seu procedimento de obtenção. A disponibilidade das instâncias e sua reprodutibilidade são contribuições separadas do desempenho de um solver.
- **Artigo.** Manter STO como fio principal e apresentar DET como caso de um cenário e referência h215. Evitar repetir a álgebra. Integrar auditoria, outputs e figuras aprovadas à edição S7-E, preservando a pergunta de pesquisa, o Apêndice A integral e a versão integral da PR #180. Relacionar custos, decisões e capacidades aos mecanismos relevantes para o planejamento agrícola. Interpretar K, α, β e valores de informação dentro dos cenários e coeficientes avaliados. [Revisão de submissão](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/183)
- **CONAB.** Preparar a proposta de continuidade com base na reunião, distinguindo a evidência disponível da necessidade futura de calibração e de dados. O marco indicativo de **14/01/2027** orienta essa preparação. Caso a auditoria esteja em andamento, apresentar seu estado e as decisões que já possam ser sustentadas.
- **Integração e dados.** A PR #180 permanece como base S6 da #183. A decisão de integração respeitará essa dependência. A #182 documenta a Rev5 e a extensão condicional. Atualizar a #179 com os vínculos finais e reconciliar a #181 com os insumos e outputs aprovados para depósito. Manter as evidências e a licença por arquivo. A preparação do pacote de submissão começa com a decisão dos coautores sobre a versão e a disponibilidade dos dados.

### Extensão condicional — E08

O primeiro contraste candidato é **h500/STO/P0/K1**. Verificar antes se já existe retorno equivalente. Comparar, em primeiro lugar, com **h500/STO/P0/K4** para avaliar o efeito de K com população e demais condições iguais. Usar h215/STO/P0/K1 para o contraste por dimensão com K fixo, desde que os dados e a conectividade sejam descritos. A comparação solicitada entre **h215/K4 e h500/K1** é útil como contraste de duas configurações de planejamento, com mudanças conjuntas de h e K. Examinar o menor K observado que atende o critério físico, custos, capacidades, acessibilidade e esforço computacional.

A progressão h600 → h800 → h1000 depende da auditoria offline da elegibilidade, das rotas e dos recursos, da relevância da evidência incremental e de autorização específica. Registrar soluções penalizadas e censura em separado. Um incumbente penalizado ou um timeout deixa a viabilidade de um plano sem folgas em aberto. A sensibilidade das penalidades, DET adicionais e aplicação de Benders dependerão de uma pergunta científica e de um protocolo próprios. O artigo e o benchmark atuais avançam com h215–h500. [Protocolo Rev5](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/pull/182)

## Planejamento de finalização

| Janela indicativa | Entrega que encerra a etapa |
|---|---|
| **Dezembro de 2026 a início de janeiro de 2027** | Triagem dos quatro candidatos, revisão de K, decomposição do objetivo e checagem dos comparadores da S6. E01, E03 e E09. |
| **Janeiro de 2027** | Terceira planilha verificada, figuras comparativas, telemetria, menus de eficiência e manifesto dos benchmarks. E02, E04–E07 e E10. O aceite da planilha antecede a adoção das figuras no texto. |
| **14/01/2027** | Marco indicativo para discussão da proposta de continuidade para CONAB. E14. |
| **Fevereiro de 2027** | Validar a interpretação com o grupo, fechar o artigo em inglês e o suplemento separado, alinhar artefatos e decidir se uma extensão específica acrescenta evidência. E12, E15 e parecer E08. |
| **Final de fevereiro a março de 2027** | Janela indicativa para preparar e encaminhar a submissão, após aprovação dos coautores e definição da disponibilidade dos dados. |

O **fechamento do MVP3.0** exige auditoria aceita, workbook reproduzível e reconciliado, figuras e fronteiras verificáveis, benchmark documentado e versão editorial aprovada. A atualização pública dos artefatos, o depósito e a submissão seguem suas próprias decisões. **E11 (SDD) e E13 (Benders)** ficam como linhas futuras e não fazem parte dos critérios de fechamento.
