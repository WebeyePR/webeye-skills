// OAuth consent / popup page holder daemon.
//   node auth.js [port=9337]
const { chromium } = require('./_pw');
const http = require('http');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PORT = parseInt(process.argv[2] || '9337', 10);
const CDP_URL = process.env.CDP_URL || ('http://127.0.0.1:' + (process.env.CDP_PORT || 9222));

(async () => {
  const b = await chromium.connectOverCDP(CDP_URL, { timeout: 120000 });
  let p = null;
  const matcher = /accounts\.google\.com|oauth\/authorize|oauth|consent|signin/i;
  for (const c of b.contexts()) for (const x of c.pages()) {
    const u = x.url() || '';
    if (matcher.test(u) && !/console\.cloud\.google\.com|shell\.cloud\.google\.com/.test(u)) { p = x; }
  }
  if (!p) {
    for (const c of b.contexts()) for (const x of c.pages()) if (/accountchooser|oauth|signin/i.test(x.url() || '')) p = x;
  }
  console.log('AUTH_READY', p ? p.url().slice(0, 140) : 'none', 'port=' + PORT);

  const srv = http.createServer(async (req, res) => {
    let body = '';
    req.on('data', (d) => (body += d));
    req.on('end', async () => {
      let out;
      try {
        const j = body ? JSON.parse(body) : {};
        if (j.op === 'url') out = p ? p.url() : 'none';
        else if (j.op === 'eval') out = await p.evaluate(j.expr);
        else if (j.op === 'text') out = await p.evaluate(() => document.body.innerText);
        else if (j.op === 'goto') { await p.goto(j.url, { waitUntil: 'domcontentloaded', timeout: 60000 }); await sleep(j.wait || 2000); out = 'OK ' + p.url(); }
        else if (j.op === 'clickxy') { await p.mouse.click(j.x, j.y); await sleep(j.wait || 1200); out = 'clicked'; }
        else if (j.op === 'click') { const el = p.locator(j.sel).nth(j.n || 0); await el.click({ timeout: 10000 }); await sleep(j.wait || 1200); out = 'clicked'; }
        else if (j.op === 'fill') { const el = p.locator(j.sel).nth(j.n || 0); await el.fill(j.text); await sleep(300); out = 'filled'; }
        else if (j.op === 'press') { await p.keyboard.press(j.key); await sleep(j.wait || 800); out = 'pressed'; }
        else if (j.op === 'shot') { await p.screenshot({ path: j.path || 'shots/auth.png' }); out = 'shot'; }
        else if (j.op === 'wait') { await sleep(j.ms || 2000); out = 'waited'; }
        else if (j.op === 'tabs') { const a = []; for (const c of b.contexts()) for (const x of c.pages()) a.push(x.url().slice(0, 140)); out = a; }
        else if (j.op === 'quit') out = 'bye';
        else out = 'unknown';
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
