// Edit the existing deck in place, preserving IDs and unrelated content.
export async function revise({presentation}) {
  const p=presentation;
  const set=(i,n,t)=>{const x=p.slides.items[i].shapes.items.find(s=>s.name===n);if(!x)throw Error(`${i}/${n}`);x.text=t;return x;};
  const clean=t=>t.replace(/K\s*=\s*1,\s*2,\s*3,\s*4,\s*5,\s*6/g,'K = 1, 2, 3, 4')
    .replace(/1…6|1\.\.6/g,'1…4').replace(/K5\/K6|K5 y K6|K = 5\/6/g,'niveles posteriores')
    .replace(/K\s*=\s*6/g,'K = 4').replace(/hasta K=6/g,'hasta K=4')
    .replace(/\\alpha/g,'α').replace(/\\beta/g,'β');
  const rich=t=>t.split('\n').map(line=>({runs:line.split(/([αβ])/).filter(Boolean).map(run=>
    /[αβ]/.test(run)?{run,style:{typeface:'Cambria Math',italic:false}}:{run})}));
  const tables={4:2,7:3,14:3,18:2,21:5,23:2,24:5,28:3,31:6,32:6,36:3,37:3,38:3};
  set(1,'Title','La pregunta de investigación de la versión PR157');
  set(1,'Subtitle','Escalabilidad computacional y calidad alcanzable de las soluciones MILP');
  const question='¿Cómo afecta la escalabilidad computacional a la resolución óptima de los modelos de diseño de redes de almacenamiento de granos y localización de hubs?';
  const q=set(1,'Mensaje',question);q.position={left:80,top:235,width:1120,height:150};q.text.fontSize=32;
  p.slides.items[1].shapes.items.find(x=>x.name==='Mensaje principal').position={left:60,top:219,width:1160,height:180};
  const d=set(1,'Desarrollo','La revisión desarrolla los modelos DET/STO y la interpretación agrícola dentro de los objetivos originales. Los controles de inversión y política no sustituyen la pregunta de investigación.');
  d.position={left:60,top:430,width:1160,height:135};d.text.fontSize=28;
  p.slides.items[1].speakerNotes.text='Traducción al español de la pregunta aprobada en el artículo PR157, página 2. Se conserva la pregunta original sobre escalabilidad computacional y resolución óptima; la optimalidad se interpreta mediante la calidad MILP alcanzable. El título, resumen, introducción, objetivos y marco teórico del artículo se conservan sin cambios.';
  set(11,'Title','Beta (β): piso de abastecimiento nacional');
  set(12,'Title','Alfa (α): techo de exportación');
  set(12,'Explicación','α = 0,60 limita la exportación al 60 % de la oferta; α = 0,50 la limita al 50 %. Se mantienen los límites por destino y periodo.');
  set(27,'Title','Qué cambia al imponer alfa (α) y beta (β)');
  if(p.slides.items[14].tables.items[0].rows.length===7)p.slides.items[14].tables.items[0].deleteRows({index:5,count:2});
  if(p.slides.items[24].tables.items[0].rows.length===6)p.slides.items[24].tables.items[0].deleteRows({index:5,count:1});
  for(let i=0;i<Math.min(43,p.slides.items.length);i++){
    const s=p.slides.items[i];
    for(const x of s.shapes.items){const before=String(x.text);const after=clean(before);if(after!==before)x.text=after;if(/[αβ]/.test(after))x.text=rich(after);}
    if(tables[i])for(const t of s.tables.items)for(let r=0;r<t.rows.length;r++)for(let c=0;c<tables[i];c++){
      const cell=t.getCell(r,c),before=String(cell.text),after=clean(before);
      if(after!==before)cell.value=after;if(/[αβ]/.test(after))cell.value=rich(after);
    }
    const n=s.speakerNotes.text;
    if(typeof n==='string')s.speakerNotes.text=clean(n);
    else if(Array.isArray(n))s.speakerNotes.text=JSON.parse(JSON.stringify(n),(_,v)=>typeof v==='string'?clean(v):v);
  }
  set(36,'Comentario','Las búsquedas P0 están cerradas en K4 y las de servicio beta en K1. Recuperar el archivo pendiente no exige repetir el cálculo.');
  const C={navy:'#14283F',teal:'#008590',ink:'#19344A',muted:'#60778B',light:'#EAF4F5'};
  const box=(s,n,t,x,y,w,h,size=20,color=C.ink,bold=false)=>{const a=s.shapes.add({name:n,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});a.text=t;a.text.style={typeface:'Arial',fontSize:size+'pt',color,bold,insets:0,verticalAlignment:'top',autoFit:'none',wrap:'square'};return a;};
  const add=(title,sub,note)=>{const s=p.slides.add({width:1280,height:720});s.background.fill='#FFFFFF';s.shapes.add({name:'Borde superior',geometry:'rect',position:{left:0,top:0,width:1280,height:10},fill:C.teal,line:{style:'solid',fill:'none',width:0}});box(s,'Encabezado','AGROLOGISTIC / MVP3.0',60,30,1100,25,10,C.teal,true);box(s,'Title',title,60,75,1160,64,30,C.navy,true);box(s,'Subtitle',sub,60,150,1160,62,17,C.muted);box(s,'Pie','Resultados y análisis pendientes, corte del 3 dic. 2026',60,683,1050,20,10,C.muted);box(s,'Número','',1160,681,60,24,11,C.teal,true);s.speakerNotes.text=note+'\n\nFuentes: contrato S1-M, sección 7; docs/evidence/mvp3_observed_frontier_20261203.json. Los paneles pendientes no son resultados ni nuevas ejecuciones.';return s;};
  if(!p.slides.items.some(s=>s.shapes.items.some(x=>String(x.text)==='Cómo construiremos la frontera multivariada'))){
    const old=p.slides.items.map(s=>s.id),added=[];
    let s=add('Cómo construiremos la frontera multivariada','Tres coordenadas de cada vector validado, con DET y STO en paneles separados','La optimización realizada fue escalar. La frontera será empírica sobre las soluciones observadas, no una prueba de óptimo multiobjetivo global. El servicio primario es la razón de entregas/demanda; en STO se utilizan totales esperados. El mínimo por producto y escenario acompaña esa razón.');added.push(s.id);
    const cards=[['1. Coste económico','Minimizar inversión más operación.\nExcluir las penalizaciones artificiales.'],['2. Abastecimiento','Maximizar el servicio doméstico agregado.\nConservar también el peor producto/escenario.'],['3. Exceso de capacidad','Minimizar el coste de los excesos estático, de recepción y de expedición.']];
    cards.forEach((a,i)=>{const x=60+i*400;box(s,'Panel heading',a[0],x,235,360,70,23,C.teal,true);box(s,'Contenido',a[1],x,325,360,190,21);});box(s,'Comentario','K, alfa y beta identifican los controles. Inversión, exportación y existencias explican el resultado; no son automáticamente objetivos a maximizar.',60,578,1160,72,17,C.teal);
    s=add('De los retornos a una tabla de evidencia','Ya reunimos 15 vectores únicos aceptados; las reutilizaciones no crean nuevas observaciones','Ocho P0, cuatro beta/K1 y tres alfa/K4 aceptados. STO/alfa50 sigue pendiente de transferencia íntegra. Cada fila conserva modo, perfil, K, tres coordenadas, gap y hash del informe. La tabla distingue el menú de distintos controles de una frontera dentro de un único conjunto admisible.');added.push(s.id);
    const values=[['Bloque','Vectores aceptados','Tratamiento'],['P0: K1–K4, DET/STO','8','Conservar las secuencias observadas'],['Beta90/95: K1, DET/STO','4','Emergencias permitidas'],['Alfa: K4','3','STO/alfa50 pendiente de archivo'],['Perfiles reutilizados','0 vectores nuevos','Vincular al vector y cota originales'],['Total observado','15','Sin duplicar fallos ni transferencias']];
    const t=s.tables.add({rows:6,columns:3,left:60,top:230,width:1160,height:310,columnWidths:[465,225,470],values});t.borders.assign({style:'solid',fill:'#FFFFFF',width:1});for(let r=0;r<6;r++)for(let c=0;c<3;c++){t.getCell(r,c).fill=r===0?C.navy:(r%2?'#F3F7FA':'#FFFFFF');t.getCell(r,c).text.style={typeface:'Arial',fontSize:'17pt',bold:r===0,color:r===0?'#FFFFFF':C.ink,insets:{left:12,right:10,top:7,bottom:6},verticalAlignment:'middle'};}
    box(s,'Comentario','Tablas y resúmenes existentes: no se requiere una nueva optimización para reunir las coordenadas de estos 15 puntos.',60,580,1160,65,18,C.teal);
    s=add('Qué significa dominar otra alternativa','No empeorar en ninguna de las tres coordenadas y mejorar estrictamente en alguna','El cálculo actual clasifica candidatos por valores puntuales. Una dominancia robusta exige intervalos de reconstrucción numérica por coordenada. Si se solapan o faltan, la comparación sigue sin resolver. El gap de Z no es un intervalo de confianza ni una cota del coste económico aislado.');added.push(s.id);
    box(s,'Fórmula','A: coste no mayor, servicio no menor y exceso no mayor que B',60,235,1160,90,25,C.navy,true);box(s,'Contenido','Comparar primero dentro del mismo modo y nivel K. Identificar los controles de política: un plan que viola el techo de exportación de B no es una alternativa admisible bajo esa política.',60,350,1160,120,22);box(s,'Comentario','Mostrar por separado el menú entre K1–K4. Sus cambios en oportunidad de inversión impiden atribuir las diferencias solo a una política.',60,540,1160,100,19,C.teal);
    s=add('Espacio para la frontera y sus diagnósticos','Figuras pendientes de síntesis y de intervalos numéricos; no se dibujan puntos simulados','La dispersión utilizará coste económico frente a servicio y una codificación adicional del coste de exceso. Las coordenadas paralelas conservarán la dirección preferida de cada objetivo; la normalización será solo visual. La tabla mantendrá las unidades originales. No interpolar casos ausentes ni construir una superficie continua como si fuera una frontera global.');added.push(s.id);
    [['Coste–servicio y exceso','Paneles DET y STO\nColor: coste de exceso de capacidad\nEtiquetas: perfil y K'],['Coordenadas paralelas','Coste, servicio y penalización\nPanel físico complementario:\nt·periodo estático y toneladas de manejo']].forEach((a,i)=>{const x=60+i*600;box(s,'Panel heading',a[0],x,230,560,60,22,C.teal,true);s.shapes.add({name:'Espacio reservado',geometry:'rect',position:{left:x,top:300,width:560,height:230},fill:'#F3F7FA',line:{style:'solid',fill:'#B8C9D6',width:1}});box(s,'Contenido reservado',a[1],x+20,330,520,160,20,C.muted);});box(s,'Comentario','Los puntos candidatos ya pueden describirse. La clasificación robusta queda pendiente hasta disponer de los intervalos de cada coordenada.',60,575,1160,70,18,C.teal);
    s=add('Cómo interpretaremos y discutiremos la frontera','La geometría orienta la discusión, sin sustituir la validación física ni las restricciones','Conservar las tres cantidades físicas de exceso. Un gran valor estático es exposición acumulada, no capacidad instalada. Una alternativa aparentemente dominada en el menú general puede ser pertinente bajo una política más restrictiva. No hay estimación de VSS/EVPI ni preferencia social única implícita.');added.push(s.id);
    [['Servicio frente a emergencias','¿Cuánto cuesta elevar el servicio y qué exceso adicional exige?'],['Política frente a admisibilidad','¿Se permite realmente el plan usado como comparador bajo el mismo control?'],['Calidad frente a preferencia','¿La diferencia supera la incertidumbre numérica y qué compensación aceptan los coautores?']].forEach((a,i)=>{box(s,'Panel heading',a[0],60,230+i*113,1160,45,22,C.teal,true);box(s,'Contenido',a[1],60,276+i*113,1160,58,20);});
    p.slides.reorder([...old.slice(0,-1),...added,old.at(-1)]);
  }
  for(let i=0;i<p.slides.items.length;i++){const n=p.slides.items[i].shapes.items.find(x=>x.name==='Número');if(n)n.text=String(i+1).padStart(2,'0');}
  return {slides:p.slides.items.length,greek_font:'Cambria Math',K_exposed:[1,2,3,4],research_question:'PR157 restored in Spanish',new_frontier_slides:5};
}
