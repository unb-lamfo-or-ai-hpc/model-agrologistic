# Agrologistic MVP3.0 — S1-M: contrato metodológico de continuidade

**Atualização de escopo de trabalho — 30/11/2026:** aplicar o
[contrato de MVP acadêmico](mvp3_academic_working_contract_20261130.md).
Ele simplifica o processo de verificação e a preparação operacional; não altera
as equações, hipóteses, dados, tolerâncias ou o protocolo científico abaixo.
Exigências históricas de uma S1-O separada/telemetria universal deixam de ser
portas gerais. Pausa mantida, sem avanço de código ou PR nesta revisão.

Data: 28/11/2026. Estado: **especificação documental concluída para revisão e
implementação posterior; implementação e execução não autorizadas por este documento**.
Não é uma nova edição publicada do plano, nem qualificação da formulação proposta.

## 1. Autoridade, fontes e alterações de escopo

O pesquisador autorizou concluir a preparação e a S1-M com autonomia, verificar
os dados e registrar os documentos, sem otimização, HPC ou merge. A instrução
mais recente determina K=1,2,3,4,5,6, sequencialmente, com parada assim que houver
um resultado satisfatório. Ela substitui a sondagem 1,3,4,6 e o refinamento
automático propostos anteriormente. A hipótese K_ref>2 permanece apenas hipótese.

Fontes: [recomendações integrais do chat 01.01](evidence/mvp3_s1m_recommendations_20261127_original.txt),
[checkpoint de recebimento](checkpoints/20261127_s1m_recommendations_received_not_started.md),
[mandato AGRO-MVP3-S1M-20261127 Revisão 3](evidence/mvp3_s1m_mandate_rev3_20261127_original.txt)
e instruções subsequentes do pesquisador.
Os enunciados de aprovação contidos na fonte não são recibos de execução.

A [auditoria documental dos dados](evidence/mvp3_s1m_data_audit_20261128.json)
registra hashes, contagens, parâmetros, cálculos necessários e escopo da leitura.
As fontes XLSX são os dois workbooks v2 em
`C:\Users\cvict\OneDrive - unb.br\Posdoc\Temp Codex\model-agrologistic`.
Nenhuma linha privada do cadastro é republicada neste contrato.

Mantêm-se DET/STO, topologia W, soja/milho, 60 meses, nove cenários equiprováveis,
Gurobi14 nativo CPU, Method=-1, Threads=0, objetivo escalar, A1–A5 e ampliação
condicionada. Não há Benders, solver alternativo, GPU, estudo de speedup, nova
função objetivo ou sensibilidade dos coeficientes de penalização.
O escopo é planejamento estratégico na população/rede selecionada, não todas
as instalações CONAB ou uma previsão operacional nacional. A cobertura industrial
da demanda de soja permanece questão de proveniência, sem usar 65%/35% como nova
calibração e sem introduzir óleo/farelo. Consistência com fontes atuais continua
não certificada; esta leitura verifica o contrato congelado v2.

## 2. Verificação dos dados e significado das instalações (E4, E8, E9)

O h215 contém 146 existentes e 69 candidatos, 37 origens, 27 destinos domésticos,
10 destinos de exportação, dois produtos e 60 períodos. Os 146 existentes têm
capacidade estática inicial positiva: soma 2.026.655 t, mínimo 890 t. Há dois
valores iniciais nulos de recepção e dois de expedição entre os existentes;
capacidade estática positiva não comprova disponibilidade de handling.

Nos 69 candidatos, as três capacidades iniciais são zero. Seus tetos de
investimento são positivos, somam 7.408.444 t e variam de 9.240 a 307.079 t.
O custo instalado é 1.250 BRL/t e o custo fixo de abertura é zero. Os limites
positivos de expansão dos existentes somam 506.663,75 t, com custo de 900 BRL/t.
Os workbooks não declaram um módulo mínimo de instalação. Capacidade registrada
usada como teto não será reinterpretada como capacidade mínima ou já instalada.

O código atual permite y=1 e k=0 em candidatos escaláveis. A indicação de
abertura, isoladamente, não comprova uma instalação operacional. A capacidade
física relevante será C_w(X)=C0_w+k_w+e_w. Granelização b_w e excesso estático
qK não serão adicionados a C_w no regime daily_factors.

Elegibilidade: existente com C_w>0, ou candidato com y_w=1 e C_w>0. Operações,
estoque e folgas materiais em candidato fechado ou sem capacidade física
resolvida serão rejeitados. y=1,k=0 sem operação pode permanecer como decisão
binária degenerada, mas não será contado como armazém fisicamente instalado.
Não se alterará silenciosamente o vetor original para eliminar essa degeneração.

## 3. Quatro penalidades e vínculo de ativação (E1)

Com qD por destino/produto/período/cenário e qK,qR,qH por armazém/período/cenário:

\[
 I^s_{wt}=\sum_p I^s_{wpt}\le C_w(X)+q^{K,s}_{wt},
\]
\[
 F^{in,s}_{wt}=\sum_p(\sum_o x^{OW,s}_{owpt}+\sum_v x^{WW,s}_{vwpt})
 \le d_t R_w(X)+q^{R,s}_{wt},
\]
\[
 F^{out,s}_{wt}=\sum_p(\sum_c x^{WD,s}_{wcpt}+\sum_v x^{WW,s}_{wvpt})
 \le d_t H_w(X)+q^{H,s}_{wt}.
\]

Todos os produtos compartilham o mesmo limite do armazém. qK é excesso de
estoque em t no período; sua soma temporal é exposição em t-período. qR e qH
são movimentação excedente em t por período, não taxas diárias nem investimento.
Recepção/expedição nominais só derivam de capacidade física elegível; a folga
estática não habilita automaticamente handling.

\[
 Z=C_{inv}(X)+\sum_s\pi_s\{C_{op}^s+
 90.000\sum_{c,p,t}q^{D,s}_{cpt}+
 45.000\sum_{w,t}(q^{K,s}_{wt}+q^{R,s}_{wt}+q^{H,s}_{wt})\}.
\]

No DET, pi=1; no STO, pi=1/9, sem ponderar as restrições físicas. O investimento
é comum e entra uma única vez. Não se acrescenta custo econômico fictício de
instalação emergencial além das penalidades aprovadas. A presença de qK/qR/qH
material identifica um plano penalizado, sem certificar sua execução física.

### 3.1 Como vincular capacidade positiva sem inventar um módulo mínimo

A implicação estrita q>0 => k>0, com k contínuo arbitrariamente pequeno, não
deve ser apresentada como se fosse uma disjunção linear fechada convencional.
Não se adota k>=epsilon*y como suposto módulo físico, nem se converte a precisão
numérica em tamanho industrial mínimo.

**Decisão técnica:** usar limites de disponibilidade e reforços por dominância
econômica, demonstrados para os dados congelados, além da validação independente.
Estes reforços preservam um ótimo do objetivo escalar sob as hipóteses abaixo;
não são identidades de todo o conjunto viável da formulação histórica irrestrita.

Defina a disponibilidade acumulada, independente de K:

\[
 B^s_t=\sum_{w,p}I^0_{wp}+\sum_{\tau\le t,o,p}A^s_{op\tau}.
\]

No conjunto qualificado I0=0. Para B>0, imponha qK,qR,qH<=B nos existentes
e candidatos e, em cada candidato, os reforços lineares:

\[
 \bar k^{ref}_w q^{j,s}_{wt}\le B^s_t k_w,
 \qquad j\in\{K,R,H\}.
\]

Se B=0, todas essas folgas são zero. Mantêm-se 0<=k_w<=K*bar_k_ref_w*y_w e
o fechamento das folgas em y=0; o novo qH recebe o mesmo controle explícito de
fechamento. Não há novo binário de emergência ou parâmetro de mínimo industrial.
O denominador de referência é o teto em K=1, nunca o teto corrente K*bar_k_ref.
Assim, os reforços permanecem fixos enquanto K aumenta, preservando a inclusão
dos conjuntos viáveis da formulação reforçada.

Na implementação futura, escrever q <= (B/bar_k_ref)*k, mantendo a linha em
toneladas e evitando o produto cruzado com coeficientes B muito grandes. Medir
os intervalos de coeficientes; não compensar escala com mudanças silenciosas
nas tolerâncias nativas.

**Justificativa dos limites:** estoque global é limitado pela disponibilidade
acumulada. Para movimentação, B é suficiente para um representante sem ciclos
WW contemporâneos por produto: remover uma circulação preserva balanços,
estoques, entregas e exportações e não aumenta custos quando seus custos
unitários são não negativos. Todo caminho restante visita cada armazém no
período no máximo uma vez, de modo que seu fluxo é limitado pela disponibilidade.
Não se afirma que B limita toda circulação da formulação sem reforços.

**Justificativa da dominância:** em candidato aberto, aumentar k por delta>0,
mantendo fluxos e estoques, aumenta capacidade estática em delta e handling
mensal em 30*0,2*delta=6*delta. Custa 1.250*delta. Se houver qK positivo em ao
menos um período/cenário, a economia marginal mínima no STO é
45.000/9=5.000 por t instalada; para qR ou qH é 45.000*6/9=30.000. Ambos
superam 1.250. Logo, em um ótimo, uma folga positiva de candidato implica
k=K*bar_k_ref, enquanto houver margem para tal aumento. Em K>=1, esse ótimo
satisfaz os reforços: q<=B e k>=bar_k_ref. Aplicar a remoção de ciclos e tornar
as folgas iguais aos excessos necessários não piora o objetivo.

Hipóteses obrigatórias a revalidar antes de habilitar os reforços: K>=1; teto
de candidato positivo; custo 1.250; pi>=1/9 para a presente comparação; dias=30;
fatores 0,2; penalidades positivas aprovadas; ausência de restrição adicional que
impeça aumentar k dentro do teto, como orçamento de investimento; custos de
circulação não negativos; ausência de mínimos obrigatórios de transferência;
nenhum efeito adverso adicional associado a aumentar k. Alterar esses dados
exige nova demonstração e novo contrato, não desabilitação silenciosa do vínculo.

Também verificar modo escalável, capacidades iniciais/estoques dos candidatos
nulos, seus limites de expansão e granelização nulos e capacidade estática
inicial positiva dos existentes, como na auditoria atual. A propriedade é de
ótimo matemático exato; status nativo OPTIMAL sob tolerâncias não dispensa a
validação independente nem comprova automaticamente o pressuposto de saturação.

Este argumento é algébrico, não uma qualificação numérica. Os reforços podem
excluir incumbentes penalizados não ótimos da relaxação irrestrita. A nova
formulação deve ser identificada como tal. Em tempo limitado, continuam
obrigatórios o exame das capacidades físicas e o controle de tolerância: um
candidato com capacidade indistinguível de zero e atividade material é rejeitado.

### 3.2 Quando o modelo deve escolher emergência

qR e qH representam excesso temporário, não expansão permanente. Seu uso é
elegível somente no site habilitado e depende do benefício econômico líquido
de um plano completo. Não se força emergência sempre que houver falta.

Para uma mudança admissível, a comparação A4 usa investimento uma única vez,
custos operacionais esperados, variações das três folgas físicas e redução da
penalidade de demanda. Atender uma tonelada extra que acrescente uma tonelada
de qR e uma de qH economiza 90.000 de falta e acrescenta 90.000 de penalidades
de handling; transporte/estoque adicionais tornam esse movimento desfavorável,
salvo economias compensatórias no restante do plano. Com apenas um desses
excessos, resta uma margem de 45.000 antes dos demais custos. Estoque excedente,
transbordos e períodos/scenários adicionais modificam essa conta.

Priorizar investimento permanente enquanto ele reduz penalidades a menor custo
é consequência dos coeficientes, não uma nova prioridade lexicográfica. Nos
existentes, exclusão entre expansão e granelização e elegibilidade podem impedir
essa alternativa. Um existente com R0/H0=0 pode usar a folga como necessidade
diagnóstica, pois tem capacidade estática; isso não demonstra equipamento real.

## 4. Zero numérico e validação independente (E2, E6, E9)

O validador atual usa a=1e-5 e r=1e-8, com tolerância local
a+budget_arredondamento+r*max(abs(lhs),abs(rhs)). O ModelConfig registra 1e-6;
isso não equivale a nova configuração do Gurobi. O limiar histórico de exportação
esparsa é 1e-7, mas o contrato efetivo S1 exige vetores densos de precisão plena.
Nenhuma tolerância nativa será alterada.

Para comparar quantidade não negativa com zero, reutiliza-se a regra existente:

\[
 \tau_0=a/(1-r)=1,0000000100000002\times10^{-5}.
\]

Em toneladas, aproximadamente 10 gramas. Essa é resolução numérica de aceite,
não perda agrícola aceitável nem módulo de instalação. Contra zero não se usa
o volume nacional como escala relativa, nem orçamento de exportação esparsa.

Para cada cenário, calcular, por soma compensada de partes positivas, os totais
QD,QK,QR,QH. Exigir cada total<=tau0 e relatar também máximos e distribuição
local, produto e mês. As unidades são t para QD/QR/QH e t-período para QK.
Verificar tanto as folgas declaradas quanto os excessos reconstruídos; não
substituir uma variável por outra nem permitir cancelamento por resíduos negativos.
Negatividade é examinada separadamente. A tolerância local do balanço e da
reconstrução econômica permanece a do validador, com seus escopos distintos.

Com os coeficientes uniformes atuais, esses quatro limites implicam penalidade
esperada de no máximo aproximadamente 2,25 BRL. Trata-se de consequência dos
limites físicos por cenário, não de um teto monetário que os substitua. Ausência
de uma linha não significa zero: exigir cobertura densa, finitude e unicidade.
Não arredondar vetores para obter aprovação. Se a soma de resíduos numéricos
ultrapassar o limite, registrar zero não demonstrado; não afrouxar a regra depois
de ver o resultado. A sensibilidade desse aceite numérico será qualificada em
controles públicos futuros, sem sensibilidade dos coeficientes de penalização.

Critério satisfatório por modo: incumbente íntegra, controles de ativação e
capacidade física aprovados, balanços/custos/políticas aprovados e quatro
componentes nulas pelo critério acima em TODOS os cenários. Uma média esperada
baixa não pode esconder déficit de produto, mês ou cenário.

## 5. Protocolo bola de neve e K_ref (E3, E5)

Cada modo inicia ativo, sem referência selecionada. Para K=1,2,3,4,5,6, em ordem:

1. Preparar apenas o próximo nível dos modos ainda ativos, com P0 e beta/alpha
   desativados. Nenhum início é autorizado por esta especificação.
2. Classificar o retorno e validar independentemente o vetor completo.
3. Se satisfatório, registrar K_ref daquele modo, preservar o P0 e encerrar a
   exploração desse modo. Não executar seus K superiores.
4. Se não satisfatório, registrar a razão. Um resultado penalizado, censurado ou
   sem incumbente não prova impossibilidade de uma solução sem penalidades.
5. Avançar o modo ativo ao próximo inteiro apenas dentro da janela finita
   posteriormente autorizada. Falhas operacionais/integridade suspendem a decisão
   desse modo para análise; não se repetem inícios nem se promovem falhas a prova
   científica. Limite de tempo regular recebe classificação própria.
6. Encerrar quando ambos os modos passarem ou alcançarem K=6. Após sucesso não
   há refinamento automático, novo ponto fracionário ou busca além de 6.

A parada é **por modo**, para não continuar um modo que já satisfez o critério.
Se DET/STO pararem no mesmo K, há referência comum. Se pararem em níveis
diferentes, a prioridade anterior por referência comum não autoriza continuar
o modo já encerrado; relatar referências diferentes e não atribuir equivalência
às comparações. Uma busca adicional por K comum exige novo escopo. Nunca usar
max(K_ref_DET,K_ref_STO) como substituto de verificação empírica comum.

A parada é da sequência de K após retorno e validação, sem introduzir callback
que encerre antecipadamente o solver ao encontrar uma incumbente. O perfil
nativo e seus limites permanecem preservados. Ela também não encerra o outro
modo antes de seu próprio critério. A futura execução NPAD permanece humana;
este protocolo não autoriza acesso ou submissão pelo agente.

K_ref é o primeiro inteiro satisfatório OBSERVADO nessa sequência. Pontos
anteriores censurados não são provas de fracasso físico. Não se afirma mínimo
global, mínimo contínuo ou monotonicidade das penalidades. Uma incumbente
validada satisfatória pode encerrar o modo sem gap de 0,01%; gap qualifica Z,
não cria requisito adicional de existência física. Os quatro marcos são
0,1;0,05;0,01;0,0001 em fração (10%;5%;1%;0,01%), sem quatro execuções por caso.

| Retorno | Interpretação para o protocolo |
| --- | --- |
| OPTIMAL e vetor validado | Ótimo segundo as tolerâncias declaradas; aceite físico ainda é verificado separadamente |
| Limite de tempo com vetor validado e quatro resíduos nulos | Testemunha suficiente para parar o modo, com qualidade econômica registrada |
| Limite de tempo com vetor validado e resíduos relevantes | Plano penalizado; não demonstra inexistência de plano satisfatório |
| Limite de tempo sem incumbente | Censura; objetivo/gap/plano ausentes permanecem null |
| INFEASIBLE certificado | Evidência para aquela fonte/formulação/parâmetros; não inferir de ausência de incumbente |
| INF_OR_UNBD | Diagnóstico não resolvido, sem converter em prova de inviabilidade |
| Falha de licença, memória, processo ou integridade | Encerramento operacional separado; suspender o modo para análise, sem retry automático |

Se não houver referência, A4 separa disponibilidade, sazonalidade, estoques,
conectividade, destinos/exportação, handling, investimento, granelização,
incentivos econômicos e censura. Nenhuma ampliação automática de K ou Etapa B.

## 6. Faixa K=1..6, limites físicos e orçamento (E4, E5, E8)

K-A só multiplica os tetos de abertura e expansão. Mantém C0, preços, coeficientes
de handling e teto de granelização. As somas são oportunidades, não capacidades
escolhidas, adequação de terreno, disponibilidade de capital ou previsão de obras.

| K | Tetos somados de candidatos (t) | Tetos somados de expansão (t) |
| ---: | ---: | ---: |
| 1 | 7.408.444 | 506.663,75 |
| 2 | 14.816.888 | 1.013.327,50 |
| 3 | 22.225.332 | 1.519.991,25 |
| 4 | 29.633.776 | 2.026.655,00 |
| 5 | 37.042.220 | 2.533.318,75 |
| 6 | 44.450.664 | 3.039.982,50 |

As somas de oferta excedem a demanda doméstica no horizonte e em todos os
prefixos mensais por produto nos dados DET e nove cenários STO, mesmo sem I0.
É uma condição agregada, não prova de viabilidade da rede. Os limites necessários
de capacidade da auditoria relaxam localização, conectividade e a exclusão entre
expansão/granelização. Não podem escolher K_ref ou certificar operações.
A oferta obrigatória passa por warehouse na topologia W. Assim, sem qR, é
necessário, para todo cenário/período:

\[
 A^s_t\le30\sum_w R0_w+6K(\sum_w\bar k^{ref}_w+\sum_w\bar e^{ref}_w)
                  +30\sum_w\bar b_w.
\]

Mesmo essa soma otimista, que permite simultaneamente toda expansão e toda
granelização, exige K>=1,1225408417 no DET e K>=1,3536788205 no cenário de
oferta alta STO. Logo, K=1 não comporta todas as recepções sem excesso nos dados
congelados. É exclusão algébrica de penalidade totalmente nula nesse nível,
não status INFEASIBLE da formulação penalizada e não execução de um solver.
K=1 continua referência científica; K=2 é o primeiro inteiro que não é excluído
por esse teste agregado, sem demonstração de suficiência. O argumento não usa
os limites otimistas como plano de investimentos realizável.
A passagem por K=2 evita excluir uma região ainda não investigada. A nova
sequência é uma sondagem limitada de oportunidade, não calibração empírica.

Para n_DET,n_STO níveis realmente realizados, N_A=n_DET+n_STO<=12. Se o modo
parar em j, realizou j níveis, sem duplicar P0/K=1. Etapa B acrescenta oito
perfis por modo admitido, reutilizando P0/K_ref com identidade exata de fonte,
formulação, coeficientes e parâmetros. Referências diferentes exigem disposição
científica antes de B; nenhuma partida automática é inferida.

| Bloco | Casos | Horas nativas máximas | Horas de alocação máximas |
| --- | ---: | ---: | ---: |
| Primeiro par K=1 | 2 | 16 | 24 |
| Cada par posterior, se ambos ativos | até 2 | até 16 | até 24 |
| Exploração completa até 6 | até 12 | até 96 | até 144 |
| P1–P8 nos dois modos, se admitidos | 16 | 128 | 192 |
| Envelope com ambas as etapas | até 28 | até 224 | até 336 |

Mantém-se o envelope de 28.800 s nativos, 43.200 s de alocação e 192 GiB por
caso para dimensionamento, sujeito à admissão do ambiente-alvo. Se ambos passam
em j, A+B tem 2j+16 casos. O intervalo formal é 18–28; os dados atuais excluem
sucesso em j=1, de modo que 20 é o menor total possível com sucesso de ambos
na sequência inteira atual. Fila, auditoria, licença e revisão não
estão incluídas. Nenhuma repetição, contraste extra ou up-scale tem casos fixados.

## 7. Diagnósticos e eficiência multivariada (E6, E7)

A1: por produto/cenário, reconciliar oferta+I0, entregas domésticas, exportação e
estoque final; WW cancela no balanço global, sem dupla contagem. A2: preservar
destinação e evolução mensal, sem transformar falta passada em backlog entregue.
A3: separar quatro quantidades e custos; não somar fisicamente t-período com t.
A4: comparar mudanças completas admissíveis, respeitando ativação, exclusões,
temporalidade, probabilidades e quatro penalidades. A5: planos validados e
comparações condicionais de K/beta/alpha; o desenho sequencial não estima um
fatorial completo nem toda interação entre controles.

Perfis preservados: P1 beta=0,90; P2 beta=0,95; P3 alpha=0,60; P4 alpha=0,50;
P5=(0,90;0,60); P6=(0,90;0,50); P7=(0,95;0,60); P8=(0,95;0,50). Demais
controles desativados em P1–P4. beta é serviço no horizonte por produto/cenário,
não obrigação mensal. alpha é aplicado por produto/cenário, não a soja+milho
agrupados. Não se introduz estoque regulador por interpretação do teto de exportação.

Se P0 em K_ref já tem falta nula, seu vetor também satisfaz P1/P2, que apenas
acrescentam beta=0,90/0,95. Isso demonstra existência nessas políticas sem nova
otimização. Se P0 fosse ótimo certificado, esses controles não alterariam o
ótimo de Z, pois o ótimo anterior continua admissível no subconjunto. Com P0
censurado, diferenças entre incumbentes não provam efeito estrutural de beta.
P1/P2 permanecem no envelope solicitado; sua necessidade computacional e eventual
uso do vetor como testemunha revalidada serão dispostos antes de B, sem apresentar
esse reaproveitamento como nova execução nativa. Para alpha ou perfis combinados,
é necessário verificar adicionalmente o teto de exportação de cada produto/cenário.

Dimensões principais: minimizar C_econ, maximizar S_dom e minimizar
C_pen,cap=C_K+C_R+C_H. O serviço primário é razão entrega/demanda do horizonte;
no STO reportar razão dos totais esperados, além de cada produto/cenário e pior
serviço. Denominador nulo produz NA, nunca 100% automático. A decomposição local
de falta e capacidades acompanha qualquer representação agregada.

Para conjuntos comparáveis, A domina B se não for pior nas três dimensões e
for estritamente melhor em uma. Incerteza de reconstrução será tratada com
intervalos: dominância robusta só se o pior valor de A não exceder o melhor de B
nas dimensões minimizadas e ocorrer a relação inversa em serviço, com pelo menos
uma separação estrita. Sobreposição fica como comparação não resolvida; não se
criam percentuais de indiferença. Esse teste conservador pode reduzir a dominância.
São intervalos de consistência numérica, não intervalos estatísticos ou limites
do ótimo econômico; os vetores brutos permanecem disponíveis.

K,alpha,beta são controles; investimento, capacidade, exportação, estoque e
recursos são descritores. Maior investimento/exportação não é automaticamente
melhor. Custos monetários de capacidade não substituem diagnósticos físicos.
Comparar DET e STO em painéis separados com entradas e oportunidades explícitas;
comparações diretas em K diferentes são condicionais, sem atribuição causal ao
modo. Gráficos custo–serviço e painéis de excesso são previstos; mapas de calor
só usam células observadas, sem preencher por interpolação a campanha truncada.

Para up-scale, selecionar alternativas validadas, empiricamente não dominadas
ou representativas de mecanismos relevantes, com recursos e qualidade suficientes.
Não há prova global de Pareto, VSS/EVPI ou ótimo do custo econômico isolado.
O limite global do solver pertence a Z: subtrair penalidade da incumbente desse
limite não produz certificado de C_econ. h300→h400→h500 depende de nova admissão;
o contrato v2 contém STO maior, sem qualificação automática de DET nessas populações.

## 8. Alterações futuras e critérios de encerramento (E9, E10)

Novos contratos deverão incluir: lambda_H com unidade/proveniência; B por
cenário/período; referência de k em K=1; identidade e hipóteses dos reforços;
qH denso e custos; ativação física; tolerâncias e somas por cenário; estado dos
modos ativos, retorno classificado, K_ref e razão de parada. Preservar os v2
originais e criar derivadas versionadas, sem substituir identidades históricas.

S1-I implementará conjuntamente dados/configuração, ambos os modos nativos,
custos, extração, cobertura e validador independente. A família shipping passa
a integrar a cobertura das três folgas físicas, sem fallback para penalidade
ausente. O catálogo antigo de 24 casos fica histórico e não será despachado como
se fosse o protocolo novo. Não reutilizar uma seleção ou vetor sem identidade exata.

Em h215, qH adiciona 12.900 variáveis DET e 116.100 STO. Os três reforços em
69 candidatos podem adicionar 12.420 linhas DET e 111.780 STO. Fechamento qH
explícito adiciona até 4.140/37.260 indicadores; não há novo binário de emergência.
O formato exato, escalas e memória de construção/exportação/validação deverão
ser qualificados. Vetores densos, objetos Python e matrizes também consomem
memória; não projetar consumo como oito bytes por variável ou extrapolar v4.

S1-Q deverá qualificar: fechamento e capacidade zero; K em ordem e parada por
modo; suporte em estoque acumulado; ciclos e limites; ativação em positivos
resolvidos; massas; dias/probabilidades; quatro custos; nulos/censura; vetores
densos, ausentes/duplicados; limites de tolerância e sua acumulação; marcos de
gap; invariância dos preços e aplicação única de K; pressupostos dos reforços.
Tudo terá fonte própria. Nenhum controle foi executado nesta S1-M.

S1-O prepara telemetria e recursos sem iniciar campanha. RSS, memória do solver
e Slurm permanecem medidas de escopos distintos; amostragem não é pico contínuo
exato e fases aninhadas não são somáveis. Preservar null quando não observado.

Os dez entregáveis estão especificados neste documento e na auditoria. O próximo
mandato será S1-I, após revisão deste contrato, incluindo a natureza dos reforços
por dominância. A especificação documental está encerrada; a qualificação da
formulação nova, a autorização de implementação e a autorização de execução
continuam separadas. Não existe K_ref observado. PR167 e todos os recibos e
inícios v1/v2/v3/v4 permanecem preservados. Apresentação, manuscrito, código de
produção, datasets e workbooks não foram alterados por esta etapa.

## 9. Revisão do plano metodológico e rastreabilidade dos entregáveis

Esta especificação é a proposta documental de revisão da EN Rev4, preservada em
`docs/mvp3_methodology_20261123/plan.tex` e nos pacotes anteriores. A fonte TeX
congelada não foi sobrescrita, nem se produziram PDFs/editoriais. Na consolidação
formal subsequente, as substituições serão:

| Parte da Rev4 | Revisão especificada |
| --- | --- |
| 2.2, custos e capacidade | Quarta penalidade, habilitação física, reforços por dominância e interpretação dos excessos |
| 2.3, beta/alpha | Preservar horizonte e aplicação separada por produto/cenário |
| 2.4, K | Preservar K-A; níveis 1..6 sequenciais, sem multiplicar preços |
| 3.2–3.4, casos e orçamento | Estado ativo por modo, parada imediata, P0 reutilizado, envelopes variáveis |
| 4.3–4.5, evidência | Densidade, original-unidade, quatro componentes, encerramentos e recursos |
| 5.1–5.5, análise | A1–A5 atualizados, aceite zero numérico, eficiência tridimensional e seleção condicionada |
| 6, etapas | Sequência S1-M → S1-I → S1-Q → S1-O → S2 e decisões de continuação |
| Apêndices A/C/E/F | Dados e unidades, nova qualificação, distinção de certificados e rastreabilidade |

| Entregável | Localização neste pacote |
| --- | --- |
| E1 | Seção 3: formulação, habilitação, limites e prova dos reforços |
| E2 | Seção 4: zero numérico, unidades, agregação e falhas |
| E3 | Seção 5: ordem, parada, censura e referência |
| E4 | Seções 2/6 e auditoria: parâmetros, tetos e condições necessárias |
| E5 | Seção 6 e protocolo JSON: casos condicionais e recursos |
| E6 | Seções 4/7: validação e A1–A5 |
| E7 | Seção 7: dimensões, dominância, controles, gráficos e up-scale |
| E8 | Seções 3/5/6: incentivos, limitações e inconclusão |
| E9 | Seção 8: dados, código futuro, extração, validação e memória |
| E10 | Seção 8 e plano de sprints/PRs: prioridades e portas de admissão |

O [plano de sprints/PRs](mvp3_sprints_prs_20261128.md) e o
[protocolo documental](evidence/mvp3_s1m_sequential_protocol_20261128.json)
completam o pacote. Não há novo número de PR, cronograma de submissão prometido
ou alteração da apresentação. A reunião em cerca de dez dias não autoriza
antecipação de material editorial ou execução.
