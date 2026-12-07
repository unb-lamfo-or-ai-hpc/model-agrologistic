# Síntese A1–A5 e dominância numérica — 03/12/2026

A janela atual está coletada: **16 vetores originais aceitos, oito certificados P5–P8 por reutilização e nenhuma coleta terminal pendente**. Nenhum novo solver, job ou merge foi executado.

## A1–A5

- **A1:** Input supply+initial stock reconciled against domestic deliveries+exports+final stock for every product/scenario; DD cancels, not double-counted.
- **A2:** All 60 chronological monthly accounts exported. Same-month delivery/shortage balance and original accepted local physical validation retained; no backlog variable or future supply borrowing.
- **A3:** Static exposure t-period, reception/shipping/unmet t kept separate. Scenario/month physical quantities are unweighted; expected costs and warehouse use use original equal probabilities.
- **A4:** All 215 warehouse decisions per original vector plus expected use exported, including unchanged/closed warehouses. No geography inferred from warehouse identifiers.
- **A5:** 12 conditional observed contrasts; 18 target-mode/policy menus at K4 with feasibility screening. Source K preserved; increased K ceilings do not constitute new solves.

## Coordenadas observadas

Custos em bilhões de BRL; serviço em %. Custo econômico exclui as quatro penalidades. Capacidade soma somente os três custos de excesso.

| Vetor | Econômico | Serviço agregado | Mínimo produto/cenário | Penalidade capacidade |
|---|---:|---:|---:|---:|
| det/P0/K1 | 383.839240 | 90.78772404 | 77.52279165 | 4951.557364 |
| det/P0/K2 | 379.514549 | 95.68581673 | 89.47374171 | 640.253085 |
| det/P0/K3 | 398.093334 | 100.00000000 | 100.00000000 | 190.774916 |
| det/P0/K4 | 383.452652 | 100.00000000 | 100.00000000 | 0.000000 |
| sto/P0/K1 | 385.839892 | 91.31078093 | 74.50022051 | 5964.126722 |
| sto/P0/K2 | 380.585184 | 95.65110905 | 86.44439380 | 657.213566 |
| sto/P0/K3 | 398.879923 | 99.95419235 | 99.37641586 | 276.011360 |
| sto/P0/K4 | 388.746932 | 100.00000000 | 100.00000000 | 0.000000 |
| det/P3/K4 | 402.332055 | 100.00000000 | 100.00000000 | 2238.856832 |
| det/P4/K4 | 423.354976 | 100.00000000 | 100.00000000 | 34797.054515 |
| sto/P3/K4 | 404.892323 | 100.00000000 | 100.00000000 | 7895.647828 |
| sto/P4/K4 | 429.156412 | 99.97642820 | 99.80900501 | 35977.450035 |
| det/P1/K1 | 390.483608 | 95.90150351 | 90.00000000 | 8282.910817 |
| sto/P1/K1 | 392.205292 | 95.90150351 | 90.00000000 | 8983.176744 |
| det/P2/K1 | 395.399734 | 97.95075175 | 95.00000000 | 10344.366232 |
| sto/P2/K1 | 397.506696 | 97.95075175 | 95.00000000 | 11035.611787 |

## Destinação, estoque e investimento (A1–A4)

Toneladas em milhões; STO usa expectativas. Transferências DD são manuseamento interno, não destinação adicional.

| Vetor | Exportação Mt | Estoque final Mt | Pico estoque Mt (mês) | Candidatos abertos | Existentes expandidos |
|---|---:|---:|---:|---:|---:|
| det/P0/K1 | 756.431344 | 2.709322 | 14.819519 (2025-04) | 69 | 78 |
| det/P0/K2 | 721.103979 | 4.841704 | 21.090837 (2022-04) | 69 | 108 |
| det/P0/K3 | 691.244601 | 5.463327 | 28.116946 (2025-04) | 69 | 138 |
| det/P0/K4 | 691.896527 | 4.811400 | 28.116946 (2025-04) | 69 | 102 |
| sto/P0/K1 | 752.959915 | 2.635930 | 16.220185 (2025-04) | 69 | 79 |
| sto/P0/K2 | 721.787853 | 4.393048 | 21.043237 (2022-04) | 69 | 94 |
| sto/P0/K3 | 691.718094 | 5.300278 | 27.886099 (2025-04) | 69 | 138 |
| sto/P0/K4 | 691.378510 | 5.329417 | 31.078164 (2025-04) | 69 | 102 |
| det/P3/K4 | 671.079729 | 25.628198 | 52.303964 (2025-04) | 69 | 143 |
| det/P4/K4 | 597.034105 | 99.673822 | 127.790768 (2025-04) | 69 | 144 |
| sto/P3/K4 | 663.887526 | 32.820401 | 59.890176 (2025-04) | 69 | 144 |
| sto/P4/K4 | 597.153614 | 99.714063 | 127.790768 (2025-04) | 69 | 145 |
| det/P1/K1 | 721.894190 | 2.589757 | 21.485040 (2025-04) | 69 | 79 |
| sto/P1/K1 | 721.890298 | 2.593649 | 21.654101 (2025-04) | 69 | 80 |
| det/P2/K1 | 708.066321 | 2.529616 | 24.418680 (2025-04) | 69 | 79 |
| sto/P2/K1 | 708.139660 | 2.456278 | 24.369290 (2025-04) | 69 | 80 |

Restringir a exportação não cria demanda doméstica adicional: nos vetores observados, a retenção aparece sobretudo nos estoques, inclusive ao final do horizonte com estoque terminal livre. A exposição estática acumulada é outra medida, em t-período. Todos os 69 candidatos são abertos; as capacidades e a expansão dos existentes variam entre os planos. Isso não prova que cada componente econômico ou investimento seja ótimo isoladamente.


## P5–P8

A linha de serviço é verificada separadamente por produto/cenário. P5/P7 herdam P3; P6/P8 herdam P4, em cada modo e K4. Cotas inferiores de Z são transferidas do problema alfa, um superconjunto com objetivo idêntico. Estado/tempo nativos não são fabricados para a reutilização.

- det/P5/K4 ← det/P3/K4: aceito; serviço mínimo 100.0000000000%.
- det/P6/K4 ← det/P4/K4: aceito; serviço mínimo 100.0000000000%.
- det/P7/K4 ← det/P3/K4: aceito; serviço mínimo 100.0000000000%.
- det/P8/K4 ← det/P4/K4: aceito; serviço mínimo 100.0000000000%.
- sto/P5/K4 ← sto/P3/K4: aceito; serviço mínimo 100.0000000000%.
- sto/P6/K4 ← sto/P4/K4: aceito; serviço mínimo 99.8090050108%.
- sto/P7/K4 ← sto/P3/K4: aceito; serviço mínimo 100.0000000000%.
- sto/P8/K4 ← sto/P4/K4: aceito; serviço mínimo 99.8090050108%.

## Intervalos e dominância robusta

Hull of original/reconstructed component values expanded by frozen validator absolute, relative and sparse rounding budgets; outward binary64 rounding; summed components.

Exact binary64 superaccumulator delivered/demand; hull with demand-minus-unmet ratio, expanded by summed local domestic-balance tolerances divided by horizon demand. Equal STO weights cancel exactly.

Não são intervalos estatísticos nem cotas do ótimo econômico. Aplicou-se estritamente pior(A) ≤ melhor(B) nos custos e pior(A) ≥ melhor(B) no serviço, com uma desigualdade estrita. Sobreposição permanece não resolvida; não se usa percentual de indiferença. Os valores exatos dos intervalos estão no CSV A5.

Cada menu usa um conjunto-alvo comum em K4, mantendo o K original de cada testemunha. Só entram vetores admissíveis na política-alvo. Os modos permanecem separados. Reutilização em K4 não significa nova otimização nesse K.

| Modo/política-alvo K4 | Admissíveis | Dominados certificados | Não certificados dominados |
|---|---:|---:|---|
| det/P0 | 8 | 3 | det/P0/K2, det/P0/K3, det/P0/K4, det/P3/K4, det/P4/K4 |
| det/P1 | 6 | 2 | det/P0/K3, det/P0/K4, det/P3/K4, det/P4/K4 |
| det/P2 | 5 | 1 | det/P0/K3, det/P0/K4, det/P3/K4, det/P4/K4 |
| det/P3 | 2 | 0 | det/P3/K4, det/P4/K4 |
| det/P4 | 1 | 0 | det/P4/K4 |
| det/P5 | 2 | 0 | det/P3/K4, det/P4/K4 |
| det/P6 | 1 | 0 | det/P4/K4 |
| det/P7 | 2 | 0 | det/P3/K4, det/P4/K4 |
| det/P8 | 1 | 0 | det/P4/K4 |
| sto/P0 | 8 | 5 | sto/P0/K2, sto/P0/K4, sto/P3/K4 |
| sto/P1 | 6 | 4 | sto/P0/K4, sto/P3/K4 |
| sto/P2 | 5 | 3 | sto/P0/K4, sto/P3/K4 |
| sto/P3 | 2 | 1 | sto/P3/K4 |
| sto/P4 | 1 | 0 | sto/P4/K4 |
| sto/P5 | 2 | 1 | sto/P3/K4 |
| sto/P6 | 1 | 0 | sto/P4/K4 |
| sto/P7 | 2 | 1 | sto/P3/K4 |
| sto/P8 | 1 | 0 | sto/P4/K4 |

## Limites e continuidade

Resíduo máximo absoluto no balanço de horizonte por produto/cenário: 7.93048620409e-05 t. Resíduo mensal doméstico agregado máximo: 4.2741071411e-06 t. Não se substituem esses resíduos por zeros; a aceitação física usa as linhas e tolerâncias da validação original.

A4 entrega todas as decisões por warehouse e seus usos esperados; não foi produzido mapa geográfico nem inventada localização a partir dos códigos. Comparações de investimento são descritivas de planos completos admissíveis.

A campanha atual pode ser encerrada para esta síntese. Novas sementes, penalidades, populações ou execuções sem emergências seriam extensões científicas distintas, não coletas faltantes. A fronteira é observada; casos sem dominador certificado incluem comparações não resolvidas e não constituem prova de eficiência global.

S2-C: PR168 já integrada. S2-D: contas e certificados presentes nesta pasta. S3-E: integrar números e figuras à PR169 Draft, preservando o prefixo PR157; revisão dos autores precede qualquer merge editorial.
