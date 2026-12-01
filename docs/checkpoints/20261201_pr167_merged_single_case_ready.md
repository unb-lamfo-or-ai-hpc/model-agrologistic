# PR167 integrada; lançador científico manual pronto — 01/12/2026

O pesquisador autorizou o merge do head8c75081. A PR167 foi integrada pelo
método merge e verificada como merged no commit
`d0692bbc656b77c9bb39d6dc98be00f2d3e58201`, preservando todo o histórico.
Os seis workflows desse head haviam passado. Recibo:
`../evidence/mvp3_pr167_merge_20261201.json`.

O pesquisador controla a execução na CLI. O agente prepara o código/comandos
sem solicitar outra aprovação para a execução manual e sem executar modelos
ou comandos no NPAD. Outros merges ainda exigem autorização própria.

## Entrega

- [Receita completa de transferência, submissão, acompanhamento e retorno](../mvp3_single_case_manual_20261201.md).
- Novo CLI `scripts/run_mvp3_single_case.py` e batch `scripts/npad_mvp3_single_case.sh`.
- Pacote privado `tmp/mvp3-single-case-20261201-v1.zip`,6.871.010bytes,
  SHA256 `0ca5de5f554f5aa906ad910fd9d7d373d1e8c8ec6992748e98159d97b2612010`.
- Código e oito arquivos normalizados originais, copiados sem regenerar dados;
  licença/binário não incluídos. Manter o ZIP fora do Git público.

Cada chamada executa somente P0, uma população h215, um modo e um K. Primeiro
DET/K1, depois STO/K1 sob controle humano. K2..6 exigem ledger anterior do
próprio modo e o próximo K ativo. Satisfeito/held/exhausted não continua. Não há
loop de casos, requeue, retry ou submissão pelo Python. Diretório já existente
recusa outro start. A licença é selecionada apenas no filho, com log/status
e resultado completos preservados. Gap comum e objetivo/limite são separados.

O novo caminho admite o perfil científico nativo já definido (28800s,
Method=-1, Threads=0, sem MIPGap/Seed explícitos); a fachada genérica permanece
retida. O builder, objetivo e validador físico/econômico não foram modificados.
O ledger reutiliza a validação imediata do retorno nativo, sem novo replay,
e impede selecionar K a partir de status de erro mesmo com vetor aparente válido.
O novo código tem fonte própria; os recibos S1-Q antigos não são relabelados.

## Verificação proporcional

Passaram16 testes direcionados, com vetores manuais/processos substituídos:
perfil, validação reutilizada, parada/avanço, status de erro, filho único,
licença só no filho e recusa de execução fora do caminho permitido. Os testes
existentes de ledger/parada também passaram durante a verificação local.
Ruff e Bash syntax passaram. Não houve importação/otimização nativa nesses
controles nem nova qualificação NPAD. Os controles numéricos anteriores dos
builders/validador continuam reutilizados no seu escopo.

Batch declarado: intel-256/preempt,32CPUs/192G/12h, um nó/tarefa, sem account
explícito e sem requeue. O operador faz test-only e a submissão real de uma vez,
com recibo exclusivo. Registrar o resultado/censura real sem prometer memória,
tempo, paralelismo ou K_ref antes de observar o retorno.

O incremento está em branch própria `codex/mvp3-single-case-20261201`, baseada
no merge d0692bbc. Não houve merge adicional. Não foi executado h215 pelo
agente. Próximo: o pesquisador transfere o pacote e executa o primeiro caso;
analisar summary/terminal/sacct e então decidir a continuação por modo.
