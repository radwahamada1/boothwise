// Drives Edge over the DevTools protocol: seeks the timeline frame by frame and saves PNGs.
import {spawn} from "node:child_process"; import fs from "node:fs";
const [,, edge, page, out, fps="30", dur="36", prof] = process.argv;
const ed = spawn(edge, ["--headless=new","--disable-gpu","--hide-scrollbars","--remote-debugging-port=9333",`--user-data-dir=${prof}`,"--window-size=1080,1080","about:blank"]);
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws; for (let i = 0; i < 50 && !ws; i++) { try { const l = await (await fetch("http://127.0.0.1:9333/json")).json(); const p = l.find(x => x.type === "page"); if (p) ws = p.webSocketDebuggerUrl } catch {} if (!ws) await sleep(200) }
const so = new WebSocket(ws); await new Promise(r => so.onopen = r);
let id = 0; const pend = {}; so.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d); delete pend[d.id] } };
const cmd = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; so.send(JSON.stringify({id: i, method, params})) });
await cmd("Emulation.setDeviceMetricsOverride", {width: 1080, height: 1080, deviceScaleFactor: 1, mobile: false});
await cmd("Page.navigate", {url: page + "#rec"}); await sleep(1500);
fs.mkdirSync(out, {recursive: true});
const cq = await cmd("Runtime.evaluate", {expression: "JSON.stringify(window.CUES||[])", returnByValue: true});
fs.writeFileSync(`${out}/cues.json`, cq.result.result.value);
const n = Math.round(+fps * +dur);
for (let f = 0; f <= n; f++) {
  await cmd("Runtime.evaluate", {expression: `render(${f / +fps})`});
  const r = await cmd("Page.captureScreenshot", {format: "png"});
  fs.writeFileSync(`${out}/f${String(f).padStart(5, "0")}.png`, Buffer.from(r.result.data, "base64"));
}
console.log("frames", n + 1); so.close(); ed.kill(); process.exit(0);
