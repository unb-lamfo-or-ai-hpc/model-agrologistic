export async function closeAlpha({presentation:p}) {
  const rich=t=>t.split('\n').map(line=>({runs:line.split(/([αβ])/).filter(Boolean).map(run=>/[αβ]/.test(run)?{run,style:{typeface:'Cambria Math'}}:{run})}));
  const set=(i,n,t,k=0)=>{const x=p.slides.items[i].shapes.items.filter(x=>x.name===n)[k];if(!x)throw Error(`${i}/${n}/${k}`);x.text=rich(t);};
  set(30,'Subtitle','Cuatro retornos aceptados en K4; alfa50 STO conserva déficit doméstico positivo');
  set(30,'Panel heading','STO: ambos techos validados',1);
  set(30,'Contenido','α60: servicio del 100 %; exceso estático esperado de 175,459 millones de t·periodo.\nα50: servicio agregado del 99,9764 %; exceso estático de 799,496 millones de t·periodo.',1);
  set(30,'Comentario','STO/alfa50: déficit esperado de 159.749 t, recepción de 13,3333 t y expedición de 2.701,7228 t. Son cantidades positivas.');
  const t=p.slides.items[32].tables.items[0];
  [['α50','4 / nativa','≥99,72498','429,156','799,496','0,005138'],['P6 / P8','4 / reutiliza P4','≥99,72498','429,156','799,496','Cota P4']].forEach((a,i)=>a.forEach((v,c)=>{t.cells.set(i===0?5:8,c,rich(v));}));
  set(32,'Comentario','En alfa50/P6/P8, ≥ indica una cota conservadora del servicio por producto/escenario; no es su mínimo exacto reconstruido.');
  p.slides.items[32].speakerNotes.text='STO/alfa50/2309702 aceptado tras retransmisión íntegra, SHA e09d925f. Servicio agregado esperado 99,9764281981 %. Falta esperada159.749,0305t, positiva en cuatro escenarios. La suma positiva de falta de cada escenario acota la falta de cualquiera de sus productos; cada cota es menor que el5% de su demanda. Así se prueban beta90/95 y se reutiliza el vector para P6/P8. La cota inferior por producto/escenario es99,7249826613%, no el mínimo exacto. Gap nativo0,0051380245%; conservar cotas originales. Fuente: docs/evidence/mvp3_sto_P4_K4_2309702_review_20261203.json.';
  const b=p.slides.items[36].tables.items[0];b.cells.set(3,1,'4 aceptadas');b.cells.set(3,2,'Ventana alfa cerrada');
  set(36,'Comentario','Las ventanas P0, alfa y beta están cerradas. Continúan la síntesis de los vectores y la interpretación de la frontera empírica.');
  const e=p.slides.items[37].tables.items[0];e.cells.set(3,1,'Concluida');e.cells.set(3,2,'Cuatro casos validados en K4');
  const schedule=p.slides.items[38].tables.items[0];schedule.cells.set(2,1,'Sintetizar A1–A5 y la frontera');
  set(39,'Contenido','Interpretar el inventario y la inversión bajo alfa. Alfa50 STO conserva déficits positivos, aunque satisface los pisos beta por la cota comprobada.',1);
  for(const s of p.slides.items){for(const x of s.shapes.items){const a=String(x.text),v=a.replace(/15 vectores/g,'16 vectores').replace(/15 puntos/g,'16 puntos');if(a!==v)x.text=rich(v);}const n=s.speakerNotes.text;if(typeof n==='string')s.speakerNotes.text=n.replace('Ocho P0, cuatro beta/K1 y tres alfa/K4 aceptados. STO/alfa50 sigue pendiente de transferencia íntegra.','Ocho P0, cuatro beta/K1 y cuatro alfa/K4 aceptados. La transferencia STO/alfa50 está resuelta.');}
  const table=p.slides.items[43].tables.items[0];table.cells.set(3,1,'4');table.cells.set(3,2,'Alfa50 STO: déficit positivo');table.cells.set(5,1,'16');
  p.slides.items[30].speakerNotes.text='Los cuatro casos alfa están aceptados. La transferencia de STO/alfa50 fue resuelta sin nueva ejecución. Servicio agregado99,976428%, falta esperada159.749t y exceso estático799,496Mt·periodo. Este resultado penalizado no cambia la referencia P0/K4 ni convierte los excesos en capacidad física instalada. Fuente: docs/evidence/mvp3_sto_P4_K4_2309702_review_20261203.json.';
  p.slides.items[36].speakerNotes.text='Dieciséis vectores aceptados: ocho P0, cuatro alfa y cuatro beta. Se conserva por separado la tentativa OOM de STO/K2 y su reintento válido. Los perfiles reutilizados no añaden ejecuciones. Ningún job fue repetido para reparar una transferencia.';
  const states=p.slides.items[25].shapes.items.filter(x=>x.name==='Estado pendiente');states.forEach(x=>x.text='Síntesis de los vectores pendiente');
  return {accepted_unique_vectors:16,alpha_cases_accepted:4,transfer_pending:false,new_solver_calls:0,slides:p.slides.items.length};
}
