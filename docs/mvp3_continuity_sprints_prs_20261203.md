# MVP3.0 — continuidade acadêmica, Sprints e PRs — 03/12/2026

## Situação científica consolidada

As quatro execuções β/K1 estão aceitas: DET90/2309971, STO90/2309972,
DET95/2309973 e STO95/2309974. Na grade inteira K=1..6, o menor K para
esses pisos é 1, com emergências permitidas e penalizadas, α ausente.
Não executar K2/K3 para procurar mínimos já demonstrados. Isso não prova
suficiência da capacidade regular: os quatro vetores têm excessos positivos.
P0 permanece encerrado em Kref=4 nos dois modos pelo critério distinto de
demanda não atendida e três excessos nulos, por cenário, sob tolerância.

As políticas α60/50 em K4 têm DET/P3 e DET/P4 aceitos; STO/P3 também aceito.
STO/P4/2309702 continua pendente de retransmissão íntegra do arquivo original.
Não repetir solver, submissão ou coleta para resolver transferência. Os
perfis combinados reutilizam vetores e cotas documentadas quando os novos
pisos já são satisfeitos; não atribuir novo estado ou tempo nativo à reutilização.

## Inventário real de integração

A consulta direta ao GitHub em 03/12 encontrou zero PRs abertas. PR167 já
foi integrada em develop em d0692bbc; PR166, do plano EN Rev4, também foi
integrada em 24/11. Não há PR167 a reabrir ou PR editorial aberta a encerrar.
O trabalho posterior está no checkout codex/mvp3-single-case-20261201.
Preservar o checkout, as alterações preexistentes e todos os originais.

Preparar duas unidades de revisão, evitando uma PR por tarefa administrativa:

| Unidade | Base e destino | Conteúdo | Critério de encerramento |
|---|---|---|---|
| Integração funcional MVP3 pós-PR167 | develop → develop | Calendário v2, entradas P0/α/β, testes sem solver, manuais e evidências pequenas | Revisão do diff explícito, checks proporcionais e CI aplicável; autorização própria do merge |
| Revisão editorial EN e reunião ES | Dependente da integração; destino develop | Discussão EN dos resultados, limites científicos, apresentação ES e notas | Manter Draft aberta até corte editorial e revisão dos coautores; não incluir no merge funcional |

Os números e heads das novas PRs serão registrados somente após sua criação.
Nenhum pacote privado, vetor completo, licença, TGZ ou diretório tmp/output
deve entrar na PR pública. Não incluir a normalização incidental LF/CRLF.

## Sprints até a reunião de 14/12/2026

| Sprint / janela alvo | Trabalho | Saída verificável / PR |
|---|---|---|
| S2-C, 03–04/12 | Consolidar os quatro β/K1, fechar buscas e integrar calendário/entradas já executadas | PR funcional pronta para develop; matriz de resultados, gaps, unidades e proveniência |
| S2-D, 04–07/12 | Recuperar STO/α50; sintetizar A1–A5 a partir dos vetores existentes | Tabelas de investimento, destino do grão, estoques e componentes de custo; nenhum solve redundante |
| S3-E, 05–10/12 | Interpretar Kref4 versus β/K1, efeito de α e diferença β95−β90 | Revisão EN em Draft e apresentação ES atualizada; distinguir custo econômico e objetivo penalizado |
| S3-R, 11–13/12 | Revisão cruzada das cifras e corte do material | Mesmo conjunto de dados para texto, tabelas e apresentação; pendências explícitas |
| Reunião, 14/12 | Apresentar resultados e decidir escala/contrastes adicionais | Decisões dos coautores; não presumir nova campanha h300/h400/h500 |

As datas são metas, não garantia de disponibilidade ou aprovação. Se STO/P4
continuar sem arquivo íntegro, manter a célula pendente; as demais conclusões
não dependem de refazer esse job. Não criar nova sprint de infraestrutura.

## Contrato de robustez e escopo

Reutilizar S1-Q aceita e verificações físicas/econômicas existentes. Executar
checks locais sem solver proporcionais às alterações materiais e os checks
normais de integração. Nenhuma nova otimização, job NPAD, tuning, repetição
de coorte ou intervenção em CFL é necessária para esta continuidade.
Execução científica permanece manual pelo pesquisador; merge exige aprovação
própria conforme AGENTS.md. Preparar primeiro uma PR concreta e revisável.

Custos econômicos dos incumbentes não são ótimos econômicos separados.
Diferenças DET/STO não estimam VSS/EVPI. Emergência estática acumulada usa
t·período; recepção/expedição usam t. Preservar folgas positivas, inclusive
as pequenas de STO/P3. Timeout ou ausência de incumbente não provam inviabilidade.

## Fontes

- docs/checkpoints/20261203_beta_K1_all_four_accepted_closed.md
- docs/evidence/mvp3_beta_K1_all_four_summary_20261203.json
- docs/evidence/mvp3_reference_status_20261201.json
- docs/checkpoints/20261202_sto_P3_accepted_P4_transfer_incomplete.md
- docs/mvp3_academic_working_contract_20261130.md
