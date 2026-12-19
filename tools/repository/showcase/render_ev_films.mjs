// Render the two EV lift parking films frame by frame, so playback never depends on live speed.
//   node tools/repository/showcase/render_ev_films.mjs --out <dir> [--film arrival|basement]
//        [--fps 60] [--ratio 2] [--stills 1,5,9] [--clean]
// Needs: npm install in apps/sheet_catalog, the uv .venv, ffmpeg, and Chrome (or CHROME=<path>).
import { spawn, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const { values: arg } = parseArgs({
  options: {
    out: { type: "string" },
    film: { type: "string" },
    fps: { type: "string", default: "60" },
    ratio: { type: "string", default: "2" },
    stills: { type: "string" },
    clean: { type: "boolean", default: false },
  },
});
if (!arg.out) throw new Error("--out <dir> is required");
const root = resolve(dirname(fileURLToPath(import.meta.url)), "../../..");
const out = resolve(arg.out);
const fps = Number(arg.fps);
const films = {
  arrival: { name: "aiyo-ev-lift-ground", poster: 0.62 },
  basement: { name: "aiyo-ev-lift-b1", poster: 0.55 },
};
mkdirSync(out, { recursive: true });
const work = mkdtempSync(join(tmpdir(), "ev-films-"));
const port = 8700 + Math.floor(Math.random() * 200);
const children = [];
const start = (cmd, args) => {
  const child = spawn(cmd, args, { cwd: root, stdio: ["ignore", "ignore", "pipe"] });
  child.log = "";
  child.stderr.on("data", (d) => (child.log += d));
  children.push(child);
  return child;
};
async function until(fn, what, ms = 30000) {
  const end = Date.now() + ms;
  for (;;) {
    const value = await Promise.resolve().then(fn).catch(() => null);
    if (value) return value;
    if (Date.now() > end) throw new Error(`Timed out: ${what}\n${children.map((c) => c.log.slice(-1500)).join("\n")}`);
    await new Promise((r) => setTimeout(r, 150));
  }
}
const run = (args) => {
  const r = spawnSync("ffmpeg", ["-v", "error", "-y", ...args], { encoding: "utf8" });
  if (r.status !== 0) throw new Error(r.stderr);
};

try {
  start(join(root, ".venv/bin/aiyo-draw"), ["serve", "--port", String(port)]);
  const base = `http://127.0.0.1:${port}`;
  await until(() => fetch(`${base}/api/health`).then((r) => r.ok), "catalog server");
  const chrome = start(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", [
    "--headless=new", "--remote-debugging-port=0", `--user-data-dir=${join(work, "profile")}`,
    "--no-first-run", "--disable-background-networking", "--disable-component-update", "--hide-scrollbars", "--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist",
    "--window-size=1920,1080", "about:blank",
  ]);
  const debug = await until(() => chrome.log.match(/127\.0\.0\.1:(\d+)\/devtools/)?.[1], "Chrome");

  for (const [film, meta] of Object.entries(films)) {
    if (arg.film && arg.film !== film) continue;
    const tab = await fetch(`http://127.0.0.1:${debug}/json/new?about:blank`, { method: "PUT" }).then((r) => r.json());
    const ws = new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((r) => (ws.onopen = r));
    let id = 0;
    const waiting = new Map();
    const problems = [];
    ws.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (m.method === "Runtime.exceptionThrown") problems.push(m.params.exceptionDetails.exception?.description);
      if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") problems.push(m.params.args.map((a) => a.value).join(" "));
      if (!waiting.has(m.id)) return;
      const { ok, fail } = waiting.get(m.id);
      waiting.delete(m.id);
      m.error ? fail(new Error(m.error.message)) : ok(m.result);
    };
    const send = (method, params = {}) =>
      new Promise((ok, fail) => {
        waiting.set(++id, { ok, fail });
        ws.send(JSON.stringify({ id, method, params }));
      });
    const js = async (expression) => {
      const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || "page error");
      return r.result.value;
    };
    await send("Runtime.enable");
    await send("Page.enable");
    await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
    await send("Page.navigate", { url: `${base}/3d/film?film=${film}&manual&ratio=${arg.ratio}` });
    const duration = await until(() => {
      if (problems.length) return -1;
      return js("window.film?.duration");
    }, `${film} page`);
    if (problems.length) throw new Error(problems.join("\n"));
    if (arg.clean) await js("for (const id of ['caption', 'tag']) document.getElementById(id).style.display = 'none'");
    const shot = async (t, file) => {
      await js(`film.seek(${t})`);
      const { data } = await send("Page.captureScreenshot", { format: "jpeg", quality: 97 });
      writeFileSync(file, Buffer.from(data, "base64"));
    };
    console.log(film, `${duration.toFixed(2)} s`, JSON.stringify(await js("film.steps.map(s => [s.id, +s.start.toFixed(2)])")));

    if (arg.stills) {
      for (const t of arg.stills.split(",")) await shot(Number(t), join(out, `${film}_${t}.jpg`));
    } else {
      const frames = join(work, film);
      mkdirSync(frames);
      const total = Math.round(duration * fps);
      for (let i = 0; i < total; i++) await shot(i / fps, join(frames, `${String(i).padStart(5, "0")}.jpg`));
      const target = join(out, meta.name);
      run(["-framerate", String(fps), "-i", join(frames, "%05d.jpg"), "-c:v", "libx264", "-preset", "slow", "-crf", "21",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-an", `${target}.mp4`]);
      await shot(duration * meta.poster, join(work, "poster.jpg"));
      run(["-i", join(work, "poster.jpg"), "-vf", "scale=1280:-2:flags=lanczos", "-q:v", "3", `${target}.jpg`]);
      console.log("wrote", `${target}.mp4`, `${total} frames`);
    }
    if (problems.length) throw new Error(problems.join("\n"));
    ws.close();
  }
} finally {
  for (const c of children) c.kill();
  await new Promise((r) => setTimeout(r, 500));
  rmSync(work, { recursive: true, force: true, maxRetries: 5 });
}
