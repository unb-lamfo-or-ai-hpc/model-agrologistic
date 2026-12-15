import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

const [dataPath, xlsxPath, moduleDirectory, previewPath] = process.argv.slice(2);
if (!dataPath || !xlsxPath || !moduleDirectory) {
  throw new Error("Usage: export_mvp3_outputs.mjs tables.json outputs.xlsx node_modules [preview.png]");
}
const require = createRequire(pathToFileURL(path.join(moduleDirectory, "__mvp3__.cjs")));
const { Workbook, SpreadsheetFile } = await import(
  pathToFileURL(require.resolve("@oai/artifact-tool"))
);
const data = JSON.parse(await fs.readFile(dataPath, "utf8"));
const book = Workbook.create();
const sheets = new Map();
for (const name of Object.keys(data)) sheets.set(name, book.worksheets.add(name));
const font = "Helvetica Neue";
const navy = "#182E43";
const blue = "#154D68";
const muted = "#435F70";
const light = "#D4E5EF";
const chunkRows = 2500;

function numberFormat(heading) {
  if (/fraction|Scenario probability|^Probability$/.test(heading)) return "0.000000%";
  if (/Residual/i.test(heading)) return "0.000000E+00";
  if (heading.includes("(BRL")) return "#,##0.00";
  if (heading.includes("(t") || heading.includes("(GiB)") ||
      heading.includes("(GB)") || heading.includes("(s)") ||
      heading.includes("equivalents") || heading === "Declared quantity") return "#,##0.000";
  return "#,##0";
}

function widthFor(name, heading, j, rows) {
  if (name === "README") return j === 0 ? 36 : 126;
  if (name === "Data Dictionary") return [29, 109, 17, 71][j];
  if (heading.endsWith("SHA-256")) return 66;
  if (heading === "Case") return 23;
  if (heading === "Job") return 13;
  if (heading === "Scenario") return 36;
  if (heading === "Warehouse ID") return 20;
  if (heading === "Physical status") return 31;
  if (heading === "Evidence or interpretation") return 48;
  const max = rows.reduce((acc, row) =>
    typeof row[j] === "string" ? Math.max(acc, row[j].length) : acc, heading.length);
  return Math.min(67, Math.max(17, max + 5));
}

for (const [name, spec] of Object.entries(data)) {
  const sheet = sheets.get(name);
  const { headings, rows } = spec;
  const cols = headings.length;
  const rowCount = rows.length;
  const labelRange = sheet.getRangeByIndexes(5, 1, 1, cols);
  const titleRange = sheet.getRangeByIndexes(1, 1, 1, cols);
  const working = sheet.getRangeByIndexes(1, 1, rowCount + 5, cols);
  sheet.showGridLines = false;
  working.format.font = { name: font, size: 10, color: navy };
  working.format.verticalAlignment = "center";
  sheet.getRange("A1").format.columnWidth = 2.83203125;
  const marker = sheet.getRange("A2");
  marker.values = [["x"]];
  marker.format.font = { name: font, size: 10, color: "#7895A3" };
  sheet.getRange("B2").values = [[spec.title]];
  titleRange.format.rowHeight = 23;
  titleRange.format.font = { name: font, size: 14, bold: true, color: navy };
  titleRange.format.borders = { bottom: { style: "thin", color: light } };
  sheet.getRange("B3").values = [[name]];
  sheet.getRange("B3").format.font = { name: font, size: 10, color: muted };
  sheet.getRange("B5").values = [[spec.description]];
  sheet.getRange("B5").format.font = { name: font, size: 10, color: muted, italic: true };
  labelRange.values = [headings];
  labelRange.format = {
    fill: "#E6F0F5", font: { name: font, size: 10, bold: true, color: navy },
    verticalAlignment: "center", horizontalAlignment: "center", rowHeight: 18,
  };
  const formulaPositions = [];
  for (let start = 0; start < rowCount; start += chunkRows) {
    const cells = rows.slice(start, start + chunkRows).map((row, i) =>
      row.map((value, j) => {
        if (value && typeof value === "object" && value.formula) {
          formulaPositions.push([start + i, j, value.formula]);
          return null;
        }
        return value;
      }));
    sheet.getRangeByIndexes(start + 6, 1, cells.length, cols).values = cells;
  }
  for (const [i, j, f] of formulaPositions) {
    const cell = sheet.getCell(i + 6, j + 1);
    cell.formulas = [[f]];
    if (f.startsWith("=SUMIFS(")) cell.format.font = { name: font, size: 10, color: blue };
  }
  headings.forEach((heading, j) => {
    const dataRange = sheet.getRangeByIndexes(6, j + 1, rowCount, 1);
    dataRange.format.columnWidth = widthFor(name, heading, j, rows);
    if (rows.some(row => typeof row[j] === "number" || row[j]?.formula) &&
        !/(^Check$)/.test(heading)) {
      dataRange.setNumberFormat(numberFormat(heading));
      dataRange.format.horizontalAlignment = "right";
    }
  });
  if (!["README", "Data Dictionary"].includes(name)) {
    const summaryRows = name === "Stochastic Analysis" ? 3 : 0;
    const block = sheet.getRangeByIndexes(5, 1, rowCount + 1 - summaryRows, cols);
    const table = sheet.tables.add(block, true, `MVP3${name.replace(/[^A-Za-z]/g, "")}`);
    table.style = "TableStyleLight9";
    table.showFilterButton = true;
    sheet.freezePanes.freezeRows(6);
    if (summaryRows) {
      const summary = sheet.getRangeByIndexes(6 + rowCount - summaryRows, 1, summaryRows, cols);
      summary.format.fill = "#E6F0F5";
      summary.format.font = { name: font, size: 10, bold: true, color: navy };
    }
  } else {
    sheet.getRangeByIndexes(6, 1, rowCount, cols).format.rowHeight = name === "README" ? 21 : 27;
    sheet.getRangeByIndexes(6, 2, rowCount, 1).format.wrapText = true;
  }
  if (name === "Objective Function") {
    sheet.getRangeByIndexes(6, 19, rowCount, 1).conditionalFormats.addCustom(
      '$T7="Review residual"', { fill: "#FCE4DE", font: { bold: true, color: "#932B1D" } }
    );
  }
  console.log(`${name}: ${rowCount}`);
}

const output = await SpreadsheetFile.exportXlsx(book);
await output.save(xlsxPath);
if (previewPath) {
  const rendered = await book.render({ sheetName: "README", autoCrop: "all", scale: .9, format: "png" });
  await fs.writeFile(previewPath, new Uint8Array(await rendered.arrayBuffer()));
}
