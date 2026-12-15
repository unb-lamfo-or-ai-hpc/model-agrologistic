# Auditoria matemática e econômica e planilha de outputs

O diagnóstico da reunião de 14 de dezembro usou os retornos cronológicos
arquivados e a entrada normalizada v2. Foram conferidos os 16 vetores-base
de h215, três de escala, dez entradas computadas da S6 e a réplica instrumentada
de STO/K2. Os comparadores reutilizados preservam seus jobs de origem.

## Investimento e capacidade

O código da instância aplica K aos limites de capacidade que podem ser
instaladas em candidatos e adicionadas a armazéns existentes:
$k_i \le K\bar{k}_i y_i$ e $e_j \le K\bar{e}_j z_j$. Capacidade estática
regular é a soma da capacidade inicial, instalação candidata e expansão.
Recepção e expedição regulares resultam da taxa inicial mais 0,2 t/dia por
tonelada instalada ou expandida e 1 t/dia por tonelada de granelização.
O ciclo mensal usa 30 dias. A granelização altera a capacidade de fluxo.
Seus próprios limites e a capacidade inicial permanecem definidos pela entrada.
A [especificação S1-M](mvp3_s1m_specification_20261128.md) e o
[validador](../src/logic/solution_validation.py) registram as condições de ativação.

A tabela identifica a diferença de contagem no vetor DET/P0/K4, job 2305484.
Sua leitura considera os flags de candidatos e usa a tolerância numérica
$10^{-5}/(1-10^{-8})$ t para classificar capacidade positiva.

| Candidato | Abertura | Teto investível em K4 (t) | Instalação (t) | Custo da abertura e capacidade (BRL) |
|---|---:|---:|---:|---:|
| 76.1812.0005-8 | 1 | 931.280 | 0 | 0 |
| 76.0399.0006-1 | 1 | 348.800 | 0 | 0 |
| 56.A873.0015-7 | 1 | 267.200 | 0 | 0 |
| 76.6628.0006-0 | 1 | 703.352 | 0 | 0 |

São 69 aberturas e 65 instalações no DET. A releitura de 1.506.720 registros de
fluxo, 25.800 de estoque, 3.240 de falta e 38.700 de folgas confirmou zero
estoque inicial, final e máximo, zero recepção e expedição e zero folgas
nos quatro candidatos. Os parâmetros congelados indicam abertura fixa
de BRL 0 e custo variável de BRL 1.250/t para cada um. O vínculo superior
permite $y_i=1$ e $k_i=0$. Sem capacidade física não se utiliza
estoque, fluxo ou emergência. A diferença é um grau de liberdade do
indicador de abertura na formulação, com representação correta no vetor.
Use 65 ao interpretar o investimento realizado. STO/P0/K4 tem 69
instalações. A [revisão arquivada do caso DET](evidence/mvp3_det_k4_v2_2305484_review_20261201.json)
preserva a validação original.

$K_{\mathrm{ref}}=4$ continua sendo o primeiro nível observado na série
P0 de h215 em DET e STO a conciliar serviço doméstico integral e as
quatro penalidades dentro das tolerâncias. O DET/K3 entrega 100% e ainda
tem excesso estático. Fixar β em K1 com emergências responde a outra pergunta.
O caso de referência não implica multiplicar fisicamente a capacidade
instalada por quatro.

## Reconciliação de custos e escala

O custo econômico é a soma de investimento, transporte com manuseio e
estocagem operacional. O investimento reúne custos fixos e variáveis de
abertura, instalação, expansão e granelização nos termos implementados.
Os arcos OD e DD incluem recebimento no destino, portanto uma abertura
analítica dessa tarifa pertence ao subtotal de transporte. Recepção e
expedição regulares entram como quantidades físicas derivadas do
investimento. O objetivo acrescenta quatro penalidades experimentais:
BRL 90.000/t de falta doméstica, BRL 45.000/t-período de excesso estático
e BRL 45.000/t de excesso de recepção ou de expedição, respectivamente.
O DET usa peso um. O STO contabiliza a primeira etapa uma vez e pondera
operação e penalidades dos nove cenários por 1/9. As regras monetárias
constam do [construtor nativo](../src/logic/optimization_gurobipy_stochastic.py)
e do [custo de transporte](../src/logic/optimization_gurobipy.py).

A série abaixo mostra incumbentes aceitos STO/P0/K4, com serviço integral
e quatro penalidades dentro das tolerâncias em cada cenário. Os valores
estão em bilhões de BRL.

| Instância | Instalações candidatas | Investimento | Transporte | Estocagem | Objetivo nativo |
|---|---:|---:|---:|---:|---:|
| h215 | 69 | 37,008042 | 320,697230 | 31,041660 | 388,746932 |
| h300 | 138 | 36,979930 | 315,665566 | 31,440667 | 384,086162 |
| h400 | 206 | 36,960265 | 310,943662 | 31,780592 | 379,684519 |
| h500 | 251 | 36,937264 | 304,920796 | 32,036541 | 373,894602 |

De h300 a h500, o custo de transporte recua BRL 10,745 bilhões
e o investimento recua BRL 0,043 bilhão. A estocagem aumenta BRL 0,596
bilhão, compensando parte da queda. O objetivo cai BRL 10,192 bilhões.
Esses contrastes descrevem redes com conjuntos de armazéns e arcos
distintos. O número de instalações pode aumentar com um investimento
total menor. Para avaliar uma inflexão ou mudança causal de capacidade,
seria preciso um desenho experimental adicional. Os tempos de h215 em
Intel e os de h300–h500 em AMD têm regimes de hardware e memória
diferentes. A [síntese de escala](evidence/mvp3_sto_scale_synthesis_20261207.json)
e os balanços mensais alimentam a comparação.

Os 30 objetivos nativos reconciliaram com suas parcelas. O maior resíduo
absoluto foi BRL 0,1328125, em STO/P4/K4. A tolerância do validador usada nas comparações
é `1e-5 + 1e-8 × max(|Z|, |soma reconstruída|)` BRL. O recibo registra os
resíduos em precisão integral da reconstrução. A subtração entre valores
de magnitude próxima pode arredondar alguns resíduos pequenos no Excel.
O relatório indica
quando a soma vem do validador independente, e quando a conferência
combina cabeçalho nativo, soma e certificação já arquivada. O OOM de
STO/K2 (2305552), a recuperação aceita (2306130) e sua réplica (2315696)
permanecem distinguíveis. h300 e h400 têm hashes locais já registrados
e revalidados, com retorno científico aceito. Esses dois hashes não têm
comprovante externo independente no acervo consultado.

## S6 e leitura agrícola

Foi conferida a identidade das seis decisões de investimento por armazém
entre o vetor EV e o plano fixado no EEV, a reutilização de RP/2307824 e
WS-05/2305484 e o conjunto dos nove WS equiprováveis. A planilha calcula
os limites com as diferenças apropriadas. Para VSS, usa
$[EEV_L-RP_U, EEV_U-RP_L]$. Para EVPI, usa
$[RP_L-WS_U, RP_U-WS_L]$, com WS como esperança ponderada.

Os intervalos em bilhões de BRL penalizados são **[62,022186; 62,036659]**
para VSS e **[3,327973; 3,364285]** para EVPI. O plano RP tem custo
econômico BRL 3,823 bilhões maior que EEV e evita cerca de 1,463 milhão de
t-período de armazenagem emergencial esperada no EEV. A diferença na
penalidade estática, de cerca de BRL 65,845 bilhões, explica o VSS
positivo. A interpretação é condicionada ao EV selecionado, à instância
e aos coeficientes do estudo. A revisão não atribui o ganho penalizado
a uma economia financeira realizável.

## Entrega E02 e continuidade

`agrologistic_outputs_mvp3.xlsx` usa inglês, filtros e fórmulas de
reconciliação. A planilha reúne custos, decisões, serviço, balanços,
capacidade, restrições de política, S6 e telemetria. Os balanços usam
12.840 chaves caso × cenário × produto × mês, somando 9.600 em h215 e
1.080 em cada uma das três instâncias de escala. As 4.640 decisões
registradas combinam os 16 vetores h215 e os três casos de escala.
Os controles P5–P8 apontam aos vetores reutilizados e os registros
históricos sem medição preservam campos em branco. O [recibo de
verificação](evidence/mvp3_outputs_verification_20261214.json)
identifica o workbook e seu ZIP tabular.

Os totais buscam investimento e transporte pela chave caso e job. A
verificação por reordenação das abas de origem preservou os 30 objetivos e
os limites de VSS e EVPI.

A reprodução offline usa os scripts em `scripts/mvp3_outputs/`, na ordem abaixo.

1. `audit_mvp3_outputs.py --repo … --archives … --bundle … --s6 … --replication … --output audit.json`
   usa os TGZ, o ZIP v2, a consolidação S6 com os arquivos
   `sintese.json` e `limites-por-componente.csv` e o `analysis.json` da réplica.
2. `read_mvp3_scale_detail.py --repo … --archives … --bundle … --audit audit.json --output scale.json`
   reagrupa os resultados brutos da escala.
3. `build_mvp3_output_tables.py --repo … --bundle … --audit audit.json --scale scale.json --catalog … --s6 … --replication … --output tables.json`
   combina as tabelas com o catálogo de controles.
4. `node export_mvp3_outputs.mjs tables.json agrologistic_outputs_mvp3.xlsx <node_modules>`
   gera o Excel com `@oai/artifact-tool`. Os ajustes de fonte e impressão
   são aplicados antes da verificação do arquivo entregue.
   `verify_mvp3_outputs.py outputs.xlsx tables.json audit.json tables.zip receipt.json`
   confere os valores e fórmulas do XLSX e produz o ZIP de CSVs e o recibo.

As figuras comparativas, os painéis de eficiência e a revisão do artigo
seguem a partir dessa base, conforme o
[plano de encerramento](mvp3_closeout_coauthors_20261214.md).
