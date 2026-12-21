// List or click "Check my progress" checkpoints on an open lab page.
//   node lab_cp.js list [labId]
//   node lab_cp.js click <index> [labId]
// index = ordinal among ALL ql-button "Check my progress" (not just visible ones);
//         use the `i` returned by `list`.
const { connect, allPages, findPage } = require('./cdp');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const cmd = (process.argv[2] || 'list').toLowerCase();
  let labId = '';
  let idx = NaN;
  if (cmd === 'click') {
    idx = parseInt(process.argv[3], 10);
    labId = process.argv[4] || '';
  } else {
    labId = process.argv[3] || '';
  }

  const b = await connect();
  const pages = await allPages(b);
  const p = findPage(pages, labId ? new RegExp('labs/' + labId) : /\/labs\//);
  if (!p) {
    console.log('NO LAB PAGE');
    console.log('open tabs:\n' + pages.map((x) => (x.url() || '').slice(0, 100)).join('\n'));
    process.exit(0);
  }

  const btns = p.locator('ql-button').filter({ hasText: /Check my progress/i });
  const n = await btns.count();

  if (cmd === 'list') {
    const arr = [];
    for (let i = 0; i < n; i++) {
      const el = btns.nth(i);
      const vis = await el.isVisible().catch(() => false);
      const box = await el.boundingBox().catch(() => null);
      const txt = (await el.innerText().catch(() => '')).replace(/\s+/g, ' ').slice(0, 60);
      arr.push({ i, vis, txt, box: box ? { x: Math.round(box.x + box.width / 2), y: Math.round(box.y + box.height / 2) } : null });
    }
    console.log(JSON.stringify(arr, null, 1));
    const t = await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' '));
    console.log('SCORE', (t.match(/Score: \d+ \/ 100|\d+m left|\d+ minutes left|Assessment Completed!/g) || []).join(' ;; '));
    console.log('URL', p.url());
  } else if (cmd === 'click') {
    if (!Number.isFinite(idx) || idx < 0 || idx >= n) {
      console.log('BAD INDEX', idx, 'total', n);
      process.exit(0);
    }
    const el = btns.nth(idx);
    await el.scrollIntoViewIfNeeded();
    await sleep(800);
    const box = await el.boundingBox();
    console.log('box', JSON.stringify(box));
    if (!box) { console.log('no box'); process.exit(0); }
    await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    console.log('clicked');
    for (let k = 0; k < 10; k++) {
      await sleep(3000);
      const t = await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' '));
      if (/Assessment Completed!|Not quite|Try again/i.test(t)) {
        console.log('MSG', (t.match(/Assessment Completed!|Score: \d+ \/ 100|Not quite|Try again|Check my progress \d+ \/ \d+|Great work|Almost there/g) || []).join(' ;; '));
        break;
      }
    }
    const t = await p.evaluate(() => document.body.innerText.replace(/\s+/g, ' '));
    console.log('STATUS:', (t.match(/Score: \d+ \/ 100|\d+m left|Assessment Completed!/g) || []).slice(0, 10).join(' ;; '));
    try {
      fs.mkdirSync('shots', { recursive: true });
      await p.screenshot({ path: 'shots/lab_cp_' + idx + '.png' });
    } catch (e) {}
  } else {
    console.log('usage: node lab_cp.js list [labId] | node lab_cp.js click <idx> [labId]');
  }
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
