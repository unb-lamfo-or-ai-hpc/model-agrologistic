function repair(text) {
  const before = String(text);
  const replaceEvery = (from, to) => {
    while (String(text).includes(from)) {
      const current = String(text);
      text.replace(from, to);
      if (String(text) === current) throw new Error(`No se pudo sustituir ${from}`);
    }
  };
  for (const match of before.matchAll(/\b(alfa|beta)\s*\(\s*[αβ?]\s*\)/gi)) {
    replaceEvery(match[0], match[1]);
  }
  for (const [symbol, name] of [["α", "alfa"], ["β", "beta"]]) {
    for (const digit of "0123456789") replaceEvery(symbol + digit, name + " " + digit);
    replaceEvery(symbol, name);
    if (String(text).includes(symbol)) throw new Error(`Quedó un símbolo pendiente: ${symbol}`);
  }
  return String(text) !== before;
}

export function fixPolicySymbolsES(presentation) {
  const changed = [];
  const pending = [];
  for (const [index, slide] of presentation.slides.items.entries()) {
    if (index < 2) continue;
    let updated = false;
    for (const shape of slide.shapes.items) {
      const text = String(shape.text);
      if (/[αβ]|\b(?:alfa|beta)\s*\(\s*\?\s*\)/i.test(text)) {
        updated = repair(shape.text) || updated;
      }
      if (/[�□]/.test(String(shape.text))) pending.push({slide: index + 1, name: shape.name});
    }
    for (const table of slide.tables.items) {
      for (let row = 0; row < table.rows.length; row++) {
        for (let col = 0; col < table.columnCount; col++) {
          const cell = table.getCell(row, col);
          if (/[αβ]/.test(String(cell.text))) updated = repair(cell.text) || updated;
          if (/[�□]/.test(String(cell.text))) pending.push({slide: index + 1, row, col});
        }
      }
    }
    if (updated) changed.push(index + 1);
  }
  if (pending.length) throw new Error(`Glifos pendientes: ${JSON.stringify(pending)}`);
  return changed;
}
