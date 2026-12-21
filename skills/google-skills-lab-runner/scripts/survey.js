// Fill and submit the course Survey page.
//   node survey.js [surveyUrl]
// If a page with "course_surveys" is already open it is reused; otherwise surveyUrl opens a new tab.
const { connect, allPages, findPage } = require('./cdp');
const fs = require('fs');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const b = await connect();
  const pages = await allPages(b);
  let p = findPage(pages, /course_surveys/);
  if (!p) {
    const url = process.argv[2];
    if (!url) { console.log('NO SURVEY PAGE (pass a surveyUrl or open it first)'); process.exit(0); }
    p = await b.contexts()[0].newPage();
    await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await sleep(4500);
  }

  // pick positive options for every radio group
  const r = await p.evaluate(() => {
    const groups = {};
    function w(root) {
      if (!root || !root.querySelectorAll) return;
      for (const e of root.querySelectorAll('input[type=radio]')) {
        const n = e.name || 'unnamed';
        if (!groups[n]) groups[n] = [];
        groups[n].push(e);
      }
      for (const e of root.querySelectorAll('*')) if (e.shadowRoot) w(e.shadowRoot);
    }
    w(document);
    const out = [];
    for (const k in groups) {
      const a = groups[k];
      // >=5 options: second-to-last reads as "very satisfied"-ish; otherwise last
      const pick = a.length >= 5 ? a[a.length - 2] : a[a.length - 1];
      pick.click();
      out.push(k + ': n=' + a.length + ' picked=' + (a.indexOf(pick) + 1));
    }
    return out;
  });
  console.log('RADIOS', JSON.stringify(r));
  await sleep(900);

  const s = await p.evaluate(() => {
    const out = [];
    function w(root) {
      if (!root || !root.querySelectorAll) return;
      for (const e of root.querySelectorAll('button, ql-button, input[type=submit], [role=button]')) {
        const t = (e.textContent || e.value || e.getAttribute('label') || '').trim();
        if (/^(submit|提交)$/i.test(t)) {
          try { e.scrollIntoView && e.scrollIntoView(); e.click(); out.push('clicked ' + e.tagName); } catch (err) { out.push('err ' + err.message); }
        }
      }
      for (const e of root.querySelectorAll('*')) if (e.shadowRoot) w(e.shadowRoot);
    }
    w(document);
    return out;
  });
  console.log('SUBMIT', JSON.stringify(s));
  await sleep(4500);

  console.log('URL', p.url());
  console.log('TXT', (await p.evaluate(() => document.body.innerText.slice(0, 700))).replace(/\s+/g, ' '));
  try {
    fs.mkdirSync('shots', { recursive: true });
    await p.screenshot({ path: 'shots/survey_done.png' });
  } catch (e) {}
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
