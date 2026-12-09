/* global PIXI, marked */
"use strict";

/* ============================================================
   BriefCase Chambers — cinematic 2D law office
   Events from the FastAPI WebSocket drive an animation queue:
   the UI is a choreographed playback layer over live agent data.
   ============================================================ */

const WS_URL = `ws://${location.host}/ws/analyze`;
const DEMO_URL = `/demo-cache`;
const ID_MAP = { legal_analyst: "legal", upload: null, pipeline: null };
const ORDER = ["clerk", "timeline", "contradiction", "legal", "brief"];

const CFG = {
  clerk:         { name: "Clerk",      emoji: "🧑‍💼", tool: "🔍", x: 260,  y: 430, zoom: 1.7 },
  timeline:      { name: "Timeline",   emoji: "🧑‍💻", tool: "🕐", x: 640,  y: 360, zoom: 1.6 },
  contradiction: { name: "Detective",  emoji: "🕵️",  tool: "🔎", x: 1000, y: 340, zoom: 2.2 },
  legal:         { name: "Legal",      emoji: "🧑‍⚖️", tool: "📚", x: 1340, y: 370, zoom: 1.6 },
  brief:         { name: "Brief",      emoji: "👨‍💼", tool: "✍️", x: 1580, y: 540, zoom: 1.5 },
};

const WIDE = { x: 880, y: 430, z: 0.58 };

/* ---------------- Pixi boot ---------------- */
const stageEl = document.getElementById("stage");
const app = new PIXI.Application({ resizeTo: stageEl, background: 0x14141f, antialias: true });
stageEl.appendChild(app.view);

const world = new PIXI.Container();
app.stage.addChild(world);

/* ---------------- Office scenery ---------------- */
(function buildOffice() {
  const g = new PIXI.Graphics();
  g.beginFill(0x1b1b2a).drawRect(-400, -200, 2600, 1100).endFill();      // floor
  g.beginFill(0x22223a).drawRect(-400, 620, 2600, 280).endFill();        // front rug
  g.lineStyle(2, 0x2a2a3d, 0.6);
  for (let y = -100; y < 900; y += 90) g.moveTo(-400, y).lineTo(2200, y); // floor boards
  g.beginFill(0x101018).drawRect(-400, -260, 2600, 90).endFill();        // back wall
  world.addChild(g);

  const sign = new PIXI.Text("⚖️  BRIEFCASE & CO. — CHAMBERS", { fill: 0xf59e0b, fontSize: 34, fontWeight: "bold" });
  sign.anchor.set(0.5); sign.position.set(880, -215); world.addChild(sign);

  for (const [e, x, y] of [["🪴", 60, 200], ["🪴", 1700, 220], ["🕰️", 1650, -210]]) {
    const d = new PIXI.Text(e, { fontSize: 54 }); d.anchor.set(0.5); d.position.set(x, y); world.addChild(d);
  }
})();

/* ---------------- Entities ---------------- */
const persons = {}, desks = {}, sceneActive = {}, allDocSprites = [];
let trayDocs = [];

function makeDesk(id) {
  const c = CFG[id];
  const cont = new PIXI.Container(); cont.position.set(c.x, c.y);

  const desk = new PIXI.Graphics();
  desk.beginFill(0x6b4a2f).drawRoundedRect(-95, 34, 190, 26, 6).endFill();   // top
  desk.beginFill(0x523724).drawRect(-85, 60, 14, 46).drawRect(71, 60, 14, 46).endFill();
  cont.addChild(desk);

  const plate = new PIXI.Graphics();
  plate.beginFill(0x14141f).drawRoundedRect(-70, 66, 140, 22, 5).endFill();
  plate.lineStyle(1, 0xf59e0b, 0.6).drawRoundedRect(-70, 66, 140, 22, 5);
  cont.addChild(plate);

  const label = new PIXI.Text(c.name.toUpperCase(), { fill: 0xf59e0b, fontSize: 13, fontWeight: "bold" });
  label.anchor.set(0.5); label.position.set(0, 77); cont.addChild(label);

  const tool = new PIXI.Text(c.tool, { fontSize: 34 });
  tool.anchor.set(0.5); tool.position.set(0, -54); tool.visible = false; cont.addChild(tool);

  world.addChild(cont);
  desks[id] = { cont, tool, pile: [] };
}

function makePerson(id) {
  const c = CFG[id];
  const root = new PIXI.Container(); root.position.set(c.x, c.y - 18);

  const shadow = new PIXI.Graphics();
  shadow.beginFill(0x000000, 0.35).drawEllipse(0, 46, 34, 10).endFill();
  root.addChild(shadow);

  const body = new PIXI.Container(); root.addChild(body);
  const emoji = new PIXI.Text(c.emoji, { fontSize: 66 });
  emoji.anchor.set(0.5); body.addChild(emoji);

  const badge = new PIXI.Text("⏸️", { fontSize: 22 });
  badge.anchor.set(0.5); badge.position.set(30, -34); root.addChild(badge);

  world.addChild(root);
  persons[id] = { root, body, badge, walking: false, home: { x: c.x, y: c.y - 18 } };
}

ORDER.forEach(id => { makeDesk(id); makePerson(id); });

/* incoming tray */
(function makeTray() {
  const g = new PIXI.Graphics();
  g.beginFill(0x3d3d54).drawRoundedRect(-20, -14, 150, 60, 8).endFill();
  g.position.set(40, 560); world.addChild(g);
  const t = new PIXI.Text("INCOMING", { fill: 0x9ca3af, fontSize: 12 });
  t.position.set(10, 60); g.addChild(t);
})();

/* ---------------- Camera (the cinematographer) ---------------- */
const cam = { x: WIDE.x, y: WIDE.y, z: WIDE.z, tx: WIDE.x, ty: WIDE.y, tz: WIDE.z, rot: 0, trot: 0, speed: 0.07 };

function camTo(x, y, z, speed = 0.07) { cam.tx = x; cam.ty = y; cam.tz = z; cam.speed = speed; }
function dutch(on) { cam.trot = on ? 0.025 : 0; }

app.ticker.add(() => {
  const s = cam.speed;
  cam.x += (cam.tx - cam.x) * s; cam.y += (cam.ty - cam.y) * s; cam.z += (cam.tz - cam.z) * s;
  cam.rot += (cam.trot - cam.rot) * 0.06;
  world.pivot.set(cam.x, cam.y);
  world.position.set(app.screen.width / 2, app.screen.height / 2);
  world.scale.set(cam.z);
  world.rotation = cam.rot;

  // walking bob
  const t = app.ticker.lastTime / 1000;
  for (const id in persons) {
    const p = persons[id];
    if (p.walking) { p.body.y = Math.sin(t * 12) * 5; p.body.rotation = Math.sin(t * 10) * 0.07; }
  }
});

/* letterbox */
const cinema = on => document.body.classList.toggle("cinema", on);
const tickerEl = document.getElementById("ticker");
const say = msg => (tickerEl.textContent = msg);

/* ---------------- Tween helpers ---------------- */
const easeInOut = p => (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2);
const easeIn = p => p * p;
const easeOutBack = p => 1 + 2.7 * Math.pow(p - 1, 3) + 1.7 * Math.pow(p - 1, 2);
const wait = ms => new Promise(r => setTimeout(r, ms));

function tween(obj, props, ms, ease = easeInOut) {
  return new Promise(resolve => {
    const from = {};
    for (const k in props) from[k] = k === "rot" ? obj.rotation : k === "sc" ? obj.scale.x : obj[k];
    let t = 0;
    const step = () => {
      t += app.ticker.deltaMS;
      const p = Math.min(1, t / ms), e = ease(p);
      for (const k in props) {
        const v = from[k] + (props[k] - from[k]) * e;
        if (k === "rot") obj.rotation = v;
        else if (k === "sc") obj.scale.set(v);
        else obj[k] = v;
      }
      if (p >= 1) { app.ticker.remove(step); resolve(); }
    };
    app.ticker.add(step);
  });
}

function makeDoc(size = 30) {
  const d = new PIXI.Text("📄", { fontSize: size });
  d.anchor.set(0.5); world.addChild(d); allDocSprites.push(d);
  return d;
}

function pop(emojiChar, x, y, size = 34, ms = 900) {
  const s = new PIXI.Text(emojiChar, { fontSize: size });
  s.anchor.set(0.5); s.position.set(x, y); s.scale.set(0); world.addChild(s);
  tween(s, { sc: 1 }, 250, easeOutBack).then(() =>
    tween(s, { alpha: 0 }, 300).then(() => s.destroy()));
}

/* ---------------- Movement ---------------- */
async function walkTo(id, x, y) {
  const p = persons[id];
  p.walking = true;
  await tween(p.root, { x, y }, Math.hypot(x - p.root.x, y - p.root.y) * 4.2);
  p.walking = false; p.body.y = 0; p.body.rotation = 0;
}

/* Baton handoff: stand → carry pile → deliver → return */
async function handoff(fromId, toId) {
  const from = persons[fromId], to = desks[toId];
  const cTo = CFG[toId];
  say(`🤝 ${CFG[fromId].name} hands the file to ${cTo.name}...`);
  cinema(true);
  camTo((from.root.x + cTo.x) / 2, (from.root.y + cTo.y) / 2, 1.35, 0.09);

  const carry = makeDoc(30);
  carry.position.set(from.root.x + 24, from.root.y - 10);

  await walkTo(fromId, cTo.x - 130, cTo.y + 10);
  await tween(carry, { x: cTo.x - 40, y: cTo.y + 20 }, 400);
  to.pile.push(carry);
  pop("✅", cTo.x, cTo.y - 40);
  await walkTo(fromId, from.home.x, from.home.y);
  cinema(false);
}

/* ---------------- Agent scenes (loop until done event) ---------------- */
async function clerkScene() {
  const d = desks.clerk, c = CFG.clerk;
  while (sceneActive.clerk) {
    let doc = trayDocs.shift() || d.pile[d.pile.length - 1];
    if (!doc) { await wait(400); continue; }
    await tween(doc, { x: c.x, y: c.y + 10, rot: (Math.random() - 0.5) * 0.4 }, 450);
    d.pile.push(doc);
    d.tool.visible = true;
    await tween(d.tool, { x: -30 }, 500); await tween(d.tool, { x: 30 }, 500);
    pop("✅", c.x + 40, c.y - 20, 26, 500);
  }
  d.tool.visible = false;
}

async function timelineScene() {
  const d = desks.timeline, c = CFG.timeline;
  d.tool.visible = true; d.tool.position.set(0, -54);
  const spin = app.ticker.add(() => (d.tool.rotation += 0.05));
  while (sceneActive.timeline) {
    if (d.pile.length) {
      await Promise.all(d.pile.map((doc, i) =>
        tween(doc, { x: c.x - 70 + i * 45, y: c.y + 14, rot: 0 }, 600)));
    }
    await wait(1100);
  }
  app.ticker.remove(spin); d.tool.visible = false; d.tool.rotation = 0;
}

async function contradictionScene() {
  const d = desks.contradiction, c = CFG.contradiction;
  d.tool.visible = true; dutch(true);
  while (sceneActive.contradiction) {
    // page flip
    const doc = d.pile[0] || (() => { const x = makeDoc(34); x.position.set(c.x, c.y + 12); d.pile.push(x); return x; })();
    await tween(doc.scale, { x: 0.05 }, 200); await tween(doc.scale, { x: 1 }, 200);
    if (Math.random() < 0.55) pop("⚠️", c.x + (Math.random() * 70 - 35), c.y - 30 + Math.random() * 30, 30, 1100);
    await wait(300);
  }
  d.tool.visible = false; dutch(false);
}

async function legalScene() {
  const d = desks.legal, c = CFG.legal;
  d.tool.visible = false;
  const books = ["📚", "📕", "📖"].map((e, i) => {
    const b = new PIXI.Text(e, { fontSize: 40 }); b.anchor.set(0.5);
    b.position.set(c.x - 70 + i * 4, c.y + 6 - i * 14); world.addChild(b); return b;
  });
  while (sceneActive.legal) {
    camTo(c.x - 70, c.y - 10, 2.0, 0.22); await wait(1000);          // cut: the law books
    if (!sceneActive.legal) break;
    camTo(c.x + 40, c.y + 10, 2.0, 0.22); await wait(1000);          // cut: the case file
  }
  books.forEach(b => b.destroy());
}

async function briefScene() {
  const d = desks.brief, c = CFG.brief;
  d.tool.visible = true; d.tool.position.set(28, 0);
  let lines = [];
  while (sceneActive.brief) {
    if (lines.length >= 7) { lines.forEach(l => l.destroy()); lines = []; await wait(300); continue; }
    const l = new PIXI.Graphics();
    l.beginFill(0xd1d5db).drawRect(0, 0, 70, 4).endFill();
    l.position.set(c.x - 35, c.y + 2 + lines.length * 8); l.scale.x = 0;
    world.addChild(l); lines.push(l);
    await tween(l.scale, { x: 1 }, 320);
    d.tool.rotation = Math.random() * 0.3 - 0.15;
  }
  lines.forEach(l => l.destroy()); d.tool.visible = false;
}

const SCENES = { clerk: clerkScene, timeline: timelineScene, contradiction: contradictionScene, legal: legalScene, brief: briefScene };
function startScene(id) { if (sceneActive[id]) return; sceneActive[id] = true; SCENES[id](); }
function stopScene(id) { sceneActive[id] = false; }

/* ---------------- Camera director (cinematic cuts) ---------------- */
let finaleMode = false;
setInterval(() => {
  if (finaleMode) return;
  const active = ORDER.filter(id => sceneActive[id]);
  if (active.length === 0) return;
  if (active.length === 1) {
    const c = CFG[active[0]];
    if (active[0] !== "legal") camTo(c.x, c.y - 20, c.zoom, 0.06);   // legal scene cuts itself
    if (active[0] === "contradiction") cinema(true);
  } else {
    // two agents working → whip-cut between them
    const pick = active[Math.floor(Date.now() / 3500) % active.length];
    const c = CFG[pick];
    camTo(c.x, c.y - 20, c.zoom * 0.9, 0.2);
    cinema(true);
  }
}, 700);

/* ---------------- THE FINALE: paper thrown at the screen ---------------- */
async function finale(result) {
  finaleMode = true; cinema(true);
  const c = CFG.brief, p = persons.brief;
  say("📋 Brief Writer completes the report...");

  camTo(c.x, c.y + 60, 1.15, 0.06);
  await walkTo("brief", c.x, c.y + 220);                 // walk TOWARD the camera
  await tween(p.root.scale, { x: 1.9, y: 1.9 }, 900);    // looming close-up
  await wait(400);

  say("🎬 THE REPORT:");
  const paper = makeDoc(60);
  paper.position.set(p.root.x, p.root.y - 40);

  whoosh();
  await tween(paper, { sc: 14, rot: Math.PI * 2, y: cam.y - 30 }, 750, easeIn); // THROW
  const flash = document.getElementById("flash");
  flash.style.opacity = 1;
  setTimeout(() => (flash.style.opacity = 0), 180);
  paper.destroy();
  p.root.scale.set(1);

  showReport(result);
}

function whoosh() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const buf = ctx.createBuffer(1, ctx.sampleRate * 0.35, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / data.length);
    const src = ctx.createBufferSource(); src.buffer = buf;
    const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = 900;
    src.connect(f).connect(ctx.destination); src.start();
  } catch (e) { /* audio optional */ }
}

/* ---------------- Report ---------------- */
function showReport(r) {
  document.getElementById("repMetrics").innerHTML = `
    <div class="metric"><b>${(r.documents_summary || []).length}</b>Documents</div>
    <div class="metric"><b>${(r.timeline || []).length}</b>Timeline Events</div>
    <div class="metric"><b>${(r.contradictions || []).length}</b>Contradictions</div>
    <div class="metric"><b>${((r.brief || "").length / 1000).toFixed(1)}k</b>Brief Chars</div>`;
  document.getElementById("repContra").innerHTML = (r.contradictions || []).map(c => `
    <div class="contra ${(c.severity || "").toLowerCase()}">
      <b>${c.severity === "High" ? "🔴" : c.severity === "Medium" ? "🟠" : "🔵"} ${c.title || ""}</b>
      <div>${c.detail || ""}</div>
      <div class="src">📄 ${c.source_1_doc || ""}: "${(c.source_1_quote || "").slice(0, 120)}"</div>
      <div class="src">📄 ${c.source_2_doc || ""}: "${(c.source_2_quote || "").slice(0, 120)}"</div>
    </div>`).join("") || "<i>No contradictions found.</i>";
  document.getElementById("repBrief").innerHTML = marked.parse(r.brief || "*No brief generated.*");
  document.getElementById("report").classList.add("show");
}
document.getElementById("closeRep").onclick = () => {
  document.getElementById("report").classList.remove("show");
  cinema(false); finaleMode = false; camTo(WIDE.x, WIDE.y, WIDE.z, 0.05);
};

/* ---------------- Event queue (serializes the drama) ---------------- */
let chain = Promise.resolve();
const enqueue = fn => (chain = chain.then(fn).catch(console.error));

function setBadge(id, state) {
  persons[id].badge.text = { waiting: "⏸️", working: "🔄", done: "✅", failed: "❌" }[state] || "⏸️";
}

function handleStatus(ev) {
  const rawId = ev.agent, id = ID_MAP[rawId] !== undefined ? ID_MAP[rawId] : rawId;

  if (rawId === "upload") {
    if (ev.state === "working") { say("📥 Case files arriving at the office..."); camTo(WIDE.x, WIDE.y, WIDE.z); }
    return;
  }
  if (rawId === "pipeline") {
    if (ev.state === "complete") enqueue(() => finale(ev.result));
    if (ev.state === "failed") say("❌ Pipeline failed: " + (ev.error || ""));
    return;
  }
  if (!persons[id]) return;

  if (ev.state === "working") {
    setBadge(id, "working"); startScene(id);
    say(`🔄 ${CFG[id].name} is working...`);
  }
  if (ev.state === "done") {
    setBadge(id, "done");
    say(`✅ ${CFG[id].name} — done (${ev.elapsed_seconds || "?"}s) — ${ev.detail || ""}`);
    enqueue(async () => { stopScene(id); await wait(400); });
    const next = ORDER[ORDER.indexOf(id) + 1];
    if (next) enqueue(() => handoff(id, next));
  }
  if (ev.state === "failed") { setBadge(id, "failed"); enqueue(async () => stopScene(id)); }
}

/* ---------------- Input / WebSocket ---------------- */
const fileInput = document.getElementById("fileInput");
const startBtn = document.getElementById("startBtn");
let running = false;

fileInput.onchange = () => {
  document.getElementById("fileCount").textContent = `${fileInput.files.length} file(s)`;
  startBtn.disabled = !fileInput.files.length || running;
};

function spawnTrayDocs(n) {
  trayDocs.forEach(d => d.destroy()); trayDocs = [];
  for (let i = 0; i < n; i++) {
    const d = makeDoc(30);
    d.position.set(55 + i * 22, 575 - i * 3);
    trayDocs.push(d);
  }
}

startBtn.onclick = async () => {
  if (running) return;
  running = true; startBtn.disabled = true;
  const files = [...fileInput.files];
  const payload = [];
  for (const f of files) {
    const b64 = await new Promise(res => {
      const r = new FileReader();
      r.onload = () => res(r.result.split(",")[1]);
      r.readAsDataURL(f);
    });
    payload.push({ filename: f.name, content_base64: b64 });
  }
  spawnTrayDocs(files.length);
  say("🔌 Connecting to BriefCase AI backend...");

  try {
    const ws = new WebSocket(WS_URL);
    ws.onopen = () => ws.send(JSON.stringify({ title: document.getElementById("caseTitle").value, files: payload }));
    ws.onmessage = m => handleStatus(JSON.parse(m.data));
    ws.onerror = () => say("❌ Backend unreachable — is uvicorn running? Try 🎬 Demo Mode.");
    ws.onclose = () => { running = false; startBtn.disabled = false; };
  } catch (e) {
    say("❌ Connection failed — try 🎬 Demo Mode.");
    running = false; startBtn.disabled = false;
  }
};

/* ---------------- Demo Mode (offline, uses cached result) ---------------- */
document.getElementById("demoBtn").onclick = async () => {
  if (running) return;
  running = true; startBtn.disabled = true;
  const data = await fetch(DEMO_URL).then(r => r.json()).catch(() => null);
  if (!data || data.error) {
    say("⚠️ No demo cache — run one real analysis first, then Demo Mode works offline.");
    running = false; startBtn.disabled = false; return;
  }
  spawnTrayDocs((data.documents_summary || []).length || 5);
  const E = (agent, state, extra = {}) => handleStatus({ agent, state, elapsed_seconds: (2 + Math.random() * 3).toFixed(1), ...extra });
  (async () => {
    E("upload", "working"); await wait(1500); E("upload", "done");
    E("clerk", "working"); await wait(9000); E("clerk", "done");
    await wait(2500);
    E("timeline", "working"); await wait(1500); E("contradiction", "working");
    await wait(5000); E("timeline", "done");
    await wait(4000); E("contradiction", "done");
    await wait(2500);
    E("legal_analyst", "working"); await wait(6000); E("legal_analyst", "done");
    await wait(2500);
    E("brief", "working"); await wait(6000); E("brief", "done");
    await wait(2000);
    E("pipeline", "complete", { result: data });
    running = false; startBtn.disabled = false;
  })();
};

/* ---------------- Reset ---------------- */
document.getElementById("resetBtn").onclick = () => {
  ORDER.forEach(id => { stopScene(id); setBadge(id, "waiting"); desks[id].pile = []; });
  allDocSprites.forEach(d => d.destroy()); allDocSprites.length = 0; trayDocs = [];
  document.getElementById("report").classList.remove("show");
  cinema(false); finaleMode = false; dutch(false);
  camTo(WIDE.x, WIDE.y, WIDE.z, 0.05);
  say("Ready. Upload documents or press 🎬 Demo Mode.");
};

/* opening shot */
camTo(WIDE.x, WIDE.y, WIDE.z);