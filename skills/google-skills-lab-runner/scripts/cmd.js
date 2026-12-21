// Send a command to an interactive Cloud Shell terminal through a stu.js daemon.
// node cmd.js <cmdFile> [waitMs=2000] [rows=20] [port=9333]
const fs = require('fs');
const http = require('http');
const cmd = fs.readFileSync(process.argv[2], 'utf8').trimEnd();
const wait = parseInt(process.argv[3] || '2000', 10);
const rows = parseInt(process.argv[4] || '20', 10);
const port = parseInt(process.argv[5] || '9333', 10);

const post = (obj) => new Promise((resolve, reject) => {
  const data = JSON.stringify(obj);
  const req = http.request({ host: '127.0.0.1', port, method: 'POST', path: '/' }, (res) => {
    let b = '';
    res.on('data', (d) => (b += d));
    res.on('end', () => { try { resolve(JSON.parse(b)); } catch (e) { reject(new Error('bad ' + b.slice(0, 200))); } });
  });
  req.on('error', reject);
  req.end(data);
});

(async () => {
  let r = await post({ op: 'click', sel: 'textarea.xterm-helper-textarea', wait: 300 });
  if (!r.ok) console.log('CLICK_ERR', r.err);
  r = await post({ op: 'type', text: cmd, delay: 0 });
  if (!r.ok) { console.log('TYPE_ERR', r.err); process.exit(1); }
  r = await post({ op: 'press', key: 'Enter', wait });
  if (!r.ok) { console.log('PRESS_ERR', r.err); process.exit(1); }
  r = await post({
    op: 'eval',
    expr: '(()=>Array.from(document.querySelectorAll(".xterm-rows > div")).map(x=>x.textContent.trimEnd()).slice(-' + rows + ').join(String.fromCharCode(10)))()',
  });
  console.log(r.ok ? r.out : 'ERR ' + r.err);
})().catch((e) => { console.log('FATAL', e.message); process.exit(1); });
