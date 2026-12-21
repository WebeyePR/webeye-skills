// Verify every activity in a Google Skills path.
//   node path_status.js <pathId>
// Prints one line per activity:  YES/no | title | href | prog=NN
const { connect, allPages } = require('./cdp');

(async () => {
  const pathId = process.argv[2];
  if (!pathId) { console.error('usage: node path_status.js <pathId>'); process.exit(1); }
  const url = 'https://partner.skills.google/paths/' + pathId;

  const b = await connect();
  const pages = await allPages(b);
  let p = pages.find((x) => (x.url() || '').includes('partner.skills.google'));
  if (!p) p = await b.contexts()[0].newPage();

  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await p.waitForTimeout(5500);

  const r = await p.evaluate(() => {
    const m = document.querySelector('ql-contents-menu');
    const a = m && m.getAttribute('modules');
    if (!a) return { err: 'no menu', txt: document.body.innerText.slice(0, 300) };
    const j = JSON.parse(a);
    const out = [];
    function walk(o) {
      if (Array.isArray(o)) return o.forEach(walk);
      if (!o || typeof o !== 'object') return;
      if (o.title && o.href !== undefined && o.id !== undefined) {
        out.push((o.isComplete ? 'YES' : 'no ') + ' | ' + String(o.title).slice(0, 65) + ' | ' + String(o.href || '').slice(0, 75) + ' | prog=' + o.progress);
      }
      for (const k in o) { if (o[k] && typeof o[k] === 'object' && k !== 'progress') walk(o[k]); }
    }
    walk(j);
    const t = document.body.innerText.replace(/\s+/g, ' ');
    return { out, completed: /Completed|Certificate|100% complete/i.test(t.slice(0, 3000)), head: t.slice(0, 300) };
  });

  console.log('URL', p.url());
  if (r.out) {
    console.log('COUNT', r.out.length, 'YES', r.out.filter((x) => x.startsWith('YES')).length);
    console.log(r.out.join('\n'));
  } else {
    console.log(JSON.stringify(r, null, 1));
  }
  console.log('HEADER_COMPLETED=' + r.completed);
  try {
    const fs = require('fs');
    fs.mkdirSync('shots', { recursive: true });
    await p.screenshot({ path: 'shots/path_' + pathId + '.png' });
  } catch (e) {}
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
