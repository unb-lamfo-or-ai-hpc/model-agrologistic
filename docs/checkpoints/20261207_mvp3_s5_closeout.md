# Fechamento científico e editorial do MVP3.0 — 7 de dezembro de 2026

## Cobertura científica

- h215 encerra com 16 vetores originais aceitos, síntese A1–A5 e oito
  certificados P5–P8. DET e STO fecham P0 em K=4. Os pisos β de 90% e
  95% têm testemunhas com K=1 e folgas emergenciais permitidas.
- O OOM de h215 STO/P0/K2, a retomada aceita e a réplica instrumentada
  continuam separados. A réplica de job 2315696 reproduziu incumbente,
  bound, Work e contagem de nós do job 2306130. A referência permanece K4.
- h300, h400 e h500 STO/P0/K4 foram aceitos nos jobs 2316808, 2316809 e
  2316810. Os nove cenários, em cada tamanho, atingiram serviço integral
  e os quatro componentes de P0 ficaram dentro da tolerância. Essa
  evidência diz respeito ao K=4 fixado no desenho de escala.
- Os quatro conjuntos de identificadores de armazéns correspondem aos
  cadastros dos dados normalizados e têm coordenadas
  preenchidas. A síntese agrícola relata o aumento dos candidatos
  fisicamente instalados e a queda do custo de transporte. A
  comparação por tamanho mantém em separado os mapas históricos.
- O Apêndice G apresenta as fases, RSS amostrado, marcos de qualidade,
  memória do cgroup, MaxRSS, pico do solver e threads para a campanha
  instrumentada. A observação de h215 a partir dos logs originais tem
  lacunas explicitadas. A série AMD de escala usa outra configuração
  de hardware e memória que a referência Intel de h215. O desempenho
  entre configurações admite interpretação descritiva.

## Entrega editorial

A edição mantém os 32.417 bytes protegidos da PR157 e preserva o
artigo histórico e seus mapas, tabelas e figuras. O suplemento
mantém A–F e o Apêndice A integral. O Apêndice G recebe os novos
resultados, a réplica e as medidas da série. O índice passou a
mostrar a entrada de G. A apresentação em espanhol ficou fora da
revisão.

A síntese verificável está em
[mvp3_sto_scale_synthesis_20261207.json](../evidence/mvp3_sto_scale_synthesis_20261207.json).
O [prompt para o chat 01.01](../mvp3_prompt_chat_01_01_20261207.md)
solicita avaliação das microalterações nas seções protegidas e trata
as dúvidas na interpretação dos resultados. As decisões editoriais
dos coautores permanecem em aberto.

## Integração

O reparo da PR171 limita-se aos testes de reprodução dos pacotes
α e β congelados. Um teste verifica a rejeição de uma identidade
de fonte diferente. A suíte local dirigida completou 46 testes
sem solver. A PR170 preserva a base dos pacotes de escala e depende
da telemetria da PR171. A PR169 contém a entrega editorial e o
manifesto pendente de Pages. As duas PRs técnicas foram marcadas
como prontas para revisão e as verificações aplicáveis passaram nos
respectivos commits. A PR169 mantém os testes iguais aos de develop.
Após a PR171 entrar em develop, a PR169 deve receber os dois blobs
idênticos da revisão de telemetria, preparados no commit 75a1858.
Isso resolve a sobreposição das duas branches e requer nova CI da
PR editorial.

Na próxima decisão de integração, conferir o estado das três PRs e
integrar, com autorização, PR171, PR170 e PR169 nessa ordem. O escopo
experimentado é suficiente para a síntese do MVP acadêmico. Os
SHA-256 locais de todos os retornos de escala foram verificados e os
checks internos validados. Os comprovantes remotos independentes de
h300 e h400 podem ser confrontados com o registro consolidado da
série. O original h500 coincide também com o hash informado na coleta.
