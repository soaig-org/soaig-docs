// Runs the script of the dialog that suggests a star, taken from the built page, for a number of seconds.
// Usage: node tests/star.js PAGE < {"seconds": 60, "reading": "50", "answered": "shown", "hidden": true, ...}
const fs = require("node:fs");

const visit = JSON.parse(fs.readFileSync(0, "utf-8"));
const page = fs.readFileSync(process.argv[2], "utf-8");
const [, script] = page.match(/<dialog class="soaig-star.*?<\/dialog>\s*<script>(.*?)<\/script>/s);

const storage = (values) => ({ getItem: (key) => values[key] ?? null, setItem: (key, value) => (values[key] = String(value)) });
const session = { "soaig-reading": visit.reading };
const local = { "soaig-star": visit.answered };
let shown = 0;
let tick;
const environment = {
  document: {
    hidden: Boolean(visit.hidden),
    activeElement: { matches: () => Boolean(visit.typing) },
    getElementById: () => ({ querySelector: () => ({ addEventListener() {} }), showModal: () => shown++ }),
    querySelector: () => (visit.menu ? {} : null),
  },
  sessionStorage: storage(session),
  localStorage: storage(local),
  setInterval: (callback) => (tick = callback),
  clearInterval: () => (tick = undefined),
};

new Function(...Object.keys(environment), script)(...Object.values(environment));
for (let second = 0; second < visit.seconds; second++) tick?.();
console.log(JSON.stringify({ shown, reading: session["soaig-reading"], answered: local["soaig-star"] }));
