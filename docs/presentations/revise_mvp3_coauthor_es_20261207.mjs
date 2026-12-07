export const revisedSlides = [17, 26, 32, 33, 34, 38, 39, 40, 41, 43, 44, 45, 46, 47];
export const revisedNotes = [26, 38, 39, 40, 41, 43, 44, 45, 46, 47];

const agricultural = "docs/evidence/mvp3_a1_a5_20261203/synthesis_PTBR.md";
const scale = "docs/evidence/mvp3_sto_scale_synthesis_20261207.json";
const menus = "docs/evidence/mvp3_a1_a5_20261203/robust_policy_menus.json";

export async function reviseCoauthorES(presentation, { live = false } = {}) {
  const slides = presentation.slides.items;
  if (slides.length !== 48) throw new Error("Se esperaba la presentación de 48 diapositivas.");
  const slide = (n) => slides[n - 1];
  const shapes = (n, name) => slide(n).shapes.items.filter((x) => x.name === name);
  const replace = (shape, text) => shape.text.replace(String(shape.text), text);
  const set = (n, name, text, i = 0) => {
    const target = shapes(n, name)[i];
    if (!target) throw new Error(`Falta ${name} en la diapositiva ${n}.`);
    replace(target, text);
  };
  const notes = (n, paragraphs, sources) => {
    slide(n).speakerNotes.text = [
      ...paragraphs, "Fuentes", ...sources,
    ].map((run) => ({ runs: [{ run }] }));
  };
  const cells = (n, rows) => {
    const table = slide(n).tables.items[0];
    for (const [row, entries] of rows.entries()) {
      for (const [column, value] of entries.entries()) table.cells.set(row, column, value);
    }
    return table;
  };

  set(17, "Panel heading", "Cuatro componentes", 2);
  set(17, "Comentario", "Umbral de cero cercano a 0,00001 en la unidad de cada componente acumulado.");

  set(26, "Title", "Inversión instalada y destino del grano");
  set(26, "Subtitle", "h215 con P0 y K = 4. Flujos acumulados en 60 meses");
  const investment = shapes(26, "Contenido reservado");
  if (live) {
    replace(investment[0], "Aperturas binarias: 69 en cada modo.\nCon capacidad instalada: DET 65, STO 69.\nAmpliaciones existentes: 102 por modo.\nCapacidad estática: DET 28,119 Mt, STO 32,050 Mt.");
  } else {
    replace(investment[0], "Con capacidad instalada: DET 65, STO 69.\nAmpliaciones existentes: 102 en cada modo.\nCapacidad estática: DET 28,119 Mt, STO 32,050 Mt.");
  }
  set(26, "Comentario", "DET y STO registran 69 aperturas binarias. En DET, cuatro de ellas carecen de capacidad y actividad.");
  notes(26, [
    "Una apertura binaria identifica una decisión lógica. A4 cuenta como instalado al candidato con capacidad positiva y distingue capacidad elegida de uso.",
    "A1 y A2 sitúan el destino de la oferta en el horizonte y los balances mensuales. Mt equivale a millones de toneladas.",
  ], [agricultural]);

  for (const n of [32, 33]) {
    const headers = ["Caso", "K / evidencia", "Servicio mín. (%)", "Coste (mil M BRL)", "Estático (Mt·periodo)", "Gap de Z (%)"];
    cells(n, [headers]);
    const table = slide(n).tables.items[0];
    for (const [row, label] of ["beta 90 %", "beta 95 %", "alfa 60 %", "alfa 50 %"].entries()) {
      table.cells.set(row + 2, 0, label);
    }
    const message = n === 32
      ? "Coste económico sin penalizaciones. Mt·periodo significa millones de toneladas-periodo."
      : "Con alfa = 50 %, el mínimo por producto y escenario es 99,809 %. El servicio esperado es 99,976 %.";
    set(n, "Comentario", message);
  }
  set(34, "Title", "El coste sube al elevar beta del 90 % al 95 %");
  set(34, "Subtitle", "Soluciones validadas con K = 1, alfa desactivado y emergencias permitidas");
  for (const item of shapes(34, "Contenido reservado")) {
    const prior = String(item.text);
    if (prior.includes("mil millones de R$")) replace(item, prior.replaceAll("mil millones de R$", "miles de millones de BRL").replace(/beta 90\s*→\s*beta 95/, "beta del 90 % al 95 %"));
  }
  set(34, "Comentario", "El contraste compara el coste económico. Z incluye también las penalizaciones.");

  set(38, "Title", "La campaña experimental está completa");
  set(38, "Subtitle", "Situación del MVP3.0 al 7 de diciembre de 2026");
  cells(38, [
    ["Etapa", "Estado", "Evidencia o producto"],
    ["Método y validación", "Concluidos", "Implementación cronológica DET/STO y controles"],
    ["Referencias y políticas", "Concluidas", "P0 con K = 4 y pruebas de alfa y beta en h215"],
    ["Síntesis A1–A5", "Concluida", "16 vectores originales y ocho certificados de reutilización"],
    ["Escala STO/P0/K4", "Concluida", "h300, h400 y h500 validados"],
    ["Artículo y apéndices", "Publicados", "MVP3.0 en revisión de coautores"],
  ]);
  set(38, "Comentario", "El Apéndice G reúne los resultados agrícolas y la instrumentación de la campaña cronológica.");
  notes(38, ["El cierre de los experimentos precede a la revisión editorial. La publicación corresponde a la edición de revisión de coautores."], [agricultural, scale]);

  set(39, "Title", "Preparación de la reunión del 14 de diciembre");
  set(39, "Subtitle", "Con los resultados recogidos, la reunión se centra en su interpretación");
  cells(39, [
    ["Fecha", "Actividad", "Producto"],
    ["7 dic.", "Cierre experimental", "Serie STO h300–h500 y apéndices publicados"],
    ["7–10 dic.", "Revisión de coautores", "Interpretación de costes, servicio y capacidad"],
    ["11–13 dic.", "Ensayo", "Versión de la presentación para la reunión"],
    ["14 dic.", "Reunión", "Discusión de las contribuciones y sus límites"],
    ["Después", "Revisión editorial", "Ajustes acordados por los coautores"],
  ]);
  set(39, "Comentario", "El calendario de la reunión parte de experimentos ya concluidos.");
  notes(39, ["El calendario es editorial. Una ampliación experimental requeriría su propio diseño."], [scale]);

  set(40, "Title", "Tres contribuciones para la planificación agrícola");
  set(40, "Subtitle", "Evidencia para interpretar decisiones de red, calidad de solución y límites");
  const themes = [
    ["Tecnología computacional", "MILP DET/STO a gran escala con instrumentación, validación independiente y trazabilidad."],
    ["Planificación agrícola", "Capacidad instalada, servicio nacional, exportaciones y cuellos de botella de almacenamiento y manejo."],
    ["Evaluación experimental", "Campañas históricas y cronológicas, calidad de solución, recursos y comparación multicriterio."],
    ["Alcance de K = 4", "Referencia experimental. Una decisión pública exige calibrar costes, coeficientes y penalizaciones."],
  ];
  for (const [i, [title, body]] of themes.entries()) {
    set(40, "Panel heading", title, i);
    set(40, "Contenido", body, i);
  }
  notes(40, ["Las tres contribuciones forman un protocolo integrado. Los resultados dependen de las poblaciones, el calendario, los escenarios, los costes y los límites estudiados."], [agricultural, scale]);

  set(41, "Title", "Tres poblaciones cumplen el criterio P0");
  set(41, "Subtitle", "STO con K = 4. Servicio nacional integral y cuatro componentes dentro de tolerancia");
  set(41, "Pie", "Campaña cronológica Agrologistic MVP3.0, Apéndice G");
  set(41, "Comentario", "De h300 a h500, el coste bajó 10,19 mil millones de BRL, principalmente por transporte.");
  if (live) {
    const inspected = await presentation.inspect({ select: "$.slides[40].elements[*]", include: ["id", "name"] });
    for (const item of inspected.records.filter((r) => ["Panel heading", "Contenido"].includes(r.name))) {
      presentation.delete(item.id);
    }
    const table = slide(41).tables.add({
      rows: 4, columns: 4, left: 60, top: 232, width: 1160, height: 252,
      columnWidths: [170, 270, 470, 250],
      values: [
        ["Población", "Candidatos instalados", "Coste (miles de millones de BRL)", "Gap final"],
        ["h300", "138", "384,086", "0,004355 %"],
        ["h400", "206", "379,685", "0,003973 %"],
        ["h500", "251", "373,895", "0,001710 %"],
      ],
    });
    table.styleOptions = { headerRow: false, bandedRows: false, firstColumn: false };
    table.borders.assign({ style: "solid", fill: "#D3DCE5", width: 1 });
    for (let row = 0; row < 4; row++) {
      for (let column = 0; column < 4; column++) {
        const cell = table.getCell(row, column);
        cell.fill = row === 0 ? "#17334D" : row % 2 === 0 ? "#EAF2F6" : "#FFFFFF";
        cell.text.style = { fontSize: row === 0 ? "17pt" : "21pt", typeface: "Arial",
          bold: row === 0 || column === 0, color: row === 0 ? "#FFFFFF" : "#17334D",
          alignment: column === 0 ? "left" : "right" };
      }
    }
    slide(41).shapes.add({
      name: "Comparación computacional", geometry: "textbox",
      position: { left: 60, top: 510, width: 1160, height: 46 },
    }).text = [{ runs: [{ run: "Intel h215 y AMD h300–h500 usaron distinta memoria. Los tiempos se interpretan por configuración.",
      style: { fontSize: "16pt", typeface: "Arial", color: "#17334D" } }] }];
  } else {
    set(41, "Comparación computacional", "Intel h215 y AMD h300–h500 usaron distinta memoria. Los tiempos se interpretan por configuración.");
  }
  slide(41).hidden = false;
  notes(41, [
    "Cada caso satisface el criterio P0 en los nueve escenarios. Las cuatro medidas son demanda no atendida y excesos de almacenamiento, recepción y expedición.",
    "Las poblaciones sucesivas modifican la red y la serie de escala se mantiene en STO/P0/K4. Las políticas y la comparación DET/STO corresponden a h215.",
    "La serie h300–h500 empleó AMD y 960 GiB solicitados. La referencia h215 se ejecutó en Intel con otra asignación de memoria. Los tiempos por fase y gap se describen por configuración.",
  ], [scale]);

  set(43, "Comentario", "Leer coste económico, servicio nacional y penalizaciones de capacidad dentro de cada menú admisible.");
  notes(43, [
    "Las tres coordenadas son coste económico, servicio doméstico y penalización de capacidad. A1–A4 permiten explicar cómo operan los planes y A5 compara alternativas.",
    "La inversión, la exportación y el inventario explican el resultado agrícola. Los mínimos por producto y escenario se conservan junto al indicador agregado.",
  ], [agricultural, menus]);

  set(44, "Title", "A1–A5 vinculan las decisiones y sus efectos");
  set(44, "Subtitle", "16 vectores originales aceptados y ocho certificados de reutilización");
  set(44, "Comentario", "A1: horizonte · A2: meses · A3: costes y excesos · A4: inversión y uso · A5: contrastes por política.");
  notes(44, [
    "A1 contiene 160 balances de horizonte y A2, 9.600 cuentas mensuales. A3 separa los costes y las cuatro medidas físicas; A4 detalla 3.440 decisiones de almacén.",
    "A5 documenta los contrastes y compara intervalos por modo y política. Los ocho certificados remiten a los vectores y cotas originales.",
  ], [agricultural]);

  set(45, "Title", "La dominancia se evalúa entre planes admisibles");
  set(45, "Subtitle", "Los intervalos expresan la incertidumbre de reconstrucción numérica");
  set(45, "Fórmula", "A domina a B si mejora al menos un criterio y es igual o mejor en los demás");
  set(45, "Contenido", "Comparar el extremo desfavorable de A con el favorable de B en coste, servicio y penalización de capacidad.");
  set(45, "Comentario", "Cuando los intervalos impiden concluir, la relación queda sin certificar.");
  notes(45, [
    "El menú común K = 4 conserva el K de origen y aplica las restricciones de la política objetivo. Los modos DET y STO se analizan por separado.",
    "En el menú P0 se certificaron tres vectores dominados en DET y cinco en STO. La no dominancia empírica se limita a los planes y criterios comparados.",
  ], [agricultural, menus]);

  set(46, "Subtitle", "Ejes: coste económico (miles de millones de BRL) y servicio nacional (%)");
  set(46, "Comentario", "Azul: P0 · verde: beta · naranja: alfa. Consultar la penalización de capacidad antes de comparar.");
  for (const chart of slide(46).charts.items) {
    chart.xAxis.textStyle = { fontSize: "11pt" };
    chart.yAxis.textStyle = { fontSize: "11pt" };
    for (const series of chart.series.items) {
      series.dataLabels.textStyle = { fontSize: "9pt" };
    }
  }
  notes(46, ["La proyección conserva ocho vectores por modo. Para certificar dominancia se necesitan la tercera coordenada y los intervalos de A5."], [agricultural, menus]);

  set(47, "Title", "Una política cambia las alternativas comparables");
  set(47, "Subtitle", "Ejemplo STO en h215 con techo de exportación de soja");
  const example = [
    ["Admisibilidad", "P3, con alfa del 60 %, entra en ese menú. Su vector queda fuera del menú con alfa del 50 %."],
    ["Inversión realizada", "Se mide por capacidad instalada positiva. A4 separa apertura, capacidad y uso."],
    ["Dominancia empírica", "En el menú con alfa del 60 %, P3 domina a P4. Con alfa del 50 %, cambia el conjunto comparable."],
  ];
  for (const [i, [title, body]] of example.entries()) {
    set(47, "Panel heading", title, i);
    set(47, "Contenido", body, i);
  }
  notes(47, [
    "Las existencias finales STO son 5,329 Mt en P0, 32,820 Mt con alfa del 60 % y 99,714 Mt con alfa del 50 %. El balance con alfa del 50 % exige al menos 99,674 Mt de soja.",
    "Una relación certificada en el conjunto de planes observados no establece una frontera global.",
  ], [agricultural, menus]);
}
