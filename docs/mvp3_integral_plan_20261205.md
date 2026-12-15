# Plano integral do Model Agrologistic MVP3.0 — 5 de dezembro de 2026

> O [roteiro de encerramento de 14/12/2026](mvp3_closeout_coauthors_20261214.md) incorpora as decisões da reunião de coautores. Ele estabelece a ordem vigente das entregas, os critérios de aceite e o cronograma indicativo até a preparação da submissão. O texto abaixo registra o planejamento anterior.

O MVP3 investiga como o tamanho da rede, a oportunidade de investimento
e as políticas de serviço e exportação afetam as decisões de armazenagem
e a qualidade que se consegue atingir dentro de um orçamento de computação.
A campanha cronológica de h215 está coletada. A extensão STO/P0/K4
entregou vetores aceitos em h300, h400 e h500. A síntese de 07/12
reúne a análise agrícola, as medidas por fase e os marcos de qualidade.
O estudo de escalabilidade da PR157 permanece identificado por seus
dados, formulações e configurações históricas.

## Base científica e editorial

O plano EN Rev4 aprovado na PR166 fornece pergunta, objetivos, populações,
rede e estrutura experimental. A especificação S1-M e o contrato acadêmico
atualizam a configuração executada. O quadro de 24 execuções de Rev4 fica
como registro do desenho anterior. A campanha executada usa calendário v2
2021–2025, DET/W e STO/W com nove cenários equiprováveis, Gurobi 14 nativo
em CPU, seleção automática de método e threads, e objetivo econômico com
quatro penalidades. As referências P0 usam K1 a K4 e encerram por modo na
primeira configuração satisfatória observada. As políticas testam beta90/95
em K1 e alfa60/50 em K4. Os oito certificados P5–P8 reutilizam os vetores
alfa que também satisfazem os pisos beta. O conjunto totaliza 16 vetores
originais aceitos.

A transferência DELL5300, a revisão de leitura dos apêndices e o checklist
editorial da edição da PR157 orientam a entrega. Recuperam-se a estrutura
Elsevier, as referências autor–ano, as equações e tabelas editáveis, os
mapas e a orientação para reprodução. O artigo preserva título, resumo,
introdução, objetivos e referencial, com atualização da metodologia em
diante. O suplemento preserva A–F e acrescenta a documentação dos novos
resultados em G. O Apêndice A segue incorporado integralmente a partir do
mesmo PDF original. As fontes editáveis permitem atualizar esses dois
documentos em conjunto à medida que os experimentos avançarem.

## Etapas e entregas

| Etapa | Situação e próximo resultado | Integração |
|---|---|---|
| Transição T0–T3 | Compatibilidade, custódia, dados v2 e plano Rev4 estabelecidos. Preservar versões, hashes, ordenação e cobertura das fontes. | Referências e recibos já versionados, incluindo PR164 e PR166. |
| S1-M/I/Q | Formulação dos quatro componentes, ativação física, β/α/K, implementação e controles públicos aceitos. | Fundação PR167. |
| S2-A/B/C | Referências DET/STO K4, quatro casos β/K1 e quatro casos α/K4 validados. Preservar a tentativa STO/K2 interrompida e sua repetição aceita. | PR168 integrada. |
| S2-D | Síntese A1–A5, reutilizações P5–P8, intervalos e comparação empírica por modo e política. Telemetria disponível de h215 consolidada a partir dos originais. | Evidência e revisão na PR169. |
| S3-E/R | Restaurar artigo e apêndices da PR157, atualizar a interpretação h215 e verificar PDFs e figuras. Preparar leitura dos coautores para 14/12. | PR169, com avaliação científica dos autores e integração mediante autorização. |
| S4a | h300 STO/P0/K4 aceito no job 2316808. Réplica h215/K2 instrumentada no job 2315696 e preservada em separado. | PR170 para escala e PR171 para telemetria h215/K2. |
| S4b | h400 STO/P0/K4 aceito no job 2316809, no mesmo nó AMD, com a mesma alocação de h300. | Série v2 e recibo próprio. |
| S4c | h500 STO/P0/K4 aceito no job 2316810. Evidência computacional e lançamentos v1 preservados. | Série v2 e recibo próprio. |
| S2-R e diagnóstico S3 do Rev4 | Repetições ou tratamentos dirigidos por uma dúvida concreta que a evidência corrente não resolver, com condições comparáveis e orçamento definido. | Incremento específico se necessário. |
| S5 | Análise h215–h500 consolidada no artigo e no Apêndice G. Identificadores de armazéns reconciliados com os dados da rede. Leitura científica solicitável pelo prompt preparado para 01.01. | PR169. Integração sujeita à autorização do pesquisador. Publicação e depósito seguem decisões próprias. |

## Desenho da extensão h300–h500

O desenho atualizado usa uma série manual STO/P0/K4 em h300, h400 e
h500, com dependência após o término do predecessor. A referência
cronológica h215 STO/P0/K4 foi executada em Intel Xeon E5-2698 v3,
com 384 GiB solicitados. A nova série usa a partição AMD `amd-3tb`,
com 32 CPUs e pedido padrão de 960 GiB por job. População, CPU e orçamento
de memória variam juntos na passagem de h215 para h300. O artigo reporta
tempo, marcos de gap e memória de forma descritiva por configuração.
Inferências de speedup, eficiência paralela e efeito isolado da escala
exigem hardware e alocações pareados.

1. Fixar a seleção por modo a partir de h215. Usar P0 como referência e
   escolher contrastes que expliquem um mecanismo de serviço, retenção ou
   excesso, considerando as relações de dominância nos menus admissíveis.
   Registrar a hipótese, o K de origem, os controles e os critérios de
   comparação antes de enviar qualquer caso. Diferenciar a comparação sob
   o mesmo K da busca de um novo K de referência na população maior.
2. Qualificar h300 primeiro. Verificar as 146 instalações existentes,
   os 154 candidatos, arcos dirigidos e ordenação do horizonte, assim como
   custos, capacidades, coberturas, modelos e dimensões. O contrato v2
   inclui STO nas populações maiores. DET precisa de qualificação de
   entrada e construção independente. Para h400 e h500, verificar os
   respectivos 254 e 354 candidatos e registrar a inclusão dos novos sites.
3. Estimar o envelope de execução pela memória observada durante
   carregamento, construção, otimização, extração e gravação, somada às
   exigências de tempo e saída. Usar 8 h nativas e 12 h de alocação como
   referência de planejamento até qualificar cada tamanho; a alocação final
   de CPUs e memória acompanha cada configuração comparada. Um orçamento
   de \(N\) casos nesse envelope reserva até \(8N\) horas nativas e
   \(12N\) horas de alocação, antes de filas e análise. O número de casos e
   o orçamento final dependem da seleção e da primeira qualificação.
4. Preparar os comandos e a identificação de cada caso para execução manual
   autorizada. Reutilizar o mecanismo existente de execução e coleta. Rever
   a qualidade e as causas de censura antes de iniciar h400 ou h500.
   Guardar falhas, inicializações, logs e tentativas em separado. Validar
   em unidades originais cada incumbente utilizável e manter ausência
   de incumbente como resultado computacional.
5. Comparar tamanho da matriz, tempo, recursos, qualidade atingida e
   soluções agrícolas. Registrar economias e diferenças em horizontes e
   modelos compatíveis. Usar mapas somente com a junção de instalações e
   arcos verificada. Manter os resultados históricos da PR157 identificados
   por versão de dados e formulação. As tabelas reservadas no artigo e
   no Apêndice G recebem os resultados novos quando validados.

## Recursos computacionais e observações por fase

Para cada tentativa, arquivar duração, amostras e máximo observado de RSS
por fase com o relógio, o intervalo de amostragem e a cobertura registrados.
Usar a instrumentação existente com marcadores explícitos para separar
carregamento e preparação dos dados, construção e atualização da matriz,
otimização, extração, validação independente e gravação. Em otimização,
reportar presolve, raiz, busca e término conforme os logs e os eventos
disponíveis. Registrar métricas de matriz, tempo de execução, deslocamento
dos relógios nativo e aplicativo, Work, nós, incumbente, bound e gap.
Verificar o custo de instrumentação antes do primeiro caso grande.

Capturar limiares de \(Z\) de 10%, 5%, 1% e 0,01% em atualizações do
incumbente e do bound, com relógio nativo e aplicação e estado de censura.
Guardar trechos de log que declaram o teto, os threads finais e os
threads de barreira, além de CPUs alocados e afinidade. A leitura de
memória separa atributos Gurobi, RSS do processo, cgroup e Slurm. Para
fases curtas, registrar amostras nas próprias transições. Reportar o
máximo amostrado com sua resolução e a cobertura efetiva de cada fase.

Para h215, o CSV/JSON de recursos vincula 17 tentativas aos hashes dos
originais e informa tempos de qualidade observados. Onde só o relatório
terminal certifica o limiar, a célula indica esse limite superior de
observação. O job encerrado por OOM preserva o progresso do log. Os
arquivos correntes contêm memória máxima global do step e memória
reportada pelo solver, com cobertura de fase insuficiente para reconstruir
picos separados. Tempos de validação e gravação não foram isolados.
Essas lacunas ficam explícitas nos apêndices e orientam a coleta futura.

## Critério de encerramento

O corte de h215 para a reunião exige materiais coerentes, revisão dos
coautores e uma seleção argumentada dos contrastes a escalar. O encerramento
do plano integral exige decidir e documentar a cobertura executada de h300,
h400 e h500, incorporar a evidência aceita e a censura, revisar a interpretação
científica e consolidar artigo e suplemento. A execução de cada campanha e
o merge de cada versão permanecem decisões explícitas do pesquisador.

Fontes internas: Rev4 EN e seu registro de comentários, especificação S1-M
de 28/11, contrato acadêmico de 30/11, handoff DELL5300, checklist editorial
CEA, revisão de leitura dos apêndices, campanha A1–A5 e recibos de 05/12.
