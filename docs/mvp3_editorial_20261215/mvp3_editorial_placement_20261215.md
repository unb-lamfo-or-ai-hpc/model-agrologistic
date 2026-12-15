# Seleção editorial das figuras e regra de dominância

Esta proposta usa o atlas da PR #184 e a edição S7-E da PR #183 no
commit 067411616c993e4c14b2c27ad7c14d3074dc0598. O patch de
revisão altera dois trechos do artigo e a subseção G3 do suplemento.
A montagem final das figuras fica sujeita à seleção dos coautores.

## Artigo

Recomendo **F06** para explicar por que os dois modos adotam K4 e
**F03** para explicar a diferença de custo entre h300 e h500. Cada
uma responde a uma pergunta que as tabelas atuais deixam distribuída
entre várias observações. Manter a figura de disposição do grão, os
mapas e a figura de eficiência já presentes na edição S7-E. As
figuras F11a e F11b detalham essa última no Apêndice G.

| Figura | Local recomendado | Justificativa e leitura |
|---|---|---|
| F06 | Resultados de h215, após a identificação de K4 em P0 | Mostra quais quantidades ainda impedem o aceite a cada K. DET já atende toda a demanda em K3 e conserva excesso estático. STO ainda apresenta falta e excesso estático. K4 satisfaz o critério em ambos. Manter os quatro painéis e seus eixos em toneladas ou toneladas-período, conforme o caso. |
| F03 | Resultados de escala, após a tabela de objetivos, limites e gaps | Explica a queda de BRL 10,192 bilhões de h300 a h500. A redução de BRL 10,745 bilhões no transporte supera o aumento da estocagem de BRL 0,596 bilhão. O investimento também cai, em BRL 0,043 bilhão. Tratar a diferença como contraste entre redes observadas. |

**Chamadas propostas em inglês.** Usar a numeração definitiva da
edição quando as figuras forem inseridas.

> Figure F06 shows the four quantities used to assess each neutral
> h215 plan. The panels distinguish domestic shortage and the three
> capacity excesses.

> At K3, the deterministic plan serves all domestic demand and
> still uses excess static capacity. The stochastic plan also has
> a positive shortage. K4 satisfies the four tolerance checks in
> both modes.

> Figure F03 separates the change in the penalized objective
> between the accepted h300 and h500 networks into its economic
> components. The declared penalties are zero for both cases.

> The lower transport cost accounts for most of the reduction in
> the objective. Higher inventory cost offsets part of this
> reduction. This comparison describes the two observed networks
> and their respective arc sets.

## Apêndices

| Figura | Local recomendado | Justificativa e leitura |
|---|---|---|
| F01 | G5, escala | Documenta os níveis de custo em cada rede e a coincidência entre custo econômico e objetivo penalizado. |
| F02 | G5, após F01 | Mostra a trajetória de cada componente nas quatro redes. As escalas verticais são próprias de cada componente. |
| F04 | G5, investimento | Abre o investimento em instalação, expansão e granelização. O detalhamento explica como a contagem de instalações pode subir com um gasto de investimento ligeiramente menor. |
| F05 | G5, transporte | Identifica a contribuição das famílias de arcos. O manuseio já está incluído onde o modelo o cobra. |
| F07 | G5, capacidade e uso | Separa limites iniciais, limites regulares e uso médio. Trata-se de totais da rede. O uso agregado pode conviver com pressão localizada. |
| F08 | G5, decisões de instalação | Conserva a distinção entre indicadores e instalações. Complementa a leitura do mapa h215 que já está no artigo. |
| F09 | G5, estoques de escala | Apresenta 60 meses, dois produtos, nove cenários e a média equiprovável. As escalas são comuns entre tamanhos para cada produto. |
| F10 | E, evidência geográfica | Mostra a localização da capacidade realmente instalada nas quatro redes STO/P0/K4. Complementa os mapas existentes de cobertura da rede e do contraste DET/STO em h215. Usar duas linhas de mapas ou página em paisagem na versão diagramada. |
| F11a | G3, política e dominância | Explicita o contraste que varia K, beta ou alfa, com as demais condições fixadas. |
| F11b | G3, junto à matriz de admissibilidade | Mostra a projeção de serviço e custo no menu comum P0/K4. A matriz conserva o contexto dos demais menus. As barras no painel e os CSVs mostram os limites das três coordenadas. |
| F12 | G5, recursos da escala | Reúne dimensões, tempos por fase, memória e marcos de gap. Manter os rótulos das plataformas e as bases das medições para que as diferenças entre Intel e AMD sejam lidas no contexto correto. G4 continua como o detalhamento da computação em h215. |

O HTML permanece no material de apoio digital. Em uma versão impressa,
a matriz de admissibilidade, as figuras estáticas e as tabelas com
caso, job e limites permitem verificar a análise. Conservar o
Apêndice A integral. Para cada nova figura, inserir uma chamada
antes do elemento e um parágrafo de interpretação depois da legenda.

## Regra aplicada na cópia editorial

O artigo dedica um único parágrafo de métodos à definição. O resultado
no menu de referência indica três entre oito vetores DET e cinco entre
oito vetores STO com dominador certificado.

Na subseção G3 do suplemento, a descrição formal primeiro identifica
os vetores que cumprem a política-alvo por produto e cenário. A
comparação usa custo econômico, penalidades monetárias de capacidade
e serviço doméstico agregado. Para certificar que A domina B, o
limite superior de A deve ser menor ou igual ao limite inferior de B
em custo e penalidades, e o limite inferior de A deve ser maior ou
igual ao limite superior de B em serviço. Ao menos uma desigualdade
deve ser estrita. As estimativas vêm dos intervalos de consistência da
reconstrução. Um vetor sem dominador certificado permanece elegível
na comparação observada. A fronteira global requer evidência sobre
todas as soluções factíveis.

G3 inclui um exemplo em que o plano STO do teto de exportação de 60%
domina o de 50% no menu de 60%, onde ambos são admissíveis. O plano
de 60% fica fora do menu de 50%. Em DET, os intervalos de serviço
dos dois planos de teto se sobrepõem, impedindo certificar a mesma
direção pela vantagem de custo.

## Entrega e verificação

O [patch editorial](mvp3_s7e_dominance_20261215.patch) aplica o texto
à edição S7-E identificada acima. As cópias de revisão em PDF têm o
resumo no artigo e o procedimento completo no Apêndice G3. As
figuras novas continuam no atlas até a revisão da seleção.

A revisão de legibilidade do atlas reposicionou os valores nas
extremidades em F01 e F02 e afastou a segunda linha de rótulos em
F08. A legenda interpretativa de F06 explicita a tolerância em K4 e
a unidade do excesso estático. As coordenadas, os menus, os
certificados de dominância e o painel interativo são os mesmos da
versão auditada. [Recibo da revisão gráfica](../evidence/mvp3_figure_editorial_receipt_20261215.json)
