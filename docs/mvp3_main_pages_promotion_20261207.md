# MVP3.0 | Preparação da sincronização e do GitHub Pages

Esta PR prepara a integração em `develop` do fluxo que publica o artigo
final de 43 páginas e o suplemento de 89 páginas. O build seleciona a
edição cronológica MVP3.0 pelos hashes das fontes, das tabelas novas,
das figuras e do recibo editorial. Reutiliza a bibliografia, os ativos
históricos e o Apêndice A integral da edição PR157.

1. Revisar esta preparação em `develop`. Conferir a CI e o build local
   dos dois PDFs e do pacote editável. Integrar por merge commit para
   conservar a ancestralidade trazida pelo segundo pai.
2. Na promoção, comparar a ponta atual de `main` com `develop`. A regra de
   ancestralidade exige que o head da PR para `main` seja `develop` e
   inclua a história já integrada em `main`.
3. Abrir a promoção `develop → main` após aprovar esta preparação. Conferir
   a árvore e o SHA de `main` após a promoção.
4. Com autorização de publicação, usar **Publish reviewed manuscript** em
   `main`, com a variável `MANUSCRIPT_PAGES_ENABLED` e a confirmação
   `publish_reviewed_snapshot`. A ativação é vinculada ao SHA e ao run.
5. Conferir os downloads públicos do HTML, PDFs, fontes e ZIP contra
   o manifesto emitido no próprio run. Confirmar a edição, a sequência
   integral do Apêndice A e a navegação entre os documentos.

O manifesto versionado fica pendente. O build usa documentos e fontes
verificados. A publicação não requer insumos privados, NPAD ou solver.
O inventário Zenodo segue revisão separada.

Na comparação que fundamenta esta preparação, `main` aponta para
`7e953f07f829b4ea4521253eca4bb8f1e2b3c994`. Seu único commit exclusivo
tem a mesma árvore que a base comum `15e122a7418f5825b99967c728e046aad1017dca`.
A preparação conserva esse commit como pai, sem substituir os arquivos
do MVP3.0 pelos históricos.
