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

A referência PR157 de 32.417 bytes foi preservada. Na edição final,
o trecho derivado difere dela somente nas microcorreções aprovadas
pelo pesquisador. O artigo histórico e seus mapas, tabelas e figuras
foram mantidos. O Apêndice A permanece integral e de renderização
idêntica, com remissões e rótulos pontuais aprovados em B–G. O
Apêndice G reúne os novos resultados, a réplica instrumentada e as
medidas da série cronológica. A apresentação em espanhol segue
para revisão em PR própria.

A síntese verificável está em
[mvp3_sto_scale_synthesis_20261207.json](../evidence/mvp3_sto_scale_synthesis_20261207.json).
O [prompt para o chat 01.01](../mvp3_prompt_chat_01_01_20261207.md)
registra a consulta editorial que antecedeu as microalterações aprovadas.

## Integração

O pesquisador autorizou os merges técnicos em `develop`. A PR171
entrou em `0ebf3e6` e a PR170 em `486ddac`. A PR169 conciliou
os dois testes de reprodução dos pacotes α e β com os arquivos
efetivamente integrados em `develop`. A comparação também confirmou
que o conteúdo coincide com a preparação anterior em `75a1858`.
Permanece a verificação que rejeita uma identidade de fonte diferente.

A revisão do mandato do chat 01.01 corrige o tempo verbal onde o artigo
apresentava como prevista a série já executada. Também delimita as
repetições e a eventual extensão da grade de threads histórica.
O recibo editorial registra as páginas alteradas e os SHA-256 da
entrega. O manifesto de Pages continua pendente.

Os SHA-256 locais dos três retornos conferem com a síntese e com os
registros de validação. O hash h500 coincide com o comprovante da coleta.
Os comprovantes remotos independentes de h300 e h400 continuam em aberto.
O pesquisador autorizou as microcorreções e o merge da PR169 após
conferência da edição final. A continuidade terá PRs distintas para
a apresentação em espanhol, o inventário MVP3.0 para Zenodo e a
preparação da promoção para main e do GitHub Pages.
