// Run the standalone panel's controls and chart payload against a DOM/Plotly test double.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

async function verify(filename) {
  const html = fs.readFileSync(filename, "utf8");
  const script = html.slice(html.lastIndexOf("<script>") + 8, html.lastIndexOf("</script>"));
  assert(!script.includes("@@DATA@@"));
  class Element {
    constructor(value = "") {
      this.value = value;
      this.children = [];
      this.events = {};
      this.dataset = {};
      this.classList = { add() {} };
    }
    add(o) { this.children.push(o); }
    appendChild(o) { this.children.push(o); }
    replaceChildren(...items) { this.children = items; }
    addEventListener(name, handler) { this.events[name] = handler; }
    on(name, handler) { this.events[name] = handler; }
    change(value) { this.value = value; this.events.change(); }
  }
  const nodes = Object.fromEntries([
    "mode", "comparison", "plan", "scope", "rows", "selected-title",
    "quantities", "service", "penalty",
  ].map(id => [id, new Element(id === "mode" ? "DET" : "")]));
  const settings = new Map();
  const document = {
    getElementById(id) { assert(nodes[id], id); return nodes[id]; },
    createElement() { return new Element(); },
  };
  const Plotly = {
    react(node, traces, layout) {
      settings.set(node, {traces, layout});
      for (const t of traces) {
        assert(t.x.every(Number.isFinite) && t.y.every(Number.isFinite));
        assert(t.customdata.length === t.x.length);
      }
      return Promise.resolve();
    },
  };
  class Option {
    constructor(text, value) { this.text = text; this.value = value; }
  }
  vm.runInNewContext(script, { document, Plotly, Option });
  assert.equal(nodes.rows.children.length, 4);
  assert.equal(nodes.comparison.children.length, 12);
  await new Promise(resolve => setImmediate(resolve));
  for (const m of ["DET", "STO"]) {
    nodes.mode.change(m);
    for (const option of nodes.comparison.children) {
      nodes.comparison.change(option.value);
      const view = settings.get(nodes.service);
      assert.equal(view.traces.reduce((a, t) => a + t.x.length, 0), nodes.rows.children.length);
      if (option.value === "P0") {
        assert.equal(nodes.rows.children.length, 8);
        assert.equal(view.traces[1].x.length, m === "DET" ? 3 : 5);
      }
      for (const choice of nodes.plan.children) {
        nodes.plan.change(choice.value);
        assert.match(nodes.quantities.textContent, /Minimum product-scenario service/);
        assert(nodes["selected-title"].textContent.endsWith(choice.text));
      }
      const firstCase = nodes.plan.children[0].value;
      nodes.service.events.plotly_click({points: [{customdata: firstCase}]});
      assert.equal(nodes.plan.value, firstCase);
    }
  }
  console.log("24 comparisons: selection, chart payloads, dominance counts and click dispatch verified");
}

verify(process.argv[2]).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
