# MVP3.0 — continuidade acadêmica e encerramento — atualizado em 04/12/2026

Esta revisão substitui o planejamento prospectivo de 03/12, preservado no Git.
A campanha corrente está executada, coletada e analisada. Não há arquivo
terminal pendente nem nova otimização necessária para fechar esta coorte.

| Sprint | Situação em 04/12 | Saída / integração |
|---|---|---|
| S1-M / I / Q | Concluídas | Método, implementação e qualificação pública aceita; PR167 integrada |
| S2-A / B | Concluídas | P0/K1–K4 e quatro políticas alfa/K4; originais e tentativa OOM preservados |
| S2-C | Concluída e integrada | Quatro beta/K1 aceitos; PR168 merged em develop, 3f751902 |
| S2-D | Concluída | 16 vetores, oito certificados P5–P8, síntese A1–A5 e intervalos numéricos |
| S3-E | Preparação editorial concluída | Artigo EN a partir da metodologia; apresentação ES revisada para 14/12 |
| S3-R | Revisão técnica concluída | Conciliação de cifras, admissibilidade, instalações físicas, estoque e materiais; revisão científica dos coautores pendente |

Nova diretriz de 04/12: preparar todas as PRs abertas para develop. Há somente
PR169; ela poderá passar a Ready for review após CI do head final, permanecendo
aberta e sem merge. A revisão EN/ES e os ajustes
de integração pertencem a essa PR; não criar outra PR administrativa. O merge
precisa de autorização própria. A avaliação científica dos coautores continua
pendente e não é substituída pelo estado Ready. PR167 e PR168 não serão
reabertas. O relatório de CI da nova revisão deve ser associado ao seu head;
não tratar os resultados anteriores como aprovação do novo head.

## Resultados fechados e limites

P0 para em Kref4 em DET e STO. É a primeira referência satisfatória observada,
não uma prova de inviabilidade de qualquer plano sem excessos em K3. Os pisos
beta90 e beta95 têm mínimo inteiro K1 comprovado nos dois modos, **com
emergências permitidas**. Não reabrir essas buscas; não executar K5/K6.
P5/P7 reutilizam P3; P6/P8 reutilizam P4 em K4, com as cotas e proveniências
originais, sem novo estado nativo, tempo ou observação independente.

STO/alfa50 está íntegro e aceito: mínimo produto/cenário 99,8090050108%,
agregado 99,9764281981%, falta esperada positiva de 159.749,030467 t de milho.
Não reportar serviço integral nem arredondar excessos positivos para zero.

A revisão A4 corrige a interpretação de abertura: DET/P0/K4 tem 69 indicadores
binários ativos, mas **65 candidatos com capacidade instalada positiva**; os
quatro restantes têm capacidade e atividade nulas. Os outros 15 vetores têm
69 candidatos instalados. A aceitação e as decisões originais permanecem.

Conservação de oferta obrigatória, ausência de descarte, entrega limitada pela
demanda e teto alfa implicam I_final >= max(0,I_inicial+(1-alfa)oferta-demanda).
Em alfa50, a soja exige 99,673822 milhões de toneladas finais em DET e a mesma
cota esperada em STO. O inventário terminal livre permite essa acumulação.
Não interpretá-la como reserva recomendada ou como efeito exclusivo de
capacidade insuficiente. Foram verificadas 40 linhas produto/cenário.

Os menus multivariados preservam os K de origem e comparam admissibilidade
sob a mesma política-alvo K4, separando DET/STO. Dominância robusta usa
pior(A) contra melhor(B), estrita em alguma dimensão. Relações com intervalos
sobrepostos continuam sem decisão; não há certificado global de Pareto.
Os intervalos são de reconstrução numérica, não estatísticos. O gap de Z
não certifica otimalidade separada do custo econômico; DET–STO não é VSS/EVPI.

## O que falta para concluir o MVP3.0 acadêmico

1. Revisão dos coautores sobre a interpretação, hipóteses de estoque final,
   emergências e seleção dos resultados. Fonte científica e coletas já fechadas.
2. Corte editorial e ensaio da apresentação ES; incorporar ajustes justificados
   apenas nas seções autorizadas do artigo EN.
3. CI aplicável no head final, revisão do diff e autorização própria para merge
   da PR169 em develop. Publicação em main/Pages é uma decisão separada.

Não são requisitos automáticos desse encerramento: nova campanha h300–h500,
sementes ou tuning adicionais, variante sem emergências, descarte/oferta
endógena, estoque terminal prescrito, mapa ou estimação VSS/EVPI. São extensões
com pergunta, desenho e execução manual próprios se os coautores as escolherem.

| Janela proposta | Atividade restante |
|---|---|
| 05–10/12 | Revisão científica e editorial dos coautores |
| 11–13/12 | Ajustes, ensaio e congelamento do material da reunião |
| 14/12/2026 | Apresentação e decisões sobre interpretação/extensões |
| Após corte aprovado | Solicitar autorização específica para merge PR169 |

Título, resumo, introdução, pergunta, objetivos e referencial PR157 continuam
protegidos; o prefixo de 32.417 bytes é idêntico. Artigo de revisão e slides
nunca substituem silenciosamente a edição aprovada. Evidência atual:
`docs/evidence/mvp3_s3r_20261204/`; guia de reunião:
`docs/mvp3_meeting_20261214_review_20261204.md`.
