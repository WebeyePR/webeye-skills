// End Lab -> 5-star rating -> submit -> confirm "Are you sure?".
//   node lab_end.js [labId]
const { connect, allPages, findPage } = require('./cdp');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const labId = process.argv[2] || '';
  const b = await connect();
  const pages = await allPages(b);
  const p = findPage(pages, labId ? new RegExp('labs/' + labId) : /\/labs\//);
  if (!p) { console.log('NO LAB PAGE'); process.exit(0); }

  // 1. click "End Lab" (recursive shadow DOM)
  const r = await p.evaluate(() => {
    const res = [];
    function w(root) {
      root.querySelectorAll('*').forEach((e) => {
        const t = (e.innerText || e.textContent || '').trim();
        if (/^End Lab$/i.test(t) && (e.tagName === 'MD-TEXT-BUTTON' || e.tagName === 'QL-BUTTON')) {
          try { e.click(); res.push('clicked ' + e.tagName); } catch (err) { res.push('err ' + err.message); }
        }
        if (e.shadowRoot) w(e.shadowRoot);
      });
    }
    w(document);
    return res;
  });
  console.log('END_CLICK', JSON.stringify(r));
  await sleep(4000);

  // 2. rate 5 stars via the rateit slider
  const range = await p.evaluate(() => {
    const e = document.querySelector('#lab-review-rateit .rateit-range');
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return { x: r.x, y: r.y, w: r.width, h: r.height };
  });
  console.log('RANGE', JSON.stringify(range));
  if (range && range.w > 0) {
    await p.mouse.click(range.x + range.w - 6, range.y + range.h / 2);
    await sleep(700);
  }
  const state = await p.evaluate(() => {
    const rt = document.querySelector('#lab-review-rateit');
    const sb = document.querySelector('ql-button#submit');
    return { rating: rt ? rt.getAttribute('aria-valuenow') : null, submitDisabled: sb ? sb.hasAttribute('disabled') : null };
  });
  console.log('RATE_STATE', JSON.stringify(state));

  // 3. submit review (coordinate click is reliable; DOM click as fallback)
  const sb = await p.evaluate(() => {
    const e = document.querySelector('ql-button#submit');
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2, w: r.width, h: r.height };
  });
  console.log('SUBMIT_BOX', JSON.stringify(sb));
  if (sb && sb.w > 0) await p.mouse.click(sb.x, sb.y);
  else await p.evaluate(() => { const e = document.querySelector('ql-button#submit'); if (e) e.click(); });
  await sleep(4000);

  // 4. handle "Are you sure?" confirmation dialog
  for (let k = 0; k < 4; k++) {
    const sure = await p.evaluate(() => {
      const d = document.querySelector('ql-dialog#js-lab-are-you-sure-dialog');
      const dl = d && d.shadowRoot && d.shadowRoot.querySelector('dialog');
      const btn = document.querySelector('ql-button#js-are-you-sure-button');
      const bb = btn ? btn.getBoundingClientRect() : null;
      return {
        open: dl ? dl.hasAttribute('open') : false,
        btn: bb && bb.width > 0 ? { x: Math.round(bb.x + bb.width / 2), y: Math.round(bb.y + bb.height / 2) } : null,
      };
    });
    console.log('SURE', k, JSON.stringify(sure));
    if (sure.open) {
      if (sure.btn) {
        await p.mouse.click(sure.btn.x, sure.btn.y);
      } else {
        const res = await p.evaluate(() => {
          const btn = document.querySelector('ql-button#js-are-you-sure-button');
          if (btn) { btn.click(); return 'dom-click #js-are-you-sure-button'; }
          const d = document.querySelector('ql-dialog#js-lab-are-you-sure-dialog');
          if (d && d.shadowRoot) {
            const bs = [...d.shadowRoot.querySelectorAll('button, ql-button, md-text-button')];
            const t = bs.find((e) => /^(End Lab|Yes|Confirm|OK|Continue|Submit|结束实验)$/i.test((e.textContent || '').trim()));
            if (t) { t.click(); return 'dom-click dialog ' + (t.textContent || '').trim(); }
          }
          return 'no confirm button';
        });
        console.log('SURE_CLICK', res);
      }
      await sleep(4000);
      break;
    }
    await sleep(2000);
  }

  console.log('URL', p.url());
  console.log('TXT', await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').slice(0, 500)));
  try {
    fs.mkdirSync('shots', { recursive: true });
    await p.screenshot({ path: 'shots/lab_end.png' });
  } catch (e) {}
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
