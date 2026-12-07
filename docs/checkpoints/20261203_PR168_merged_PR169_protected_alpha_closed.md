# PR168 integrada; artigo protegido; alfa encerrado — 03/12/2026

## S2-C e autorização

O pesquisador autorizou expressamente o merge da PR168 em develop.
Head aprovado e reconferido:e7902bd286e40c9cf5d98cd2fccecc39ceed4bd4,
com todos os checks aplicáveis concluídos. Merge confirmado:
`3f751902d5e3e755b3fab9edaf69149920f01c13`.
PR168 está merged;PR169 foi retarget para develop e continua Draft/open.
Não houve merge da PR169 nem intervenção em HPC/CFL.

## STO/alfa50 resolvido, sem repetir o experimento

Arquivo correto retransmitido pelo pesquisador:
`C:\Users\cvict\OneDrive - unb.br\Posdoc\Temp Codex\model-agrologistic\mvp3-P4-sto-K4-policy-v1-terminal-2309702.tgz`.
51.138.736bytes,SHA256
`e09d925f976d0b9944459380963861c6ada9a76390bd85a0473301a739e73182`.
O arquivo anterior43.778.048bytes/SHA c89601e0... era truncado; seu registro
diagnóstico permanece histórico. A retransmissão correta resolveu o problema.
Nenhuma nova coleta,submissão,otimização ou licença foi necessária.

Leitura streaming integral do TGZ com resumo limitado em memória; result.json
original3.487.451.386bytes,SHA a215224757d1093709d5412591e30bd21e143109459d25053a7009976d98d087.
Fonte/caso/baseline/calendário/configuração,recibos,cobertura densa,pesos,
18linhas alfa e contas conferidos. Reutilizou-se a validação original completa,
accepted/zero falhas; não se repetiu validação vetorial integral ou solver.

| Medida | STO/P4/K4,job2309702 |
|---|---:|
| Estado nativo |OPTIMAL sob tolerâncias|
| Gap de Z |0,0051380245%|
| Serviço agregado esperado |99,9764281981%|
| Custo econômico |R$429.156.411.929,21|
| Falta esperada |159.749,030467t|
| Excesso estático esperado |799.496.174,606077t-período|
| Recepção excedente esperada |13,333333t|
| Expedição excedente esperada |2.701,722794t|
| Slurm |4registros COMPLETED/0:0;00:46:13|

Falta positiva em4cenários; excesso estático em9; recepção/expedição em2.
Isso não invalida o perfil alfa nem reabre a referência P0. Não afirmar
serviço100% neste perfil. Diferença de serialização entre objetivo do summary
e result≈R$0,0390625 registrada,compatível com a regra congelada de reconstrução;
ambos originais preservados,sem arredondar ou substituir valores.

P6/P8 STO podem reutilizar esse vetor e a cota original: para cada produto,
a falta positiva não excede a soma positiva do cenário; essa soma está abaixo
de5% da demanda de CADA produto/cenário. Logo,beta90/95 são satisfeitos.
Cota inferior conservadora do serviço por produto/cenário99,7249826613%;
não é seu mínimo exato reconstruído. Não usar o argumento de falta nula de P3.
Revisão: `docs/evidence/mvp3_sto_P4_K4_2309702_review_20261203.json`.

## S2-D: janela atual coletada

16vetores únicos aceitos:oito P0,quatro alfa,quatro beta. CSV/JSON coletados
por `scripts/collect_mvp3_observed_frontier.py`. Reutilizações combinadas não
acrescentam solves. P0 Kref4 e mínimos beta K1 com emergências continuam
encerrados. Não lançar outros K,remover emergências ou repetir casos aceitos.
Continuam A1–A5 espacial/mensal e intervalos das coordenadas da fronteira.

## S3-E: proteção editorial obrigatória

O artigo-base é Artigo-PR157-MVP2-final.pdf,36páginas,SHA
f2bae48b4784a3603e76b068fa87e12023ca4054acc1614a4c63051f7b9c3793.
Fonte aprovada main.tex:SHA c80c04f711ff83a4bb3f757b76cfff1188a772a2df0535674d4036084c52d768.
Título,resumo,introdução,pergunta,objetivos e referencial teórico são IMUTÁVEIS
sem nova instrução expressa. Recuperados integralmente no derivado
`manuscript/mvp3-review/main.tex`;primeiros32.417bytes idênticos ao original,
SHA d3c2e166f0e98692dbcced72fe7e308ecc90926702b856e2312cc68261ca5ea1.
O primeiro ponto editado é Materials and methods. O original author-review,
PDF,bibliografia e Apêndice A não foram alterados. Nenhum PDF novo compilado
ou publicado. O novo texto EN é Draft,com resultados históricos MVP2 e
cronológicos MVP3 identificados como coortes distintas.

## Apresentação ES

Mesma página Spaces:page_6a6df9b6907481919b829b03d54a576b.
Artifact:artifact_external_497c0bbc-9fff-49eb-8386-75bd874e6147.
48slides,estado21:pergunta PR157 recuperada em espanhol no slide2;
alfa/beta com runs Cambria Math e nomes legíveis;faixa exposta somente K1–4.
Cinco slides adicionados antes do fechamento para construção,coleta,
dominância,espaço para gráficos e interpretação da fronteira multivariada.
STO/alfa50 e total16 incorporados;48slides renderizados em lotes,painéis
modificados inspecionados,última correção localizada re-renderizada.
Snapshot e metadados salvos em `docs/presentations/20261203_author_comments_ES_20261214/`.

Fronteira:menor custo econômico,maior serviço agregado e menor penalidade de
capacidade. Separar DET/STO,K fixo e menus entre K;verificar admissibilidade
sob cada política. Classificação atual é de coordenadas pontuais;dominância
robusta aguarda intervalos numéricos por coordenada. Não confundir gap de Z
com intervalo estatístico,certificado de ótimo econômico ou Pareto global.
Figuras ausentes permanecem espaços explicitamente reservados,sem pontos
simulados,interpolação ou ranking definitivo.

## Continuidade

Manter PR169 Draft contra develop. Revisar e completar somente metodologia
em diante,com A1–A5 e interpretação científica até11–13/12,reunião14/12.
Não solicitar repetição de STO/alfa50:transferência e análise estão concluídas.
Preservar originais,tentativas,ledgers,PR167 e fonte científica6426d1b7.
Próximo merge e qualquer nova execução científica exigem seu próprio escopo;
não são inferidos deste checkpoint.
