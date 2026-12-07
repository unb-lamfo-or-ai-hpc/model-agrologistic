# P5–P8, A1–A5 e intervalos concluídos — 03/12/2026

O pesquisador retomou com máxima autonomia e solicitou P5–P8, síntese A1–A5,
intervalos numéricos e diagnóstico de coletas faltantes. A campanha corrente
está coletada: **16 vetores originais aceitos, nenhuma coleta terminal pendente**.
As transferências STO95/2309974 e STO/alfa50/2309702 estão resolvidas. Não repetir
jobs ou collect por seus problemas históricos de transferência.

## P5–P8 e limites da campanha

Oito certificados aceitos em K4: DET/STO P5/P7 reutilizam P3; P6/P8 reutilizam P4.
Todas as linhas beta/alfa foram verificadas por produto/cenário. A cota original
de Z transfere do problema alfa, superconjunto com objetivo idêntico. Não foram
criados tempo, estado nativo ou observação independente para reutilizações.
STO/alfa50: mínimo produto/cenário reconstruído **99,8090050108%**, substituindo
a cota suficiente anterior 99,7249826613%. Serviço agregado continua
99,9764281981%; falta positiva continua 159.749,030467t esperadas.

P0 Kref4 e mínimos beta90/95 K1 com emergências permanecem encerrados.
Nenhum novo K, solver, licença, NPAD, CFL ou merge foi executado. Originais,
PR167, v1–v4, tentativa OOM e todos os ledgers/recibos preservados.

## Síntese e intervalos

Evidências: `docs/evidence/mvp3_a1_a5_20261203/`.
160 balanços produto/cenário, 9.600 contas mensais e 3.440 decisões warehouse.
Streaming integral dos 16 vetores, cobertura densa conferida, soma exata dos
binary64 exportados via acumulador inteiro. Retidos resíduos positivos e negativos.
Reutilizada a validação primal original; nenhum novo modelo foi construído.

Resíduo máximo de massa no horizonte: 0,0000793048620409t. Resíduo doméstico
mensal agregado máximo: 0,0000042741071411t. São resíduos de reconstrução;
a aceitação continua baseada nas linhas e tolerâncias originais, não em um
limiar inventado para totais agregados.

A3 separa t-período estático de t de falta/recepção/expedição e suas parcelas
monetárias. A4 exporta todas as decisões e usos esperados, inclusive imóveis
inalterados/fechados; não inventa geografia a partir dos códigos. A5 entrega
12 contrastes condicionais observados e 18 menus modo/política-alvo K4.

Envelopes de reconstrução usam a=1e-5,r=1e-8 e orçamento original de arredondamento.
Custos: envoltória original/reconstruída por componente, expandida e somada com
arredondamento externo. Serviço: razão de somas binárias exatas, envoltória com
1-falta/demanda e tolerâncias das linhas domésticas. Não são ICs nem cotas dos
ótimos econômicos individuais. Gap nativo de Z não foi reaproveitado como intervalo.

Pior(A) contra melhor(B), estrito em ao menos uma dimensão, sem epsilon de
preferência. Em P0-alvo K4: três vetores DET e cinco STO dominados certificados.
Igualdade de serviço com intervalos sobrepostos deixa várias comparações
não resolvidas. STO/P3 domina STO/P4 sob alfa60; sob alfa50, P3 é inadmissível.
Não chamar os restantes de fronteira global comprovada.

Estoques finais (Mt): DET P0/P3/P4=4,811400/25,628198/99,673822;
STO esperados=5,329417/32,820401/99,714063. Todos os 69 candidatos abertos em
todos os vetores. Existentes expandidos K4 P0/P3/P4: DET102/143/144,
STO102/144/145. Retenção final e exposição acumulada não são a mesma medida.

## Editorial, apresentação e continuidade

PR168 já merged em develop:3f751902d5e3e755b3fab9edaf69149920f01c13.
PR169 continua Draft/open contra develop. Alterado somente o artigo a partir
da metodologia. Prefixo protegido PR157:32.417bytes, SHA
d3c2e166f0e98692dbcced72fe7e308ecc90926702b856e2312cc68261ca5ea1,
reconferido idêntico. PDF, fonte author-review, bibliografia e Apêndice A intactos.

Apresentação ES na mesma página page_6a6df9b6907481919b829b03d54a576b,
48slides, estado25, três gráficos nativos. Dois painéis observados DET/STO
substituem a reserva do slide46; coordenadas paralelas e gráfico com terceira
coordenada/intervalos entregues em HTML científico independente. Slides
alterados renderizados; tabela33 e gráficos46/47 inspecionados; ajuste de
etiqueta e marcadores de conclusão renderizados novamente. K mostrado1–4.
Revisão dos coautores e seleção editorial dos resultados continuam; nenhuma
coleta adicional é requisito desta síntese. Mapa com localização verificada
ou novos experimentos seriam extensões distintas, não lacunas de coleta.

Cinco testes locais sem solver e Ruff passaram. Fonte científica reconferida:
6426d1b705872d148955839005d95f4aff06b6d6992d1e435fe2e252474afe7b.
Nenhuma qualificação nativa repetida. Uso ordinário ainda disponível na última
consulta de88%; nenhum reset/crédito consumido. Se atingir o limite de5h,
parar e solicitar autorização explícita antes de recorrer a créditos.
