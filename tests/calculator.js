// Runs the script of the calculator, taken from the built page, on a form reduced to its values.
// Usage: node tests/calculator.js PAGE < {"values": {...}, "measures": [...]}, which prints the results
const fs = require("node:fs");

const { values, measures } = JSON.parse(fs.readFileSync(0, "utf-8"));
const page = fs.readFileSync(process.argv[2], "utf-8");
const [, published] = page.match(/id="sizing-measures">(.*?)<\/script>/s);
const [, script] = page.match(/id="sizing-measures">.*?<\/script>\s*<script>(.*?)<\/script>/s);

const elements = { gateways: {}, each: {}, rps: {}, busy: {}, load: {}, network: {} };
for (const [name, value] of Object.entries(values)) elements[name] = { value: String(value) };
const form = { elements, addEventListener() {}, checkValidity: () => true, querySelector: () => ({}), querySelectorAll: () => [] };
const data = { textContent: measures ? JSON.stringify(measures) : published };
globalThis.document = {
  documentElement: { lang: "en" },
  getElementById: (id) => (id === "sizing" ? form : data),
};

new Function(script)();
console.log(JSON.stringify(Object.fromEntries(Object.entries(elements).map(([name, element]) => [name, element.value]))));
