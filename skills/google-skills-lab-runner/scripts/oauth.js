// Click Authorize / Allow on an OAuth consent page (3LO flow).
//   node oauth.js [urlHint]
// Reuses an already-open consent page (matched by urlHint, else oauth/authorize|consent|accounts.google.com).
const { connect, allPages } = require('./cdp');

(async () => {
  const hint = process.argv[2] || '';
  const b = await connect();
  const pages = await allPages(b);
  const hintRe = hint ? new RegExp(hint, 'i') : /oauth\/authorize|consent|accounts\.google\.com/i;
  let p = pages.find((x) => hintRe.test(x.url() || '') && !/console\.cloud\.google\.com|shell\.cloud\.google\.com/.test(x.url() || ''));
  if (!p) p = pages.find((x) => /oauth\/authorize|consent/i.test(x.url() || ''));
  if (!p) {
    console.log('NO OAUTH PAGE');
    console.log(pages.map((x) => (x.url() || '').slice(0, 110)).join('\n'));
    process.exit(0);
  }

  console.log('AUTH_URL', p.url().slice(0, 160));
  console.log('TXT', await p.evaluate(() => (document.body ? document.body.innerText.slice(0, 1000) : 'NOBODY')).then((t) => t.replace(/\n/g, ' | ')));

  const btns = await p.evaluate(() =>
    [...document.querySelectorAll('button, input[type=submit], a, [role=button]')]
      .map((e) => ({ t: (e.textContent || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 60), tag: e.tagName }))
      .filter((x) => x.t)
  );
  console.log('BTNS', JSON.stringify(btns).slice(0, 1200));

  const clicked = await p.evaluate(() => {
    const els = [...document.querySelectorAll('button, input[type=submit], a, [role=button]')];
    for (const e of els) {
      const t = (e.textContent || e.value || '').trim();
      if (/^(authorize|allow|approve|confirm|同意|授权)$/i.test(t)) {
        e.scrollIntoView({ block: 'center' });
        e.click();
        return t.slice(0, 50);
      }
    }
    return '';
  });
  console.log('CLICKED', clicked);
  await p.waitForTimeout(8000);
  console.log('AFTER_URL', p.url().slice(0, 240));
  console.log('AFTER_TXT', await p.evaluate(() => (document.body ? document.body.innerText.slice(0, 800) : 'NOBODY')).then((t) => t.replace(/\n/g, ' | ')));
  process.exit(0);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
