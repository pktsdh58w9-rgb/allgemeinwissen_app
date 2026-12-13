// Kalorien-Widget – Loader: lädt immer die aktuelle Version von GitHub
const URL_ = "https://raw.githubusercontent.com/pktsdh58w9-rgb/allgemeinwissen_app/claude/vibrant-dirac-h4gj3y/nutrition/widget/KalorienWidget.js";
const fm = FileManager.local();
const p = fm.joinPath(fm.documentsDirectory(), "kalorien_widget_cache.js");
let code;
try {
  const r = new Request(URL_ + "?t=" + Date.now());
  code = await r.loadString();
  if (r.response.statusCode !== 200) throw new Error();
  fm.writeString(p, code);
} catch (e) {
  code = fm.fileExists(p) ? fm.readString(p) : null;
}
if (!code) throw new Error("Widget-Code konnte nicht geladen werden");
const AF = Object.getPrototypeOf(async function () {}).constructor;
await new AF(code)();
