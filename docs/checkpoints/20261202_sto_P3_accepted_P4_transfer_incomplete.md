# STO/P3 aceito; STO/P4 com transferência incompleta — 02/12/2026

O pesquisador forneceu os caminhos locais e SHA dos dois arquivos terminais
STO/P3 e STO/P4. A análise não executou modelos, não acessou NPAD, não
alterou originais e não fez merge. O estado científico atual é três retornos
α aceitos (DET/P3,P4;STO/P3) e um retorno pendente de arquivo íntegro(STO/P4).

## STO/P3/K4 — job2309701 aceito

SHA original conferido:
`b1a4a975dd4fed2f1e2fd0712642223c899dcb6bfd86d3bb4952da15fd504850`.
Arquivo51.113.984bytes. Request/fonte científica6426d1b7,baseline
cronológico44f9c672,ledger P0/K4 referência7149d237,configuração do modelo
e solver conferem com a preparação; K4,α0,60,β ausente,população215.

Native OPTIMAL sob tolerâncias,gap0,0050897723%. Validação independente
original accepted,zero falhas,vetores completos e18linhas α aceitas sem
omissões. Atendimento100% em todos os nove cenários, falta zero em cada um.
Teto de soja ativo nos seis cenários de oferta base/alta; milho não ativa
α60%. Oferta baixa mantém soja abaixo do teto. Não misturar essa verificação
por cenário com uma média de exportação/oferta entre cenários.

| Indicador | Resultado |
|---|---:|
| Objetivo total penalizado | R$8.300.540.151.255,52 |
| Limite inferior | R$8.300.117.672.658,73 |
| Custo econômico sem penalidades | R$404.892.323.220,85 |
| Variação econômica descritiva ante STO/P0/K4 | +4,153188% |
| Excesso estático esperado | 175.458.544,3884t-período |
| Emergência de recepção esperada | 13,3333t |
| Emergência de expedição esperada | 282,9013t |
| Falta esperada | 0t |
| Tempo Slurm | 00:48:07 |
| MaxRSS step | 49.342.992KiB=47,0571GiB |

Quantidades esperadas ponderadas por probabilidades1/9. Excesso estático
positivo em sete cenários,recepção em dois e expedição em um. Os valores de
recepção/expedição estão acima da tolerância congelada; não arredondar para
zero. Os quatro registros Slurm terminaram COMPLETED/0:0,384G,root32CPUs,
step64CPUs,r1i3n14. Tempo/custo não estabelecem comparação causal entre nós
ou VSS/EVPI. O gap é do objetivo penalizado, não da componente econômica
isoladamente. Custos econômicos descrevem o vetor aceito.

A revisão local reutilizou a validação independente concludente original e
conferiu identidades,baseline,configuração,recibos,probabilidades,linhas α,
cobertura e contas. Não repetiu validação vetorial integral nem qualificação
nativa. O JSON original de3,487GB foi lido com memória limitada.

**STO/P5 e P7 podem reutilizar o vetor P3**, pois vetores completos não
negativos e falta zero em cada cenário implicam falta zero por produto/
cenário, satisfazendo β90/95. Registrar origem2309701,sem novo status ou
tempo nativo. Mesmo objetivo e inclusão de conjuntos factíveis permitem
transferir o limite P3 com gap0,0050897723%,sem alegar ótimo exato.
DET/P5,P7 já reutilizam DET/P3;DET/P6,P8 reutilizam DET/P4. A análise
STO/P6,P8 depende do retorno P4 íntegro.

## STO/P4/K4 — arquivo local incompleto, resultado não classificado

Job informado2309702,coleta terminal reportada pelo pesquisador. Arquivo
`mvp3-P4-sto-K4-policy-v1-terminal-2309702.tgz`,43.778.048bytes no local.

- SHA esperado informado:
  `e09d925f976d0b9944459380963861c6ada9a76390bd85a0473301a739e73182`.
- SHA local obtido e confirmado em segunda leitura:
  `c89601e0f2c4c78383c8b302966d24cc180307444d7d127fd7967412ff2c92ca`.
- Leitura gzip concluiu com `EOFError`, após3.028.287.488bytes descomprimidos.

Isso identifica um arquivo local truncado, não uma falha do solver ou prova
de resultado inválido do job. Não atribuir objetivo,gap,serviço,estado final
Slurm ou validação científica a P4 enquanto não chegar o arquivo íntegro.
Não promover os perfis STO/P6,P8 por analogia com DET ou P3.

Preservar a cópia incompleta e baixar novamente via MobaXterm o MESMO TGZ
já coletado em
`/home/vrrcelestino/model-agrologistic-mvp30/mvp3-P4-sto-K4-policy-v1-terminal-2309702.tgz`.
Usar outro nome/pasta local de destino para manter a cópia atual e informar
o novo caminho. Não repetir submit,collect ou solver e não sobrescrever
evidências. O arquivo íntegro deve reproduzir o SHA esperado acima.

## Continuidade preservada

P0/DET e STO permanecem satisfatórios em Kref4,sem K5/K6. Os excessos dos
testes α não reabrem a busca de referência. Todos os starts2309699–2309702
e respectivas coletas estão consumidos. Nenhuma intervenção em jobs ou
controlador CFL e nenhuma consulta de fila atual pelo agente. Snapshots CFL
anteriores continuam históricos,sem inferência de seus estados atuais.

A investigação adicional de β em K1–K3 permanece proposta e não autorizada
para execução: K3 é o menor testemunho P0 observado para90/95 por produto/
cenário nos dois modos,mas K mínimo viável com β explícito não foi provado.
Ver `docs/mvp3_beta_service_frontier_20261202.md`. Não executar novos casos
em decorrência desta análise ou do problema de transferência.

Evidência principal:
`docs/evidence/mvp3_sto_P3_K4_2309701_review_20261202.json`.
Diagnóstico de arquivo:
`docs/evidence/mvp3_sto_P4_2309702_transfer_incomplete_20261202.json`.
