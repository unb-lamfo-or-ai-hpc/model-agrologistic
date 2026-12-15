# Figuras comparativas e eficiência observada do MVP3.0

O atlas em inglês e os painéis interativos derivam da planilha
`agrologistic_outputs_mvp3.xlsx` cujo SHA-256 consta do recibo da PR #184.
As tabelas preservam as chaves de caso e job. Os comparadores são os
incumbentes aceitos com a cronologia de janeiro de 2021 a dezembro de 2025.

A [revisão editorial](mvp3_editorial_20261215/mvp3_editorial_placement_20261215.md)
registra a seleção para o artigo e os apêndices. O
[novo recibo](evidence/mvp3_figure_editorial_receipt_20261215.json)
identifica o atlas com os ajustes de legibilidade. O recibo anterior
permanece como registro da primeira versão.

## Figuras comparativas

| Figura | Leitura | Fonte na planilha |
|---|---|---|
| F01 | Custo econômico e objetivo penalizado nas quatro redes STO/P0/K4 | Objective Function |
| F02–F03 | Evolução do investimento, transporte e estocagem, e diferenças assinadas de h300 a h500 | Objective Function |
| F04–F05 | Custos por ação de investimento e por família de arcos | Investment Costs, Transportation Costs |
| F06 | Falta doméstica e excessos estático, de recepção e de expedição, com painéis em suas próprias unidades, por K no h215 | Penalties, linhas de horizonte |
| F07–F08 | Capacidade inicial e regular, uso mensal médio, instalações e indicadores de abertura | Static Capacity, Receiving Capacity, Shipping Capacity, Monthly Stocks, Exports, Hub Decisions |
| F09 | Estoques mensais de soja e milho, por cenário e esperança nos quatro tamanhos | Monthly Stocks |
| F10 | Coordenadas de armazéns e instalação positiva em cada rede | Hub Decisions, registro v2, limites IBGE 2023 |
| F11a–F11b | Sensibilidades controladas e menu comum P0 com referência K4 | Efficiency Coordinates, Experiment Register, menus A1–A5 |
| F12 | Dimensões, tempos de fase, memórias, threads e marcos de gap | Computational Performance, Phase Telemetry, Gap Milestones, Objective Function |

De h300 a h500, o objetivo recua aproximadamente R$ 10,192 bilhões.
O transporte cai R$ 10,745 bilhões e o investimento cai R$ 0,043
bilhão, enquanto a estocagem sobe R$ 0,596 bilhão. O número de
instalações aumenta de 138 a 251. F03 apresenta as diferenças
separadamente, preservando o recebimento já embutido no transporte.
Como as redes e os conjuntos de arcos mudam, o contraste descreve
as soluções observadas. Localizar um ponto de inflexão exigiria
variar a dimensão em um desenho comparável.

F07 converte os limites iniciais de taxa diária para 30 dias e
calcula o uso a partir das séries completas por cenário e mês.
A movimentação entre armazéns aparece na recepção e na expedição.
F09 conserva a mesma escala entre populações para um dado
produto. F10 mostra 1.415 participações de armazéns em redes, com
tamanho dos pontos associado à capacidade instalada.
As séries de fluxo comprovam os totais por família, sem
individualizar a geometria dos trajetos rodoviários.

Em F12, Intel e AMD aparecem identificados em cada caso. A
memória máxima do step e o pico do alocador do Gurobi são
mostrados em GiB, com a conversão explícita do segundo. A
figura usa observações de gap em relógio nativo. O arquivo
de origem distingue tempo de aplicação, método, cobertura,
memória de cgroup, afinidade e registros de threads.
A validação isolada indisponível aparece como `n/a`.

## Eficiência observada

Os controles do painel selecionam DET ou STO e uma das três
comparações diretas de h215 ou um dos nove menus de política com
K-alvo igual a 4. A comparação de K usa P0. A de beta usa K1 com
alfa desativado. A de alfa usa K4 com beta desativado. O painel
mostra o K de origem e o job de cada ponto. Os oito registros
P5–P8 mantêm vínculos aos vetores P3 ou P4 que foram reutilizados.

Cada comparação considera simultaneamente custo econômico,
serviço agregado e penalidades monetárias de capacidade.
A dominância exige que o pior limite de um vetor seja ao menos
tão favorável quanto o melhor limite do outro nos três
critérios, com melhora estrita em algum. Os intervalos
descrevem consistência da reconstrução. Os pontos sem dominador
certificado permanecem em aberto perante o conjunto completo de
decisões possíveis.

No menu de referência P0/K4, a regra certifica dominância de
três entre oito vetores DET e cinco entre oito vetores STO.
O gráfico mostra duas projeções coordenadas. A tabela e a
seleção de cada vetor disponibilizam as três coordenadas,
o atendimento mínimo por produto e cenário e as quatro
quantidades físicas. A escala permite inspecionar diferenças
pequenas de serviço. Este menu admite capacidades emergenciais
nas condições originais da campanha.

## Reprodução e revisão

O diretório `scripts/mvp3_figures/` contém a leitura da planilha,
a montagem do PDF vetorial e o modelo do painel autônomo.
Use Python 3.13 com `openpyxl`, `reportlab`, `pyproj`,
`shapely`, `plotly` e `pymupdf`. A execução lê somente
os insumos arquivados e os vetores agregados.

```text
python scripts/mvp3_figures/build_figures.py
  --workbook <agrologistic_outputs_mvp3.xlsx>
  --receipt docs/evidence/mvp3_outputs_verification_20261214.json
  --evidence docs/evidence/mvp3_a1_a5_20261203
  --registry <agrologistic_warehouse_registry_v2.xlsx>
  --boundaries data/cartography/ibge_2023_simplified.json.gz
  --output <diretório de saída>
```

Passe os argumentos em uma única chamada. O relatório
[figure_receipt](evidence/mvp3_figure_receipt_20261215.json)
identifica os insumos e os três arquivos de entrega.
O ZIP inclui as figuras individuais e tabelas CSV com as
decomposições, capacidades, penalidades, estoques e telemetria.
O teste `node verify_efficiency_logic.cjs <painel.html>` verifica
as seleções e os dados dos gráficos nos 24 painéis em um
ambiente JavaScript simulado.
Cada página do atlas tem uma introdução e uma leitura recomendada
para apoiar a revisão editorial. Quantidades de h215 e escala são
comparáveis dentro das convenções indicadas. A extensão de instâncias,
a revisão do artigo e a escolha de figuras para publicação seguem em
suas próprias etapas do [plano de encerramento](mvp3_closeout_coauthors_20261214.md).
