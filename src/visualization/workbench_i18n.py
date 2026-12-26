# ruff: noqa: E501
"""Interface translations. Scientific identifiers keep their archived values."""

LOCALES = {
    "en": ("English", "/"),
    "pt-BR": ("Português (Brasil)", "/pt-br/"),
    "es": ("Español", "/es/"),
}

# Portuguese source label | English | Spanish.
MESSAGES = """
sem controles|no policy controls|sin controles de política
Investimento · K1 a K4 em P0|Investment · K1 to K4 under P0|Inversión · K1 a K4 en P0
Serviço doméstico · β em K1|Domestic service · β at K1|Servicio interno · β en K1
Exportação · α em K4|Exports · α at K4|Exportación · α en K4
Menu K4|K4 menu|Menú K4
Atendimento doméstico (%)|Domestic service (%)|Servicio interno (%)
Penalidades de capacidade (R$ bi)|Capacity penalties (BRL bn)|Penalizaciones de capacidad (miles de millones de BRL)
Custo econômico (R$ bi)|Economic cost (BRL bn)|Coste económico (miles de millones de BRL)
linha do log|solver log|registro del optimizador
certificado terminal|terminal certificate|certificado final
Sem comprovação no registro|Unverified in the retained record|Sin constancia en los registros
Sem dominador certificado|No certified dominator|Sin dominador certificado
Dominada por intervalo|Interval-dominated|Dominado por intervalos
Dominada por|Dominated by|Dominado por
Demanda|Demand|Demanda
Atendimento|Domestic service|Servicio interno
Exportação|Exports|Exportación
Estoque final|Ending inventory|Inventario final
Milhões de toneladas|Million tonnes|Millones de toneladas
Resultados h215|h215 results|Resultados h215
Resultados e eficiência|Results and efficiency|Resultados y eficiencia
h215 · soja e milho · janeiro de 2021 a dezembro de 2025|h215 · soybean and maize · January 2021 to December 2025|h215 · soja y maíz · enero de 2021 a diciembre de 2025
Soja e milho · janeiro de 2021 a dezembro de 2025|Soybean and maize · January 2021 to December 2025|Soja y maíz · enero de 2021 a diciembre de 2025
Seções de resultados|Result sections|Secciones de resultados
Escala agrícola|Agricultural scale|Escala agrícola
Indicador|Measure|Indicador
A comparação reúne três configurações STO/P0 ao longo dos mesmos 60 meses.|The comparison covers three STO/P0 configurations over the same 60 months.|La comparación evalúa tres configuraciones STO/P0 durante los mismos 60 meses.
Atendimento doméstico agregado|Aggregate domestic service|Servicio interno agregado
Candidatos instalados|Candidates with installed capacity|Candidatos con capacidad instalada
Capacidade instalada em candidatos|Installed candidate capacity|Capacidad instalada en candidatos
Indicadores de abertura|Opening indicators|Indicadores de apertura
Investimento (R$ bi)|Investment (BRL bn)|Inversión (miles de millones de BRL)
Custo operacional (R$ bi)|Operating cost (BRL bn)|Coste operativo (miles de millones de BRL)
Gap final (%)|Final gap (%)|Brecha final (%)
Demanda doméstica não atendida esperada (t)|Expected unmet domestic demand (t)|Demanda interna no atendida esperada (t)
Armazenagem emergencial esperada|Expected emergency storage|Almacenamiento de emergencia esperado
Recepção emergencial esperada (t)|Expected emergency receiving (t)|Recepción de emergencia esperada (t)
Expedição emergencial esperada (t)|Expected emergency shipping (t)|Expedición de emergencia esperada (t)
Cumpre as quatro tolerâncias físicas|Meets all four physical tolerances|Cumple las cuatro tolerancias físicas
Sim|Yes|Sí
Não|No|No
h500/K4 e h700/K1 cumprem as quatro tolerâncias nos nove cenários. h600/K1 mantém falta doméstica e armazenagem emergencial.|h500/K4 and h700/K1 meet all four tolerances in the nine scenarios. h600/K1 retains unmet domestic demand and emergency storage.|h500/K4 y h700/K1 cumplen las cuatro tolerancias en los nueve escenarios. h600/K1 conserva demanda interna no atendida y almacenamiento de emergencia.
Capacidade estática instalada por UF|Installed static capacity by state|Capacidad estática instalada por estado
Mato Grosso concentra o maior aumento de capacidade entre os planos comparados.|Mato Grosso shows the largest increase in installed capacity between the observed plans.|Mato Grosso registra el mayor aumento de capacidad instalada entre los planes observados.
O cadastro, os arcos selecionados e o teto de investimento K variam entre as configurações. Os resultados descrevem os planos observados.|The candidate registry, selected routes and investment multiplier K vary across configurations. The results describe observed plans.|El registro de candidatos, las rutas seleccionadas y el multiplicador de inversión K varían entre configuraciones. Los resultados describen los planes observados.
Tempo Slurm|Slurm wall time|Tiempo total de Slurm
Memória RSS do passo (GiB)|Step MaxRSS (GiB)|MaxRSS del paso (GiB)
Threads na barreira|Barrier threads|Hilos en la barrera
Threads no final|Final thread count|Hilos al finalizar
Construção (min)|Model build (min)|Construcción del modelo (min)
Otimização (min)|Optimization (min)|Optimización (min)
Validação (min)|Validation (min)|Validación (min)
Idioma da interface|Interface language|Idioma de la interfaz
Modo|Mode|Modo
Comparação|Comparison|Comparación
Plano em foco|Selected plan|Plan seleccionado
Custo e atendimento|Cost and domestic service|Coste y servicio interno
Custo e capacidade|Cost and capacity penalties|Coste y penalizaciones de capacidad
Planos da comparação|Plans in this comparison|Planes de la comparación
Baixar CSV|Download CSV|Descargar CSV
Como interpretar a dominância|How to read dominance|Cómo interpretar la dominancia
Comparamos custo econômico, serviço e penalidades de capacidade. Há dominância quando o pior limite de um plano é pelo menos tão favorável quanto o melhor limite do outro em todos os critérios e estritamente melhor em um deles. Sobreposições podem impedir uma conclusão. Os intervalos vêm da reconstrução dos vetores.|The comparison uses economic cost, domestic service and capacity penalties. A plan dominates when its worst bound is at least as favorable as the other plan’s best bound on every criterion and strictly better on at least one. Overlap can make the comparison inconclusive. Intervals come from the numerical reconstruction of the results.|La comparación usa coste económico, servicio interno y penalizaciones de capacidad. Un plan domina cuando su peor límite es al menos tan favorable como el mejor límite del otro en todos los criterios y estrictamente mejor en al menos uno. El solapamiento puede impedir una conclusión. Los intervalos proceden de la reconstrucción numérica de los resultados.
Séries mensais|Monthly series|Series mensuales
Produto|Product|Producto
Cenário|Scenario|Escenario
Recursos computacionais|Computing resources|Recursos computacionales
Mapa|Map|Mapa
O menu adota K4 e mostra o K original de cada vetor.|This menu uses K4 for admissibility and displays each vector’s original K.|Este menú usa K4 para la admisibilidad y muestra el K original de cada vector.
Sensibilidade controlada entre os vetores observados.|Controlled sensitivity comparison across observed plans.|Comparación de sensibilidad controlada entre los planes observados.
Selecione um ponto ou um plano para ver seus detalhes.|Select a point or a plan to see its details.|Seleccione un punto o un plan para consultar sus detalles.
Plano|Plan|Plan
Custo (R$ bi)|Economic cost (BRL bn)|Coste (miles de millones de BRL)
Serviço (%)|Service (%)|Servicio (%)
Dominância por intervalo|Interval dominance|Dominancia por intervalos
Candidatos com abertura / capacidade positiva|Candidate openings / positive installed capacity|Candidatos abiertos / capacidad instalada positiva
Investimento / custo operacional|Investment / operating cost|Inversión / coste operativo
Total penalizado|Penalized objective|Objetivo penalizado
Menor atendimento por produto e cenário|Lowest service across products and scenarios|Menor servicio entre productos y escenarios
Demanda não atendida / exportação|Unmet demand / exports|Demanda no atendida / exportación
Excesso de armazenagem|Storage overage|Exceso de almacenamiento
t-período|tonne-periods|toneladas-período
R$ bi|BRL bn|miles de millones de BRL
Excesso de recepção / expedição|Receiving / shipping overage|Exceso de recepción / expedición
Políticas com reutilização certificada|Policies with certified reuse|Políticas con reutilización certificada
Leitura de entradas|Input loading|Lectura de entradas
Construção|Model construction|Construcción del modelo
Otimização|Optimization|Optimización
Extração|Result extraction|Extracción de resultados
Validação|Validation|Validación
Exportação de resultados|Export|Exportación de resultados
Tempo total no Slurm|Slurm wall time|Tiempo total en Slurm
MaxRSS do passo Slurm|Slurm step MaxRSS|MaxRSS del paso Slurm
Pico de memória do Gurobi|Gurobi peak memory|Pico de memoria de Gurobi
CPUs alocadas pelo Slurm|Slurm allocated CPUs|CPU asignadas por Slurm
Limite de threads reportado|Gurobi thread ceiling|Límite de hilos de Gurobi
Threads de barreira reportadas|Reported barrier threads|Hilos de barrera declarados
Threads reportadas ao final|Reported final threads|Hilos declarados al final
Gap terminal reportado|Reported final gap|Gap final declarado
estado nativo|native status|estado del optimizador
Tempos por fase|Time by phase|Tiempos por fase
Memória e paralelismo do job|Job memory and parallelism|Memoria y paralelismo del job
MaxRSS é a memória residente do passo Slurm. O pico do Gurobi usa o alocador do solver. CPUs alocadas e threads declaradas descrevem recursos diferentes.|MaxRSS records Slurm step resident memory. Gurobi peak memory comes from the solver allocator. Allocated CPUs and declared threads measure different resources.|MaxRSS registra la memoria residente del paso Slurm. El pico de Gurobi procede del asignador del optimizador. Las CPU asignadas y los hilos declarados miden recursos distintos.
Tempo de solver até os limiares de gap|Observed solver time to gap thresholds|Tiempo observado hasta los umbrales de gap
Mapa indisponível para este plano no snapshot geográfico local.|No qualified local map is available for this plan.|No hay un mapa local validado para este plan.
Sem medição|Not measured|Sin medición
Milho|Maize|Maíz
Soja|Soybean|Soja
deterministic|Deterministic|Determinista
"""

TRANSLATIONS = {
    pt: {"pt-BR": pt, "en": en, "es": es}
    for pt, en, es in (row.split("|") for row in MESSAGES.strip().splitlines())
}


def translator(locale):
    def translate(label):
        return TRANSLATIONS.get(label, {}).get(locale, label)

    return translate


def scenario_label(value, locale):
    if value == "deterministic":
        return translator(locale)(value)
    supply, separator, demand = value.partition("__")
    if not separator or not supply.startswith("oferta_") or not demand.startswith("demanda_"):
        return value
    levels = {
        "en": {"alto": "high", "baixo": "low", "base": "baseline"},
        "pt-BR": {"alto": "alta", "baixo": "baixa", "base": "de referência"},
        "es": {"alto": "alta", "baixo": "baja", "base": "de referencia"},
    }[locale]
    left = levels.get(supply.removeprefix("oferta_"))
    right = levels.get(demand.removeprefix("demanda_"))
    if not left or not right:
        return value
    if locale == "en":
        return f"{left.capitalize()} supply · {right} demand"
    return f"Oferta {left} · demanda {right}"
