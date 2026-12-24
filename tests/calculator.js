// Runs the script of the calculator, taken from the built page, on a form reduced to its values.
// Usage: node tests/calculator.js PAGE < {"values": {...}, "measures": [...]}, which prints the results
// With "invalid", the label of a field that the browser refuses, it prints the message
const fs = require("node:fs");

const { values, measures, invalid } = JSON.parse(fs.readFileSync(0, "utf-8"));
const page = fs.readFileSync(process.argv[2], "utf-8");
const [, published] = page.match(/id="sizing-measures">(.*?)<\/script>/s);
const [, script] = page.match(/id="sizing-measures">.*?<\/script>\s*<script>(.*?)<\/script>/s);

const elements = { gateways: {}, each: {}, rps: {}, busy: {}, load: {}, network: {} };
for (const [name, value] of Object.entries(values)) elements[name] = { value: String(value) };
const message = {};
const parts = { "input:invalid": { labels: [{ firstChild: { data: invalid } }] }, ".soaig-sizing__invalid strong": message };
const form = {
  elements,
  addEventListener() {},
  checkValidity: () => !invalid,
  querySelector: (selector) => parts[selector] ?? {},
  querySelectorAll: () => [],
};
const data = { textContent: measures ? JSON.stringify(measures) : published };
globalThis.document = {
  documentElement: { lang: "en" },
  getElementById: (id) => (id === "sizing" ? form : data),
};

new Function(script)();
if (invalid) elements.message = { value: message.textContent };
console.log(JSON.stringify(Object.fromEntries(Object.entries(elements).map(([name, element]) => [name, element.value]))));
