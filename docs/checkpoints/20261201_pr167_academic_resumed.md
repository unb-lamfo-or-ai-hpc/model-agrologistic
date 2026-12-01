# PR167 retomada sob o contrato acadêmico — 01/12/2026

O pesquisador retomou explicitamente o desenvolvimento com máxima autonomia.
Aplicar o [contrato acadêmico](../mvp3_academic_working_contract_20261130.md).
A pausa de 30/11 deixa de ser o mandato corrente.

Consolidar S1-M/I/Q na própria PR167, preservando seu histórico, em vez de criar
uma PR dependente obrigatória. Reutilizar os 16 controles nativos e 16 guardas
aceitos do NPAD2303214 e as verificações locais anteriores. Fonte científica
qualificada: 2150e63a74c734ec8063f33a27c2752f698aa16df05fd963c318134fcedfc09d.
Não repetir a coorte nem fazer nova auditoria completa dos dados/originais.

Escopo desta retomada: revisar e separar alterações pertinentes, checks de
integração proporcionais, commit/push e atualização da PR167. Não modificar
equações ou tolerâncias para satisfazer testes. Não alterar nem repetir os
claims consumidos. Sem execução científica/h215, acesso do agente ao NPAD ou
merge. Os checks existentes do repositório continuam aplicáveis à integração.

Próxima janela científica pretendida: P0/K1 DET/STO, depois K2..6 apenas para
modos ativos, com parada no primeiro satisfatório validado. Comandos para essa
janela serão preparados a partir da versão integrada/revisada, sem campanha
adicional de infraestrutura ou execução automática.

## Integração preparada

Os 60 arquivos de runtime no índice Git coincidem com a cápsula S1-Q aceita.
Equações, parâmetros, tolerâncias e o validador qualificados não foram alterados
nesta retomada. O único ajuste de código novo é em teste mockado: substituir
explicitamente a admissão de host nesse teste para que ele rode em Linux e
Windows, mantendo os controles próprios de afinidade intactos. Os 23 testes de
lançamento/serialização passaram; Ruff dos arquivos pertinentes passou.

Recibos e textos originais em docs/evidence conservam seus bytes via
.gitattributes; espaços/fins de linha desses originais não são reformatação.
Arquivos temporários, casos privados e o checkout anterior ficam fora do commit.
Checks remotos existentes serão acompanhados no head publicado. A preparação
simples do primeiro caso científico ainda precisa de uma entrada S1-I explícita;
o runtime atual mantém sua barreira geral e só permite os fixtures públicos.

No primeiro CI do head901a901, Quality passou 2687 testes e teve duas falhas
por versão: contratos históricos MVP2 exigem Gurobi13.0.3, enquanto o intervalo
do pacote instalou14. O workflow Quality foi alinhado à versão histórica, como
o workflow Pyomo já fazia. Nenhuma tolerância, teste ou contrato foi relaxado;
o ambiente local/NPAD e o runtime científico permanecem inalterados.

O workflow Scalar R1 apresentou a mesma divergência nos testes completos
(2777 aprovados, oito falhas vinculadas à versão histórica). Sua instalação
também foi alinhada a Gurobi13.0.3/Pyomo6.10.1/HiGHS1.15.1, preservando o gate
de zero skips. A fonte S1-I/Q não mudou em nenhuma dessas correções de CI.
