# Retomada; STO/K3 validado e K4 preparado — 02/12/2026

O pesquisador retomou explicitamente após a pausa e forneceu o retorno do
job2306597. O ambiente local voltou a responder. O arquivo
`docs/checkpoints/20261202_pause_long_sto_K3_pending.md` existe e foi lido:
a gravação anteriormente sem confirmação acabou efetivada. Preservar esse
registro histórico; esta retomada encerra a pausa, não cancela outros jobs.

## Identidade e resultado

Archive `mvp3-P0-sto-K3-results-v2-m384-terminal.tgz`,51.036.734bytes.
SHA-256 verificado:
`87d8b771814839027f824b4e5c47b015dc278850c922ba250259519b970467d7`.
Request confirma STO/P0/K3,h215,job2306597,mesma fonte6426d1b7 e baseline
cronológica44f9c672. Predecessor é o ledger K2 aceito da tentativa384GiB,
não a saída K2 com OOM. Recibos K1/K2 preservados exatamente no ledger K3.

OPTIMAL sob tolerâncias; objetivo total702.831.252.712,4854BRL;
cota702.809.756.937,1233BRL; gap relativo3,058454682984061e-5,
equivalente a **0,0030584547%**. Validação independente accepted,zero falhas,
vetores densos completos,sem ausentes,extras ou duplicatas. Tolerâncias
mantidas1e-5 absoluta e1e-8 relativa. Hash da validação confere com o recibo.

| Quantidade esperada no horizonte | Valor |
| --- | ---: |
| Demanda doméstica | 677.712.425,6518t |
| Entregas domésticas | 677.401.981,5385t |
| Serviço E[entregas]/E[demanda] | **99,9541923533%** |
| Demanda não atendida | **310.444,1133t** |
| Excesso estático | **6.133.585,7708t-período** |
| Excesso de recepção | **0t na tolerância** |
| Excesso de expedição | **0t na tolerância** |
| Custo econômico,sem quatro penalidades | 398.879.922.829,2089BRL |

Faltas positivas em três cenários: oferta baixa/demanda base,
oferta baixa/demanda alta e oferta base/demanda alta. O maior déficit
agregado por cenário é1.818.671,9762t em oferta baixa/demanda alta;
seu atendimento agregado é99,74442426%. Esses valores agregam produtos,
não são substitutos da verificação de beta por produto/cenário.
Excesso estático positivo em oito cenários; apenas oferta alta/demanda baixa
o zera dentro da tolerância. Recepção e expedição estão zeradas nos nove.

**Não satisfatório:** a média de serviço próxima de100% não substitui o
critério de quatro componentes nulas por cenário. Ledger STO active,
next_K=4,Kref=null. Ledger SHA:
`f6c6e8f86b8e56e6faa10caa3c46a59553a572d618c23ab129c89b2d8bd86755`.
DET continua satisfied/Kref4/next_K=null. Seu snapshot antigo no ledger
STO não autoriza reabrir DET ou executar DET/K5/K6.

## Recursos e verificação proporcional

Todos os registros Slurm COMPLETED0:0; root/batch/extern01:33:39 e
step01:33:38. ReqMem384GiB,intel-512,r1i3n12,32CPUs root e64 step.
MaxRSS step217.374.740KiB ≈207,30GiB. Pico nativo Gurobi295,499GB decimais,
de alcance distinto. Runtime nativo5020,4523s; construção266,2137s;
extração67,4550s. Não somar fases aninhadas ou atribuir diferenças de tempo
à memória isoladamente: os nós e a busca realizada diferem entre observações.

Mesmos model_config/solver_config de K2,exceto caminho do log. Capacidades
de referência e disponibilidade acumulada permanecem iguais; K muda os
tetos conforme o contrato. Identidades,cobertura,encadeamento e digest do
validador,custos/penalidades e razão de serviço foram conferidos localmente.
Reutilizada a validação independente conclusiva dos vetores originais;
não houve segunda revalidação integral nem carregamento de todos os fluxos
do grande result.json em RAM. Nenhum solver foi importado/executado.

Review: `docs/evidence/mvp3_sto_k3_mem384_2306597_review_20261202.json`.
Script local da análise: `tmp/review-sto-k3-2306597.py`.

## Próximo passo concreto

Preparado um caso **STO/P0/K4**,mesmo pacote v2 já instalado,384GiB,
intel-512,32CPUs,1nó/1tarefa,8h nativas/12h Slurm. Sem tuning preventivo,
alteração de tolerâncias,preços,modelo ou novos dados. Nenhum upload de
outro pacote é necessário. O predecessor é
`mvp3-results-20261201-v2/P0-sto-K3/ledger.json` da execução2306597.

Comandos completos:
`docs/mvp3_sto_K4_mem384_manual_20261202.md`.
Auxiliares: `output/npad-mvp3-sto-k4-m384-20261202-submit.sh` e
`output/npad-mvp3-sto-k4-m384-20261202-collect.sh`.
Estrutura reutilizada dos comandos K3 já checados; substituições de K,
predecessor,digest e saídas conferidas. Não há novo worker/qualificação.

**K4 não submetido; requer autorização própria de execução científica CLI.**
A retomada autoriza análise/preparação e não presume novos solves ou merge.
Depois do retorno K4: parar STO se satisfatório validado; caso contrário,
preparar apenas K5,sem antecipar K6. Cinco jobs Agro/dez globais continuam
como orçamento de trabalho; os estados CFL do snapshot da pausa são antigos
e não foram atualizados,alterados ou monitorados pelo agente.

Após fechar as referências,avaliar as comparações DET/STO e a etapa alpha/beta,
com reaproveitamento de P0 quando couber,sem computação redundante. Atualizar
os painéis finais da apresentação ES para14/12 com as referências e resultados
validados; o seu corte editorial anterior ainda não inclui estes novos dados.

Originais,OOM2305552,K2 aceito2306130,K3 e PR167 preservados. Sem nova
otimização,NPAD,commit/push,CI ou merge nesta retomada.
