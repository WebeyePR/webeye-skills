// Shared CDP helpers. Connects to the already-running Edge/Chrome on CDP.
// Override endpoint with CDP_URL or CDP_PORT (default 9222).
const { chromium } = require('./_pw');

const CDP_URL = process.env.CDP_URL || ('http://127.0.0.1:' + (process.env.CDP_PORT || 9222));

async function connect() {
  return chromium.connectOverCDP(CDP_URL, { timeout: 60000 });
}

async function allPages(browser) {
  const out = [];
  for (const c of browser.contexts()) for (const p of c.pages()) out.push(p);
  return out;
}

function findPage(pages, re) {
  return pages.find((p) => re.test(p.url() || ''));
}

module.exports = { chromium, connect, allPages, findPage, CDP_URL };
