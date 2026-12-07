export async function reviseScaleES(presentation, scale, makeSpeakerNotesParagraphs) {
  const slides = presentation.slides.items;
  if (slides.length !== 48) throw new Error("Se esperaba la presentación de 48 diapositivas.");
  const shape = (n, name, index = 0) => {
    const found = slides[n - 1].shapes.items.filter((item) => item.name === name)[index];
    if (!found) throw new Error(`Falta el elemento ${n}/${name}/${index}.`);
    return found;
  };
  const set = (n, name, text, index = 0) => {
    const item = shape(n, name, index);
    const prior = String(item.text);
    const chunks = text.split(/([αβ])/).filter(Boolean);
    if (chunks.some((part) => /^[αβ]$/.test(part))) {
      item.text = [{runs: chunks.map((run) => ({
        run, ...(/^[αβ]$/.test(run) ? {style: {typeface: "Cambria Math"}} : {}),
      }))}];
    } else if (prior.trim()) {
      item.text.replace(prior, text);
    } else {
      item.text = text;
    }
  };
  const scaleSource = "docs/evidence/mvp3_sto_scale_synthesis_20261207.json";
  const policySource = "docs/evidence/mvp3_a1_a5_20261203/robust_policy_menus.json";
  const notes = (n, cues, sources) => {
    const parts = makeSpeakerNotesParagraphs({cues, sources});
    for (const part of parts) for (const r of part.runs ?? []) {
      if (r.run === "Notes") r.run = "Notas";
      if (r.run === "Sources") r.run = "Fuentes";
    }
    slides[n - 1].speakerNotes.text = parts;
  };

  set(1, "Alcance", "Plan metodológico y resultados validados");
  set(1, "Corte", "Revisión del 7 de diciembre de 2026");
  notes(1, [
    "Presentar la pregunta computacional y la serie cronológica. Las políticas se comparan en h215.",
  ], [scaleSource, policySource]);
  notes(2, [
    "Mantener la pregunta de investigación aprobada. Distinguir la comparación histórica de la serie cronológica STO con K fijo.",
  ], ["Manuscrito aprobado de la PR157, introducción.", scaleSource]);
  set(35, "Subtitle", "Coste económico, servicio nacional y penalización de capacidad");
  set(35, "Contenido",
      "Comparar el peor valor de un plan con el mejor del otro entre planes admisibles.",
      3);
  set(35, "Comentario",
      "La frontera describe los planes observados en h215 para cada modo y política.");
  set(38, "Subtitle", "Resultados validados al 7 de diciembre de 2026");
  set(38, "Comentario", "La serie STO/P0/K4 se completó en h300, h400 y h500.");
  slides[37].tables.items[0].cells.set(5, 2, "Artículo y apéndices finalizados");
  notes(38, ["Usar la diapositiva 41 para los resultados de la ampliación cronológica."],
        [scaleSource, policySource]);

  const scaleSlide = slides[40];
  set(41, "Title", "h300, h400 y h500 cumplen el criterio P0");
  set(41, "Subtitle", "STO con K = 4 y servicio nacional completo en los nueve escenarios de cada caso");
  set(41, "Pie", "Campaña cronológica Agrologistic MVP3.0, Apéndice G");
  set(41, "Comentario",
      "Entre h300 y h500, el coste bajó 10,19 mil millones de BRL, principalmente por el transporte.");
  const inspected = await presentation.inspect({
    select: "$.slides[40].elements[*]", include: ["id", "name"],
  });
  const panels = inspected.records.filter((item) => ["Panel heading", "Contenido"].includes(item.name));
  if (panels.length !== 4) throw new Error("La maqueta de la diapositiva 41 ha cambiado.");
  for (const item of panels) presentation.delete(item.id);
  const format = (n, digits) => new Intl.NumberFormat("es-ES", {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  }).format(n);
  const values = [["Población", "Candidatos instalados", "Coste, miles de millones de BRL", "Gap final"]];
  for (const h of [300, 400, 500]) {
    const entry = scale.cases[String(h)];
    if (!entry?.summary.satisfactory || entry.summary.independent_validation !== "accepted"
        || entry.service_by_scenario.length !== 9 || !entry.service_by_scenario.every((s) => (
          Math.abs(s.service_level - 1) <= 1e-8
        ))) throw new Error(`El caso h${h} no coincide con la validación.`);
    const cost = Object.values(entry.expected_grouped_costs_BRL).reduce((a, b) => a + b, 0);
    values.push([`h${h}`, String(entry.warehouse.physically_installed),
      format(cost / 1e9, 3), `${format(entry.summary.common_relative_gap * 100, 6)} %`]);
  }
  const table = scaleSlide.tables.add({
    rows: 4, columns: 4, left: 60, top: 232, width: 1160, height: 252,
    columnWidths: [170, 270, 470, 250], values,
  });
  table.styleOptions = {headerRow: false, bandedRows: false, firstColumn: false};
  table.borders.assign({style: "solid", fill: "#D3DCE5", width: 1});
  for (let row = 0; row < 4; row++) for (let col = 0; col < 4; col++) {
    const cell = table.getCell(row, col);
    cell.fill = row === 0 ? "#17334D" : row % 2 === 0 ? "#EAF2F6" : "#FFFFFF";
    cell.text.style = {
      fontSize: row === 0 ? "17pt" : "21pt", typeface: "Arial",
      bold: row === 0 || col === 0, color: row === 0 ? "#FFFFFF" : "#17334D",
      alignment: col === 0 ? "left" : "right",
    };
  }
  scaleSlide.shapes.add({
    name: "Comparación computacional", geometry: "textbox",
    position: {left: 60, top: 510, width: 1160, height: 46},
  }).text = [{
    runs: [{
      run: "h215 se midió en Intel. La serie h300–h500 usó AMD y otra asignación de memoria.",
      style: {fontSize: "16pt", typeface: "Arial", color: "#17334D"},
    }],
  }];
  scaleSlide.hidden = false;
  notes(41, [
    "K=4 es un valor fijo para esta comparación. Las pruebas de políticas α y β y el contraste DET/STO se concentran en h215.",
    "Los cuatro componentes de P0 quedaron dentro de las tolerancias en todos los escenarios.",
  ], [scaleSource]);
  set(45, "Subtitle", "Admisibilidad por política y comparación conservadora por intervalos");
  set(45, "Contenido",
      "Comprobar la política en el menú común K4. En P0 se certifican tres planes dominados en DET y cinco en STO.");
  set(45, "Comentario",
      "La dominancia exige una mejora estricta. Si los intervalos se solapan, la relación queda sin certificar.");
  notes(45, [
    "Conservar el K original de cada plan. Comparar el extremo desfavorable de un plan con el favorable del otro.",
    "Los intervalos representan la reconstrucción numérica. El gap del objetivo penalizado es otra medida.",
  ], [policySource, "docs/evidence/mvp3_a1_a5_20261203/A5_coordinates_intervals.csv"]);
  set(47, "Contenido", "K1 cumple los pisos β con emergencias. K4 cierra la referencia P0.");
  set(47, "Contenido",
      "En el menú STO con α = 60 %, P3 domina a P4. El menú α = 50 % excluye a P3.", 1);
  notes(47, [
    "La política define qué soluciones entran en la comparación. La frontera observada depende del menú admisible.",
  ], [policySource]);
  notes(48, [
    "Cerrar con h215 y con la evidencia de escala. K4 cumple la referencia P0 en la serie STO de las tres poblaciones mayores.",
  ], [scaleSource, policySource]);
  return {changed: [1, 2, 35, 38, 41, 45, 47, 48], visible: 23, values};
}
