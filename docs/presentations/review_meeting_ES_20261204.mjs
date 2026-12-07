// Edit the existing 48-slide deck in place. Original IDs and research question survive.
export async function reviewMeeting({presentation:p}, data, makeSpeakerNotesParagraphs) {
  if(p.slides.items.length!==48)throw Error('Expected existing 48-slide source');
  const rich=t=>t.split('\n').map(line=>({runs:line.split(/([αβ])/).filter(Boolean).map(run=>/[αβ]/.test(run)?{run,style:{typeface:'Cambria Math'}}:{run})}));
  const set=(n,name,text,index=0)=>{const x=p.slides.items[n-1].shapes.items.filter(x=>x.name===name)[index];if(!x)throw Error(`${n}/${name}/${index}`);x.text=rich(text);};
  const core=new Set([1,2,4,6,7,8,11,12,13,14,20,25,30,31,34,35,43,45,46,47,42,48]);
  const by=Object.fromEntries(data.coordinates.map(r=>[r.case,r]));
  const styles={textStyle:{fontSize:'10.5pt',typeface:'Arial'}};
  const cues={
    1:'Abrir con la pregunta computacional preservada y explicar que la nueva cohorte interpreta resultados agrarios en 215 almacenes. La reunión es el 14 de diciembre de 2026 y el corte de esta revisión es el día 4.',
    2:'Mantener la pregunta de investigación aprobada. La evidencia histórica de escalabilidad y la nueva cohorte cronológica responden a partes distintas de los objetivos. No atribuir nuevos resultados h300–h500 a estos ensayos.',
    3:'La cuarta penalización y el calendario cronológico forman parte de la instancia ya ejecutada. La revisión documental reutiliza resultados aceptados.',
    4:'Cada tonelada de oferta debe entrar en la red. Las transferencias entre almacenes son movimiento interno y no un destino final adicional.',
    5:'La cobertura corresponde a la población seleccionada y a 60 meses. No extrapolar los resultados a toda la infraestructura nacional.',
    6:'Las inversiones STO son comunes. Flujos, existencias y faltas cambian por escenario. Los costes operativos se ponderan, pero las restricciones físicas se exigen en cada escenario.',
    7:'Distinguir apertura binaria, capacidad positiva y uso. En DET/P0/K4 hay69flags de apertura, pero65candidatos físicamente instalados. Los cuatro restantes tienen capacidad cero y ninguna actividad.',
    8:'La exposición estática usa t·periodo. Recepción, expedición y falta usan toneladas. Sus costes monetarios se pueden sumar, sus cantidades físicas no.',
    9:'Atender una tonelada puede evitar90.000R$ de falta y añadir90.000R$ si exige simultáneamente una tonelada de exceso en recepción y otra en expedición, antes de transporte y almacenamiento. Evaluar el cambio completo.',
    10:'El gap pertenece al objetivo penalizado Z. Un componente económico más bajo no demuestra optimalidad de ese componente por separado.',
    11:'El calendario v2 está ordenado de enero2021a diciembre2025. Los resultados v1 se conservan como diagnóstico y no se mezclan con esta cohorte.',
    12:'Beta se aplica al horizonte por producto y escenario. Cumplir el piso no garantiza cada mes ni cada destino. El servicio agregado debe acompañarse del mínimo producto/escenario.',
    13:'Alfa usa oferta exógena como denominador. El modelo conserva toda la oferta y no permite eliminarla. Con inventario terminal libre, parte del grano queda al final del horizonte.',
    14:'K amplía techos de inversión. La inversión elegida puede quedar por debajo. El vínculo de emergencia usa el techo de referencia K1 y no cambia al variarK.',
    15:'Los valores son la suma de techos admisibles. No confundirlos con la capacidad que instala el vector ni con inversiones ya ejecutadas.',
    16:'Cada modo cerró P0 enK4. Se conserva la secuencia observada, sin afirmar que la solución penalizada K3 pruebe inviabilidad de todo plan sin excesos.',
    17:'El criterio de referencia exige las cuatro cantidades acumuladas dentro del umbral en cada escenario. El100%de servicio aislado no basta.',
    18:'Los controles públicos ya están aceptados. La revisión no abre otra sesión Gurobi. El estado nativo y el gap se acompañan de la validación original del vector.',
    19:'A1reconcilia masa, A2mantiene tiempo y destinos, A3separa las cuatro penalizaciones, A4distingue inversión física y actividad, A5compara planes admisibles.',
    20:'El cierre P0 se produce enK4en ambos modos. La búsqueda beta pregunta por un piso de servicio con emergencias y tiene otro criterio de parada.',
    21:'DET/K3atiende toda la demanda, pero conserva exceso estático. No confundir servicio completo con referencia satisfactoria.',
    22:'La filaK3muestra exceso estático positivo. Cero denota cumplimiento del umbral numérico. Cada columna mantiene su unidad física.',
    23:'DETP0/K4tiene coste económico383,452652mil millonesBRL y gap deZ0,004216%. Los cuatro candidatos sin capacidad no tienen actividad y no invalidan el vector.',
    24:'STO/K1es un retorno válido con cuatro penalizaciones positivas. Su aceptación física no cumple el criterio de referencia P0.',
    25:'STO/K2conserva por separado la tentativaOOM y el reintento384GiB aceptado. La secuencia termina enK4con servicio completo y sin excesos materiales.',
    26:'P0/K4instala65candidatos enDET y69enSTO. En ambos amplía102existentes. El stock final es una fotografía en toneladas, distinta de la exposición acumulada en t·periodo.',
    27:'Las referencias DET/STO compartenK4, pero sus decisiones atienden representaciones distintas de la incertidumbre. La diferencia de costes no es VSS ni EVPI.',
    28:'Los controles beta y alfa cambian la admisibilidad. Comparar sólo los vectores que satisfacen la política analizada.',
    29:'P1/P2se resuelven enK1para estudiar servicio. P3/P4se resuelven enK4. P5–P8reutilizan esos vectores cuando pasan las nuevas filas beta.',
    30:'K1es el menor entero permitido y los cuatro testigos beta90/95lo satisfacen con emergencias. Esto no acredita suficiencia de capacidad regular enK1.',
    31:'El balance imponeI_T≥max(0,I0+(1−alfa)oferta−demanda). En alfa50, la soja requiere99,673822Mt de stock final enDET y la misma cota esperada enSTO. El exceso de stock sobre esa cifra enSTO procede del maíz. No interpretarlo como una reserva estratégica recomendada.',
    32:'Los mínimos se calculan por producto. Los costes excluyen penalizaciones y los gaps pertenecen aZ. Las reutilizaciones conservan la cota del problema original, sin nuevo estado ni tiempo nativo.',
    33:'STO/alfa50tiene servicio mínimo99,8090050108%y agregado99,9764281981%. La falta esperada159.749,030467t pertenece al maíz. La recepción13,333333t y expedición2.701,722794t son positivas.',
    34:'El contraste beta95menosbeta90aumenta el componente económico4,916126mil millonesBRL enDET y5,301404enSTO. Son diferencias de incumbentes que minimizanZ, sin óptimos económicos separados.',
    35:'Las tres coordenadas mantienen las direcciones menor coste, mayor servicio y menor penalidad de capacidad. Las cantidades físicas desagregadas acompañan a la geometría.',
    36:'Presentar el estado y gap final de cada retorno. Los hitos intermedios sólo se usan si constan en los logs. No repetir una ejecución para completar telemetría.',
    37:'La cohorte está recogida:16vectores y8certificados combinados. Fallos de memoria o transferencia conservados no añaden observaciones aceptadas.',
    38:'S2-Dy la revisión técnica S3-E/S3-R están cerradas para esta cohorte. Continúan la valoración de los coautores y el corte de reunión. La PR editorial sigue abierta en borrador.',
    39:'Proponer revisión de autores del5al10de diciembre y ensayo/corte del11al13. La reunión del14decide interpretaciones y extensiones. No hay nueva campaña programada.',
    40:'La ventana científica no tiene coletas terminales pendientes. Cerrar la interpretación y el material, sin generar ensayos sólo para llenar celdas.',
    41:'h300–h500, semillas adicionales y cambios del régimen de emergencias son extensiones sujetas a una pregunta y autorización propias, no requisitos automáticos del cierre académico actual.',
    42:'Pedir decisiones sobre el efecto del inventario terminal, la interpretación de los excesos y la selección de alternativas. Una comparación de valor de incertidumbre requeriría un diseño nuevo.',
    43:'Se muestran cuatro planes representativos por modo, normalizados con los rangos de los ocho vectores de ese modo. Cero es el mejor valor observado de la dimensión. No se suman ejes ni se asignan pesos de preferencia. Las líneas enlazan dimensiones de un mismo vector, no soluciones intermedias.',
    44:'La síntesis conserva160balances de horizonte,9.600cuentas mensuales y3.440decisiones de almacén. Los ocho certificados reutilizados no se cuentan como nuevos solves.',
    45:'La regla conservadora compara peorAconmejorB. La superposición deja la relación sin certificar. Bajo el objetivo comúnP0/K4hay3vectoresDET y5STOdominados certificados, sin prueba global de Pareto.',
    46:'La proyección muestra los16vectores originales. Debe leerse junto con la penalidad de capacidad y el filtro de política. Las barras numéricas son menores que los marcadores a esta escala.',
    47:'En el menúalfa60,STO/P3domina robustamenteSTO/P4. Enalfa50,P3está excluido y no puede servir como comparador admisible. No confundir esta relación con la selección de una política preferida.',
    48:'Cerrar con los dos hallazgos:K4cierra la referencia sin excesos materiales yK1cumple los pisos beta con emergencias. Pedir revisión de la interpretación y acordar el siguiente alcance científico.'
  };
  for(const x of p.slides.items[0].shapes.items){const text=String(x.text);if(text.includes('Borrador del 3 de diciembre'))x.text=text.replace('Borrador del 3 de diciembre','Revisión del 4 de diciembre');}
  set(2,'Title','Pregunta de investigación');
  const analyses=p.slides.items[18].tables.items[0];
  analyses.cells.set(4,0,'A4, inversión y uso');
  analyses.cells.set(4,1,'¿Dónde se instala capacidad y qué instalaciones se utilizan?');
  set(7,'Contenido','En DET/P0/K4 hay 65 candidatos instalados. Otros cuatro indicadores de apertura tienen capacidad y actividad nulas.',3);
  set(20,'Subtitle','Resultados v2 validados para 215 almacenes y 60 meses, 2021–2025');
  set(26,'Title','Inversión física y destino del grano');
  set(26,'Contenido reservado','Candidatos instalados: DET 65, STO 69.\nAmpliaciones existentes: 102 en cada modo.\nCapacidad estática: 28,119 y 32,050 Mt.',0);
  set(26,'Comentario','DET tiene 65 candidatos instalados y cuatro aperturas binarias sin capacidad ni actividad. STO instala capacidad en los 69 candidatos.');
  set(36,'Contenido','Cada retorno conserva el objetivo Z, su cota y el gap final. Los hitos intermedios se presentan cuando constan en el log.',0);
  set(38,'Title','El análisis está cerrado para esta cohorte');
  set(38,'Subtitle','Revisión técnica del 4 de diciembre de 2026');
  const phases=p.slides.items[37].tables.items[0];
  phases.cells.set(4,0,'S2-C / D');phases.cells.set(4,1,'Concluidas');phases.cells.set(4,2,'16 vectores y ocho reutilizaciones');
  phases.cells.set(5,0,'S3-E / R');phases.cells.set(5,1,'Revisión técnica cerrada');phases.cells.set(5,2,'Valoración de coautores pendiente');
  set(38,'Comentario','La valoración científica de los coautores y el corte para la reunión completarán la revisión editorial.');
  set(39,'Subtitle','La campaña actual no necesita nuevas recogidas de datos ni optimizaciones');
  const schedule=p.slides.items[38].tables.items[0];
  const scheduleRows=[['4 dic.','Cierre técnico','Síntesis y revisión cruzada'],['5–10 dic.','Revisión de coautores','Interpretación y ajustes justificados'],['11–13 dic.','Ensayo y corte','Versión para la reunión'],['14 dic.','Reunión','Conclusiones y decisiones'],['Después','Integración editorial','Merge con autorización específica']];
  scheduleRows.forEach((r,i)=>r.forEach((v,j)=>schedule.cells.set(i+1,j,v)));
  set(39,'Comentario','Nuevas poblaciones o cambios del modelo requieren un diseño separado. La revisión de autores puede ajustar la interpretación.');
  set(40,'Panel heading','Cierre editorial',3);
  set(40,'Contenido','Revisar el manuscrito EN y ensayar la presentación. Los resultados de esta cohorte ya están recogidos.',3);
  set(40,'Contenido','Interpretar los límites impuestos por el balance y el techo alfa. El mínimo de servicio STO/alfa50 es del 99,809005 %.',1);
  set(46,'Comentario','La proyección se lee junto con la penalidad de capacidad y la admisibilidad. Comparar los modos por separado.');
  set(45,'Comentario','Se exige mejora estricta en alguna dimensión. Los intervalos no son estadísticos ni cotas de óptimos económicos. El servicio superpuesto puede impedir certificar dominancia.');
  set(47,'Title','La política decide qué comparador es admisible');
  set(47,'Panel heading','Servicio con y sin excesos',0);
  set(47,'Panel heading','Comparación dentro de la política',1);
  set(47,'Panel heading','Existencias y límites del modelo',2);
  set(47,'Contenido','Alfa50 impone una cota de 99,674 Mt de soja al final del horizonte. El balance explica esa retención.',2);

  // Replace the alpha text panel with an editable stock exhibit.
  const alphaSlide=p.slides.items[30];
  if(alphaSlide.charts.items.length)throw Error('Alpha chart already present');
  set(31,'Title','El techo alfa obliga a retener grano');
  set(31,'Subtitle','Existencias al final de diciembre de 2025, en Mt. STO muestra expectativas');
  for(const x of alphaSlide.shapes.items.filter(x=>['Panel heading','Contenido'].includes(x.name)))x.text='';
  alphaSlide.charts.add('bar',{
    position:{left:60,top:235,width:810,height:325},categories:['P0','alfa60','alfa50'],
    series:['det','sto'].map((mode,i)=>({name:mode.toUpperCase(),fill:i?'#008894':'#1D4F7B',
      values:['P0','P3','P4'].map(profile=>by[`${mode}/${profile}/K4`].expected_final_stock_t/1e6)})),
    barOptions:{direction:'column',grouping:'clustered',gapWidth:70},hasLegend:true,
    legend:{position:'bottom',textStyle:{fontSize:16,typeface:'Arial'}},
    dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0',textStyle:{fontSize:14,typeface:'Arial'}},
    xAxis:{...styles},yAxis:{...styles,title:'Existencias finales (Mt)',min:0,max:115},
    chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{style:'solid',fill:'none',width:0}
  });
  const callout=alphaSlide.shapes.add({name:'Interpretación del balance',geometry:'textbox',position:{left:905,top:285,width:310,height:240},fill:'none',line:{style:'solid',fill:'none',width:0}});
  callout.text=rich('Soja con alfa50\nCota por balance:\n99,674 Mt\n\nToda la oferta se conserva y el inventario terminal es libre.');
  callout.text.style={fontSize:'19pt',typeface:'Arial',color:'#14283F'};
  set(31,'Comentario','STO/alfa50 conserva una falta esperada positiva de 159.749 t de maíz. La retención de soja no implica servicio completo de cada producto.');

  // Native parallel-coordinate displays, with four representative actual vectors.
  const parSlide=p.slides.items[42];
  if(parSlide.charts.items.length)throw Error('Parallel charts already present');
  set(43,'Title','Cuatro planes muestran distintos compromisos');
  set(43,'Subtitle','Coordenadas paralelas por modo. 0 indica el mejor valor observado en cada dimensión');
  for(const x of parSlide.shapes.items.filter(x=>['Panel heading','Contenido'].includes(x.name)))x.text='';
  const selected=['P0/K4','P2/K1','P3/K4','P4/K4'];
  const colors=['#1D4F7B','#168173','#C16A22','#8B3E69'];
  const normalization=[];
  for(const [index,mode] of ['det','sto'].entries()){
    const all=data.coordinates.filter(x=>x.mode===mode);
    const dimensions=[x=>x.economic_cost_BRL,x=>1-x.aggregate_service_ratio,x=>x.capacity_penalty_BRL];
    const ranges=dimensions.map(f=>[Math.min(...all.map(f)),Math.max(...all.map(f))]);
    const values=selected.map(s=>{const r=by[mode+'/'+s];return dimensions.map((f,i)=>(f(r)-ranges[i][0])/(ranges[i][1]-ranges[i][0]));});
    normalization.push({mode,ranges,selected,values});
    parSlide.charts.add('line',{
      position:{left:60+600*index,top:230,width:560,height:335},title:mode.toUpperCase(),
      titleTextStyle:{fontSize:'15pt',typeface:'Arial',fill:'#14283F'},
      categories:['Coste económico','Déficit relativo','Penalidad capacidad'],
      series:selected.map((s,i)=>({name:s==='P0/K4'?'P0/K4':s==='P2/K1'?'beta95/K1':s==='P3/K4'?'alfa60/K4':'alfa50/K4',values:values[i],smooth:false,
        line:{style:'solid',fill:colors[i],width:2},marker:{symbol:'circle',size:5,fill:colors[i]}})),
      hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:'10pt',typeface:'Arial'}},
      lineOptions:{smooth:false},
      xAxis:{textStyle:{fontSize:'10pt',typeface:'Arial'}},
      yAxis:{min:0,max:1,majorUnit:.5,textStyle:{fontSize:'10pt',typeface:'Arial'},title:'Posición en el rango observado'},
      chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{style:'solid',fill:'none',width:0}
    });
  }
  for(const [n,top,height] of [[29,610,42],[32,626,35],[33,626,35]]){
    for(const x of p.slides.items[n-1].shapes.items.filter(x=>['Comentario','Comentario de lectura'].includes(x.name)))x.position={...x.position,top,height};
  }
  set(32,'Comentario','Coste sin penalizaciones. Gap de Z. Las reutilizaciones conservan la cota original.');
  set(33,'Comentario','STO/alfa50: mínimo por producto/escenario 99,809005 %. Agregado esperado 99,976428 %.');
  set(43,'Comentario','Menor es mejor en los tres ejes. Cada rango utiliza los ocho vectores de su modo. La figura no asigna pesos ni selecciona una política preferida.');

  // Excel-compatible plotting precision. Scientific CSVs and interval tests are untouched.
  const graphNumber=v=>v===null?v:Number(v.toPrecision(12));
  for(const slide of p.slides.items)for(const chart of slide.charts.items)for(const series of chart.series.items){
    if(Array.isArray(series.values))series.values=series.values.map(graphNumber);
    if(Array.isArray(series.xValues))series.xValues=series.xValues.map(graphNumber);
  }
  // Fit the existing dense native tables in PowerPoint without changing their rows.
  for(const [n,rows,cols] of [[29,10,3],[32,10,6],[33,10,6],[44,6,3]]){
    const table=p.slides.items[n-1].tables.items[0];
    for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){
      const cell=table.getCell(r,c),text=String(cell.text);
      cell.text.style={fontSize:r===0?'14pt':'13.5pt',typeface:'Arial',bold:r===0};
      table.cells.set(r,c,rich(text));
    }
  }

  for(const [i,s] of p.slides.items.entries()){
    const n=i+1;
    s.hidden=!core.has(n);
    const source=n>=20?'Campaña Agrologistic MVP3.0, 215 almacenes, calendario 2021–2025':'Especificación metodológica Agrologistic MVP3.0, revisión de diciembre de 2026';
    const footer=s.shapes.items.find(x=>x.name==='Pie');if(footer)footer.text='Fuente: '+source;
    const refs=['docs/evidence/mvp3_a1_a5_20261203/summary.json y tablas asociadas; docs/evidence/mvp3_s3r_20261204/canonical_claims_EN_ES.csv.'];
    if([7,23,26,47].includes(n))refs.push('A4_activation_installation_use.csv y A4_open_flags_without_installed_capacity.csv, revisión del4de diciembre.');
    if([13,31,47].includes(n))refs.push('terminal_stock_conservation_bounds.csv,40filas producto/escenario; terminal_stock_expected_bounds.csv.');
    if(n===2)refs.push('PR157, manuscrito aprobado, pregunta y objetivos protegidos. Traducción ES preservada en esta presentación.');
    if([35,43,45,46,47].includes(n))refs.push('robust_policy_menus.json y A5_coordinates_intervals.csv. Intervalos de consistencia numérica, no estadísticos ni cotas de óptimos por componente.');
    if(s.charts.items.length)refs.push('Representación gráfica con12cifras significativas para compatibilidad Excel. Los CSV conservan la precisión original y sustentan las pruebas de dominancia.');
    if(n<20)refs.push('docs/mvp3_s1m_specification_20261128.md, secciones2–7; src/logic/optimization_gurobipy.py y optimization_gurobipy_stochastic.py.');
    const cue=cues[n].replace(/(?<=[a-záéíóúñ])(?=\d)|(?<=\d)(?=[a-záéíóúñ])/g,' ').replace(/(\d)(R\$|BRL|Mt)/g,'$1 $2').replace(/DETP0/g,'DET/P0').replace(/flags/g,'indicadores');
    const paragraphs=makeSpeakerNotesParagraphs({cues:[cue,core.has(n)?'Recorrido principal sugerido.':'Diapositiva de apoyo disponible para preguntas.'],sources:refs});
    for(const para of paragraphs)for(const run of para.runs??[])if(run.run==='Notes')run.run='Notas';else if(run.run==='Sources')run.run='Fuentes';
    s.speakerNotes.text=paragraphs;
  }
  return {slides:48,normalization,main_route:[...core],changed:[2,7,20,26,31,36,38,39,40,43,46,47],native_charts:p.slides.items.reduce((a,s)=>a+s.charts.items.length,0)};
}
