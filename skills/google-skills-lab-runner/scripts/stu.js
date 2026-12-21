// Persistent student-session daemon.
//   node stu.js <email> <password> <projectId> [port=9333]
// Logs into a throwaway student account, opens Cloud Shell/Console, then serves
// HTTP control ops (eval/goto/click/type/press/clickxy/shot/urls/newtab/tabs/quit).
const { chromium } = require('./_pw');
const http = require('http');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const [email, pass, project, portArg] = process.argv.slice(2);
const PORT = parseInt(portArg || '9333', 10);
const CDP_URL = process.env.CDP_URL || ('http://127.0.0.1:' + (process.env.CDP_PORT || 9222));

(async () => {
  const b = await chromium.connectOverCDP(CDP_URL);
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  let p = await ctx.newPage();
  p.setDefaultTimeout(15000);
  const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
  try { fs.mkdirSync('shots', { recursive: true }); } catch (e) {}
  p.on('framenavigated', (f) => { if (f === p.mainFrame()) log('NAV', f.url().slice(0, 100)); });

  await p.goto('https://accounts.google.com/v3/signin/identifier?flowName=GlifWebSignIn&flowEntry=ServiceLogin&hl=en', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await sleep(2500);
  await p.locator('input#identifierId, input[name=identifier]').first().fill(email);
  await p.keyboard.press('Enter');
  await sleep(3500);
  const pw = p.locator('input[type=password]');
  await pw.first().waitFor({ timeout: 15000 });
  await pw.first().fill(pass);
  await p.keyboard.press('Enter');
  await sleep(4000);
  log('after pw:', p.url().slice(0, 80));

  // handle ToS / consent loops
  for (let i = 0; i < 8; i++) {
    if (/console\.cloud\.google\.com|myaccount\.google\.com|gemini|partner\.skills/.test(p.url())) break;
    if (/workspacetermsofservice|speedbump|consent|oauth/i.test(p.url())) {
      await p.evaluate(() => {
        const sc = document.scrollingElement || document.documentElement;
        sc.scrollTop = sc.scrollHeight;
        window.scrollTo(0, 99999);
        document.querySelectorAll('*').forEach((e) => {
          if (e.scrollHeight > e.clientHeight + 20 && e.clientHeight > 100) e.scrollTop = e.scrollHeight;
        });
      }).catch(() => {});
      await sleep(1200);
      const clicked = await p.evaluate(() => {
        const cands = [...document.querySelectorAll('button, input[type=submit], div[role=button], span[role=button]')].filter((e) => e.getBoundingClientRect().width > 0);
        for (const e of cands) {
          const t = (e.innerText || e.value || '').trim();
          if (/^(i understand|accept|continue|allow|confirm|agree|i agree|next|yes, i'm in|确认|同意|接受|继续|我了解)/i.test(t) && !e.disabled) {
            e.scrollIntoView({ block: 'center' });
            e.click();
            return t.slice(0, 40);
          }
        }
        return '';
      }).catch(() => '');
      log('consent click:', JSON.stringify(clicked));
      await sleep(3000);
      await p.evaluate(() => {
        const cb = [...document.querySelectorAll('input[type=checkbox], div[role=checkbox]')].filter((e) => e.getBoundingClientRect().width > 0);
        if (cb[0]) cb[0].click();
      }).catch(() => {});
      await sleep(500);
    } else {
      await sleep(2000);
    }
  }
  log('post-login url:', p.url().slice(0, 120));

  await p.goto('https://console.cloud.google.com/welcome', { waitUntil: 'domcontentloaded', timeout: 90000 }).catch((e) => log('goto err', e.message.slice(0, 80)));
  await sleep(7000);
  log('console url:', p.url().slice(0, 120));
  await p.screenshot({ path: 'shots/console0.png' }).catch(() => {});
  log('CONSOLE_TITLE', (await p.title().catch(() => '')).slice(0, 80));

  // welcome ToS wizard if present
  try {
    const tw = await p.evaluate(() => document.body.innerText.slice(0, 200));
    if (/Agree and continue|Country/i.test(tw)) {
      log('WELCOME_WIZARD');
      const sel = p.locator('cfc-select').first();
      if (await sel.count()) {
        await sel.click({ timeout: 4000 }).catch(() => {});
        await sleep(800);
        await p.locator('[role=option]:has-text("United States")').first().click({ timeout: 6000 }).catch((e) => log('opt err', e.message.slice(0, 50)));
        await sleep(1000);
      }
      const cb = p.locator('input[type=checkbox]').first();
      if (await cb.count()) await cb.click({ timeout: 4000 }).catch(() => {});
      const btn = p.locator('button:has-text("Agree and continue")').first();
      if (await btn.count()) await btn.click({ timeout: 5000 }).catch((e) => log('agree err', e.message.slice(0, 60)));
      await sleep(4000);
    }
  } catch (e) { log('wizard err', e.message.slice(0, 100)); }

  const srv = http.createServer(async (req, res) => {
    let body = '';
    req.on('data', (d) => (body += d));
    req.on('end', async () => {
      try {
        const j = body ? JSON.parse(body) : {};
        let out;
        if (j.op === 'eval') out = await p.evaluate(j.expr);
        else if (j.op === 'goto') { await p.goto(j.url, { waitUntil: 'domcontentloaded', timeout: j.timeout || 90000 }); await sleep(j.wait || 3000); out = 'OK ' + p.url(); }
        else if (j.op === 'shot') { await p.screenshot({ path: j.path || 'shots/stu.png', fullPage: !!j.full }); out = 'shot'; }
        else if (j.op === 'click') { const el = p.locator(j.sel).nth(j.n || 0); await el.scrollIntoViewIfNeeded().catch(() => {}); await el.click({ timeout: j.timeout || 10000 }); await sleep(j.wait || 1000); out = 'clicked'; }
        else if (j.op === 'clicktext') { const loc = p.locator(j.sel || 'button, [role=button], a, ql-button').filter({ hasText: new RegExp(j.text) }).filter({ visible: true }).nth(j.n || 0); await loc.scrollIntoViewIfNeeded().catch(() => {}); await loc.click({ timeout: j.timeout || 10000 }); await sleep(j.wait || 1000); out = 'clicked text'; }
        else if (j.op === 'fill') { const el = p.locator(j.sel).nth(j.n || 0); await el.click(); await el.fill(j.text); await sleep(300); out = 'filled'; }
        else if (j.op === 'type') { await p.keyboard.type(j.text, { delay: j.delay || 20 }); await sleep(200); out = 'typed'; }
        else if (j.op === 'press') { await p.keyboard.press(j.key); await sleep(j.wait || 500); out = 'pressed'; }
        else if (j.op === 'clickxy') { await p.mouse.click(j.x, j.y); await sleep(j.wait || 1000); out = 'clicked xy'; }
        else if (j.op === 'urls') { out = { url: p.url(), title: await p.title(), frames: p.frames().map((f) => f.url().slice(0, 100)) }; }
        else if (j.op === 'text') { out = await p.evaluate(() => document.body.innerText); }
        else if (j.op === 'newtab') { const np = await ctx.newPage(); np.setDefaultTimeout(15000); await np.goto(j.url, { waitUntil: 'domcontentloaded', timeout: 90000 }); await sleep(j.wait || 4000); p = np; out = 'newtab ' + p.url().slice(0, 100); }
        else if (j.op === 'tabs') { out = ctx.pages().map((x) => x.url().slice(0, 100)); }
        else if (j.op === 'quit') { out = 'bye'; }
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
  srv.listen(PORT, '127.0.0.1', () => log('DAEMON_READY port=' + PORT));
})().catch((e) => { console.log('FATAL', e.message.slice(0, 500)); process.exit(1); });
