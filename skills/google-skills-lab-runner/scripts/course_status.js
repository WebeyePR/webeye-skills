// Verify every activity (including locked ones) inside a course template.
//   node course_status.js <courseTemplateId> <pathId>
// Prints:  YES/no | [LOCKED] | title | href | prog=NN
const { connect, allPages } = require('./cdp');
const fs = require('fs');

(async () => {
  const [templateId, pathId] = process.argv.slice(2);
  if (!templateId || !pathId) {
    console.error('usage: node course_status.js <courseTemplateId> <pathId>');
    process.exit(1);
  }
  const url = 'https://partner.skills.google/paths/' + pathId + '/course_templates/' + templateId;

  const b = await connect();
  const pages = await allPages(b);
  let p = pages.find((x) => (x.url() || '').includes('partner.skills.google'));
  if (!p) p = await b.contexts()[0].newPage();

  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await p.waitForTimeout(4500);

  const r = await p.evaluate(() => {
    const m = document.querySelector('ql-contents-menu');
    const a = m && m.getAttribute('modules');
    if (!a) return { err: 'no menu', txt: document.body.innerText.slice(0, 500) };
    const j = JSON.parse(a);
    const out = [];
    function walk(o) {
      if (Array.isArray(o)) return o.forEach(walk);
      if (!o || typeof o !== 'object') return;
      if (o.title && o.href !== undefined && o.id !== undefined) {
        const lock = o.isLocked || o.disabled ? ' | LOCKED' : '';
        out.push((o.isComplete ? 'YES' : 'no ') + lock + ' | ' + String(o.title).slice(0, 60) + ' | ' + String(o.href || '').slice(0, 90) + ' | prog=' + o.progress);
      }
      for (const k in o) { if (o[k] && typeof o[k] === 'object' && k !== 'progress') walk(o[k]); }
    }
    walk(j);
    const t = document.body.innerText.replace(/\s+/g, ' ');
    return { out, head: t.slice(0, 400) };
  });

  console.log('URL', p.url());
  if (r.out) console.log(r.out.join('\n'));
  else console.log(JSON.stringify(r, null, 1));
  try {
    fs.mkdirSync('shots', { recursive: true });
    await p.screenshot({ path: 'shots/course_' + templateId + '.png' });
  } catch (e) {}
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
