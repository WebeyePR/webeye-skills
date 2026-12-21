// Generic student UI daemon: holds one page in the student context and serves HTTP ops.
//   node uid.js [port=9336]
const { chromium } = require('./_pw');
const http = require('http');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PORT = parseInt(process.argv[2] || '9336', 10);
const CDP_URL = process.env.CDP_URL || ('http://127.0.0.1:' + (process.env.CDP_PORT || 9222));

(async () => {
  const b = await chromium.connectOverCDP(CDP_URL, { timeout: 120000 });
  let ctx = null;
  for (const c of b.contexts()) {
    if (c.pages().some((p) => (p.url() || '').includes('shell.cloud.google.com'))) { ctx = c; break; }
  }
  if (!ctx) ctx = b.contexts()[b.contexts().length - 1];
  let p = await ctx.newPage();
  p.setDefaultTimeout(15000);
  try { fs.mkdirSync('shots', { recursive: true }); } catch (e) {}
  console.log('UID_READY ctx pages=' + ctx.pages().length + ' port=' + PORT);

  const srv = http.createServer(async (req, res) => {
    let body = '';
    req.on('data', (d) => (body += d));
    req.on('end', async () => {
      let out;
      try {
        const j = body ? JSON.parse(body) : {};
        if (j.op === 'goto') { await p.goto(j.url, { waitUntil: 'domcontentloaded', timeout: j.timeout || 90000 }); await sleep(j.wait || 3000); out = 'OK ' + p.url(); }
        else if (j.op === 'eval') out = await p.evaluate(j.expr);
        else if (j.op === 'shot') { await p.screenshot({ path: j.path || 'shots/uid.png', fullPage: !!j.full }); out = 'shot'; }
        else if (j.op === 'click') { const el = p.locator(j.sel).nth(j.n || 0); await el.scrollIntoViewIfNeeded().catch(() => {}); await el.click({ timeout: j.timeout || 10000 }); await sleep(j.wait || 1000); out = 'clicked'; }
        else if (j.op === 'clicktext') { const loc = p.locator(j.sel || 'button, [role=button], a, ql-button, md-text-button').filter({ hasText: new RegExp(j.text) }).filter({ visible: true }).nth(j.n || 0); await loc.scrollIntoViewIfNeeded().catch(() => {}); await loc.click({ timeout: j.timeout || 10000 }); await sleep(j.wait || 1000); out = 'clicked text'; }
        else if (j.op === 'fill') { const el = p.locator(j.sel).nth(j.n || 0); await el.click(); await el.fill(j.text); await sleep(300); out = 'filled'; }
        else if (j.op === 'type') { await p.keyboard.type(j.text, { delay: j.delay || 20 }); await sleep(200); out = 'typed'; }
        else if (j.op === 'press') { await p.keyboard.press(j.key); await sleep(j.wait || 500); out = 'pressed'; }
        else if (j.op === 'clickxy') { await p.mouse.click(j.x, j.y); await sleep(j.wait || 1000); out = 'clicked xy'; }
        else if (j.op === 'urls') out = { url: p.url(), title: await p.title(), frames: p.frames().map((f) => f.url().slice(0, 120)) };
        else if (j.op === 'text') out = await p.evaluate(() => document.body.innerText);
        else if (j.op === 'newtab') { const np = await ctx.newPage(); np.setDefaultTimeout(15000); await np.goto(j.url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(j.wait || 4000); p = np; out = 'newtab ' + p.url().slice(0, 120); }
        else if (j.op === 'tabs') out = ctx.pages().map((x) => x.url().slice(0, 120));
        else if (j.op === 'wait') { await sleep(j.ms || 2000); out = 'waited'; }
        else if (j.op === 'back') { await p.goBack({ waitUntil: 'domcontentloaded' }); await sleep(j.wait || 2000); out = 'back ' + p.url(); }
        else if (j.op === 'quit') out = 'bye';
        else out = 'unknown op';
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: true, out }));
        if (j.op === 'quit') setTimeout(() => process.exit(0), 200);
      } catch (e) {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, err: String(e.message).slice(0, 400) }));
      }
    });
  });
  srv.listen(PORT, '127.0.0.1');
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
