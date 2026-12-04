export async function completeSynthesis({presentation:p}, rows) {
  const rich=t=>t.split('\n').map(line=>({runs:line.split(/([αβ])/).filter(Boolean).map(run=>/[αβ]/.test(run)?{run,style:{typeface:'Cambria Math'}}:{run})}));
  const set=(i,n,t,k=0)=>{const x=p.slides.items[i].shapes.items.filter(x=>x.name===n)[k];if(!x)throw Error(`${i}/${n}/${k}`);x.text=rich(t);};
  p.slides.items[25].shapes.items.filter(x=>x.name==='Estado pendiente').forEach(x=>x.text='Síntesis local completada');
  set(25,'Subtitle','Referencia P0/K4: resultados del horizonte de 60 meses; toneladas acumuladas');
  for(const x of p.slides.items[25].shapes.items){
    if(String(x.text).startsWith('Mapa de capacidad'))x.text=rich('69 candidatos abiertos en ambos modos.\n102 almacenes existentes ampliados.\nCapacidad física: DET 28,119 Mt; STO 32,050 Mt.');
    if(String(x.text).startsWith('Entregas nacionales'))x.text=rich('Entrega doméstica: 677,712 Mt.\nExportación DET/STO: 691,897/691,379 Mt.\nExistencias finales: 4,811/5,329 Mt.');
  }
  const t=p.slides.items[32].tables.items[0];
  t.cells.set(5,2,'99,809005');t.cells.set(8,2,'99,809005');
  set(32,'Comentario','Alfa50/P6/P8: mínimo reconstruido por producto y escenario del 99,809005 %; servicio agregado esperado del 99,976428 %.');
  p.slides.items[32].speakerNotes.text='La reconstrucción íntegra sustituye la cota suficiente previa de99,724983% por el mínimo producto/escenario99,8090050108%. Los ocho certificados P5–P8 están aceptados: no son nuevas ejecuciones. Se conserva la falta positiva de P4/STO y la cota original de Z.';
  set(36,'Comentario','Campaña recogida: 16 vectores originales y ocho certificados P5–P8. Síntesis A1–A5 e intervalos numéricos completos; continúa la revisión de los coautores.');
  set(42,'Title','Construcción de la frontera multivariada observada');
  set(43,'Comentario','A1: 160 balances de horizonte. A2: 9.600 cuentas mensuales. A4: 3.440 decisiones de almacén. Ninguna nueva optimización.');
  set(44,'Subtitle','Intervalos de reconstrucción: peor(A) frente a mejor(B); la superposición queda sin resolver');
  set(44,'Contenido','En el conjunto objetivo común K4, se conservan los K originales y se comprueba cada política. En P0 se certifican tres vectores dominados DET y cinco STO.');
  set(44,'Comentario','No son intervalos estadísticos ni cotas del óptimo económico. Servicio igual con intervalos superpuestos puede impedir certificar dominancia.');
  p.slides.items[44].speakerNotes.text='Tolerancias congeladas:a=1e-5,r=1e-8. Costes:envolvente original/reconstruido, presupuestos de redondeo y suma por componentes. Servicio:sumas binarias exactas, conciliación entrega/demanda frente a1-falta/demanda y presupuesto de balances domésticos. Menús separados DET/STO y filtrados por política. En STO/alfa60,P3 domina robustamente P4; en alfa50,P3 no es admisible. No hay certificado global de Pareto.';
  set(45,'Title','Menú observado: proyección coste–servicio');
  set(45,'Subtitle','Ocho vectores por modo; K1–K4 originales. Azul: P0; verde: beta; naranja: alfa');
  set(45,'Panel heading','DET',0);set(45,'Panel heading','STO',1);
  for(const x of p.slides.items[45].shapes.items.filter(x=>x.name==='Contenido reservado'))x.text='';
  const slide=p.slides.items[45];
  if(slide.charts.items.length!==0)throw Error('Charts already installed; do not duplicate');
  for(const [idx,mode] of ['det','sto'].entries()){
    slide.charts.add('scatter',{
      position:{left:60+600*idx,top:278,width:560,height:280},hasLegend:false,
      scatterOptions:{style:'marker'},
      series:rows.filter(r=>r.mode===mode).map(r=>({
        name:r.case.split('/').slice(1).join('/'),xValues:[r.economic_cost_BRL/1e9],values:[100*r.aggregate_service_ratio],
        marker:{symbol:r.profile==='P0'?'circle':r.profile==='P1'||r.profile==='P2'?'diamond':'square',size:7,fill:r.profile==='P0'?'#235785':r.profile==='P1'||r.profile==='P2'?'#168173':'#C16A22'},
        dataLabels:{showSeriesName:true,showValue:false,position:r.profile==='P0'&&r.K===3?'bottom':'right',textStyle:{fontSize:10,typeface:'Arial'}}
      })),
      xAxis:{title:'Coste económico (10⁹ BRL)',min:375,max:435,textStyle:{fontSize:11,typeface:'Arial'}},
      yAxis:{title:'Servicio (%)',min:89,max:101,majorUnit:4,textStyle:{fontSize:11,typeface:'Arial'}},
      chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{style:'solid',fill:'none',width:0}
    });
  }
  set(45,'Comentario','La versión interactiva añade color por penalidad de capacidad, intervalos y coordenadas paralelas. Los CSV conservan las tres coordenadas y la admisibilidad.');
  slide.speakerNotes.text='16 vectores únicos, no24solves. La proyección no demuestra por sí sola dominancia tridimensional. Exhibiciones científicas interactivas:output/mvp3-a1-a5-20261203/coste_servicio_capacidad_ES.html y coordenadas_paralelas_ES.html. Intervalos exactos y cribado por política:docs/evidence/mvp3_a1_a5_20261203. Las barras de consistencia son menores que los marcadores a esta escala. No hay interpolación ni curva de óptimos globales.';
  set(46,'Title','Interpretación de los resultados multivariados');
  set(46,'Contenido','K1 cumple beta90/95 con emergencias; K4 cierra P0 sin excesos materiales.',0);
  set(46,'Contenido','STO: alfa60 domina el vector alfa50 en el menú alfa60; no es admisible bajo alfa50.',1);
  set(46,'Contenido','Existencias finales STO: 5,329 Mt en P0; 32,820 Mt en alfa60; 99,714 Mt en alfa50.',2);
  for(let i=42;i<=46;i++)set(i,'Pie','Síntesis local cerrada el 3 dic. 2026; revisión científica y editorial pendiente');
  p.slides.items[46].speakerNotes.text='Todos los69candidatos se abren en los16vectores. En K4,la expansión existente pasa de102a143/144enDET y144/145enSTO bajo alfa60/50. La retención de grano aparece en existencias finales y exposición estática; t y t·periodo no se suman. La frontera es observada; las comparaciones no certificadas incluyen empates numéricos sin resolver, no una prueba de eficiencia global.';
  return {slides:p.slides.items.length,unique_vectors:16,reuse_certificates:8,new_native_calls:0};
}
