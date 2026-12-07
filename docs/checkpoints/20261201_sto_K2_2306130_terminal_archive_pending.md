# STO/K2 job2306130 terminal; arquivo ainda não visível — 01/12/2026

Pesquisador informou root/batch/extern COMPLETED0:0 em01:38:07 e step0
COMPLETED0:0 em01:38:05. Root32CPUs, step64CPUs; MaxRSS step278.258.256KiB,
aproximadamente265,37GiB. A tentativa384GiB superou operacionalmente o OOM
anterior192GiB. Isso não substitui a leitura do vetor/validação/ledger.

Coletor reportou SHA-256
`e1558afb1da4f12798ae7f6c6209c2ea55f571e56ec73b686db3c52dc67e00dd`
para `mvp3-P0-sto-K2-m384-r1-terminal.tgz`. Na busca local desta atualização,
o arquivo ainda não existia na pasta OneDrive habitual nem apareceu na busca
pelo nome no OneDrive. O hash é informado, ainda não conferido. Nenhum
resultado científico foi inferido do status Slurm.

Conservar STO/Kref=null e decisão de sequência pendente de K2. Se o retorno
validado for satisfatório, parar STO. Se validado e não satisfatório, preparar
K3 usando o ledger desta tentativa384GiB, nunca o diretório K2 com OOM.
Se houver falha de integridade, tratar antes de avançar. DET/Kref4 não muda.

Continuidade mínima, se K3 for elegível: reutilizar o mesmo script v2 com
overrides explícitos `--partition=intel-512 --mem=384G`, mantendo32CPUs e
limites8h/12h. A saída K3 original ainda é uma saída nova. Não é necessário
novo pacote de dados ou outro worker. Não submeter até concluir a análise.

Originais, OOM2305552 e tentativa2306130 preservados. Sem solver, NPAD,
repetição de submissão, alteração da apresentação, commit/push ou merge.

## Caminho esclarecido pelo pesquisador

O caminho posteriormente informado foi `mvp3-P0-sto-K2-results-v2-terminal.tgz`.
Inspeção confirmou que esse arquivo ainda é o ORIGINAL OOM2305552:12.377bytes,
SHA6bd3e23f0aeea7d5cb28b6adecd8068fda1bc04a93f0569bab607419d03eceae,
recibo/request/accounting internos2305552. Não é o retorno2306130 nem um novo
nome para o arquivo SHAe1558afb informado pelo coletor. Original preservado.
Falta disponibilizar o TGZ `mvp3-P0-sto-K2-m384-r1-terminal.tgz`, sem sobrescrever
o arquivo antigo. Nenhum sucesso científico/avanço K3 foi inferido.
