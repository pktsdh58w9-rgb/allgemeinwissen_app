// Kalorien-Widget für Scriptable (iOS)
// Liest Tageswerte aus GitHub und öffnet beim Antippen den Claude-Chat.

// ===== Einstellungen =====
const REPO = "pktsdh58w9-rgb/allgemeinwissen_app";
const BRANCH = "claude/vibrant-dirac-h4gj3y";
const CHAT_URL = "https://claude.ai/code/session_013s3XV3zhHuLV3e3vufHJNG";
// Optional: GitHub-Token (nur nötig, falls das Repo privat wird).
// Einmalig im Scriptable-Skript ausführen: Keychain.set("nutri_gh_token", "github_pat_...")
const TOKEN_KEY = "nutri_gh_token";

// ===== Farben =====
const C = {
  bg1: new Color("#16181d"),
  bg2: new Color("#22252d"),
  text: new Color("#f2f3f5"),
  sub: new Color("#9aa0aa"),
  track: new Color("#ffffff", 0.12),
  kcal: new Color("#ff9f0a"),
  over: new Color("#ff453a"),
  protein: new Color("#30d158"),
  carbs: new Color("#64d2ff"),
  fat: new Color("#ffd60a"),
};

// ===== Daten laden =====
async function fetchJSON(path) {
  const url = `https://api.github.com/repos/${REPO}/contents/${path}?ref=${encodeURIComponent(BRANCH)}&t=${Date.now()}`;
  const req = new Request(url);
  req.headers = { Accept: "application/vnd.github.raw" };
  if (Keychain.contains(TOKEN_KEY)) req.headers.Authorization = `Bearer ${Keychain.get(TOKEN_KEY)}`;
  req.timeoutInterval = 15;
  try {
    const data = await req.loadJSON();
    if (req.response.statusCode === 200) return data;
  } catch (e) {}
  return null;
}

function todayStr() {
  const df = new DateFormatter();
  df.dateFormat = "yyyy-MM-dd";
  return df.string(new Date());
}

const fm = FileManager.local();
const cachePath = fm.joinPath(fm.cacheDirectory(), "nutri_cache.json");

async function loadData() {
  const date = todayStr();
  const [goals, day] = await Promise.all([fetchJSON("nutrition/goals.json"), fetchJSON(`nutrition/days/${date}.json`)]);
  let cache = fm.fileExists(cachePath) ? JSON.parse(fm.readString(cachePath)) : {};
  const result = {
    date,
    goals: goals || cache.goals || { kcal: 2200, protein: 140, carbs: 230, fat: 75 },
    day: day || (cache.day && cache.day.date === date && !goals ? cache.day : null) || { date, entries: [], totals: {} },
    offline: !goals,
  };
  fm.writeString(cachePath, JSON.stringify(result));
  return result;
}

// ===== Zeichnen =====
function ring(progress, color, size = 110, width = 11) {
  const ctx = new DrawContext();
  ctx.size = new Size(size, size);
  ctx.opaque = false;
  ctx.respectScreenScale = true;
  const r = (size - width) / 2;
  const c = size / 2;
  const arc = (from, to, col) => {
    const p = new Path();
    const steps = Math.max(2, Math.ceil((to - from) * 120));
    for (let i = 0; i <= steps; i++) {
      const a = -Math.PI / 2 + 2 * Math.PI * (from + (to - from) * (i / steps));
      const pt = new Point(c + r * Math.cos(a), c + r * Math.sin(a));
      i === 0 ? p.move(pt) : p.addLine(pt);
    }
    ctx.addPath(p);
    ctx.setStrokeColor(col);
    ctx.setLineWidth(width);
    ctx.strokePath();
  };
  arc(0, 1, C.track);
  const prog = Math.min(progress, 1);
  if (prog > 0) arc(0, prog, progress > 1 ? C.over : color);
  return ctx.getImage();
}

function bar(progress, color, w = 120, h = 7) {
  const ctx = new DrawContext();
  ctx.size = new Size(w, h);
  ctx.opaque = false;
  ctx.respectScreenScale = true;
  const bg = new Path();
  bg.addRoundedRect(new Rect(0, 0, w, h), h / 2, h / 2);
  ctx.addPath(bg);
  ctx.setFillColor(C.track);
  ctx.fillPath();
  const pw = Math.max(0, Math.min(progress, 1)) * w;
  if (pw > 0) {
    const fg = new Path();
    fg.addRoundedRect(new Rect(0, 0, Math.max(pw, h), h), h / 2, h / 2);
    ctx.addPath(fg);
    ctx.setFillColor(progress > 1.05 ? C.over : color);
    ctx.fillPath();
  }
  return ctx.getImage();
}

const fmt = (n) => Math.round(n || 0).toLocaleString("de-DE");

function macroRow(stack, label, val, goal, color, barW) {
  const row = stack.addStack();
  row.layoutVertically();
  const top = row.addStack();
  const l = top.addText(label);
  l.font = Font.semiboldSystemFont(11);
  l.textColor = C.text;
  top.addSpacer();
  const v = top.addText(`${fmt(val)}/${fmt(goal)} g`);
  v.font = Font.mediumMonospacedSystemFont(10);
  v.textColor = C.sub;
  row.addSpacer(3);
  const img = row.addImage(bar(goal ? val / goal : 0, color, barW));
  img.imageSize = new Size(barW, 7);
}

// ===== Widget =====
async function build(family) {
  const { goals, day, offline } = await loadData();
  const t = day.totals || {};
  const kcal = t.kcal || 0;
  const left = (goals.kcal || 0) - kcal;

  const w = new ListWidget();
  const g = new LinearGradient();
  g.colors = [C.bg1, C.bg2];
  g.locations = [0, 1];
  w.backgroundGradient = g;
  w.url = CHAT_URL;
  w.refreshAfterDate = new Date(Date.now() + 15 * 60 * 1000);
  w.setPadding(14, 14, 14, 14);

  const ringBlock = (parent, size) => {
    const s = parent.addStack();
    s.size = new Size(size, size);
    s.backgroundImage = ring(goals.kcal ? kcal / goals.kcal : 0, C.kcal, size, size * 0.1);
    s.centerAlignContent();
    s.layoutVertically();
    s.addSpacer();
    const n = s.addStack();
    n.addSpacer();
    const num = n.addText(fmt(Math.abs(left)));
    num.font = Font.boldRoundedSystemFont(size * 0.22);
    num.textColor = left < 0 ? C.over : C.text;
    num.minimumScaleFactor = 0.6;
    n.addSpacer();
    const lbl = s.addStack();
    lbl.addSpacer();
    const lt = lbl.addText(left < 0 ? "kcal drüber" : "kcal übrig");
    lt.font = Font.mediumSystemFont(size * 0.09);
    lt.textColor = C.sub;
    lbl.addSpacer();
    s.addSpacer();
  };

  const header = (parent) => {
    const h = parent.addStack();
    h.centerAlignContent();
    const ico = h.addText("🍽 ");
    ico.font = Font.systemFont(11);
    const title = h.addText(`${fmt(kcal)} / ${fmt(goals.kcal)} kcal`);
    title.font = Font.boldSystemFont(12);
    title.textColor = C.kcal;
    h.addSpacer();
    if (offline) {
      const o = h.addText("offline");
      o.font = Font.systemFont(9);
      o.textColor = C.sub;
    }
  };

  if (family === "small") {
    const top = w.addStack();
    top.addSpacer();
    ringBlock(top, 92);
    top.addSpacer();
    w.addSpacer(8);
    const m = w.addStack();
    m.centerAlignContent();
    [["P", t.protein, goals.protein, C.protein], ["KH", t.carbs, goals.carbs, C.carbs], ["F", t.fat, goals.fat, C.fat]].forEach(([k, v, gl, col], i) => {
      if (i) m.addSpacer();
      const c = m.addStack();
      c.layoutVertically();
      const tx = c.addText(`${k} ${fmt(v)}`);
      tx.font = Font.semiboldSystemFont(10);
      tx.textColor = col;
      c.addSpacer(2);
      const im = c.addImage(bar(gl ? (v || 0) / gl : 0, col, 34, 5));
      im.imageSize = new Size(34, 5);
    });
    return w;
  }

  const main = w.addStack();
  main.centerAlignContent();
  ringBlock(main, 112);
  main.addSpacer(16);
  const right = main.addStack();
  right.layoutVertically();
  header(right);
  right.addSpacer(8);
  macroRow(right, "Protein", t.protein, goals.protein, C.protein, 150);
  right.addSpacer(6);
  macroRow(right, "Kohlenhydrate", t.carbs, goals.carbs, C.carbs, 150);
  right.addSpacer(6);
  macroRow(right, "Fett", t.fat, goals.fat, C.fat, 150);

  if (family === "large") {
    w.addSpacer(12);
    const extra = w.addStack();
    const ex = extra.addText(`Ballaststoffe ${fmt(t.fiber)}/${fmt(goals.fiber)} g   ·   Zucker ${fmt(t.sugar)}/${fmt(goals.sugar)} g`);
    ex.font = Font.mediumSystemFont(11);
    ex.textColor = C.sub;
    w.addSpacer(10);
    const lt = w.addText("Heute gegessen");
    lt.font = Font.boldSystemFont(13);
    lt.textColor = C.text;
    w.addSpacer(4);
    const entries = (day.entries || []).slice(-7).reverse();
    if (!entries.length) {
      const e = w.addText("Noch nichts eingetragen – tippen, um Claude zu schreiben.");
      e.font = Font.systemFont(11);
      e.textColor = C.sub;
    }
    entries.forEach((e) => {
      const r = w.addStack();
      r.spacing = 6;
      const tm = r.addText(e.time || "");
      tm.font = Font.mediumMonospacedSystemFont(11);
      tm.textColor = C.sub;
      const nm = r.addText(e.name);
      nm.font = Font.systemFont(11);
      nm.textColor = C.text;
      nm.lineLimit = 1;
      r.addSpacer();
      const kc = r.addText(`${fmt(e.kcal)} kcal`);
      kc.font = Font.mediumMonospacedSystemFont(11);
      kc.textColor = C.kcal;
      w.addSpacer(3);
    });
    w.addSpacer();
  }
  return w;
}

const family = config.widgetFamily || "medium";
const widget = await build(family);
if (config.runsInWidget) {
  Script.setWidget(widget);
} else {
  // In der App: Vorschau anzeigen
  if (family === "small") await widget.presentSmall();
  else if (family === "large") await widget.presentLarge();
  else await widget.presentMedium();
}
Script.complete();
