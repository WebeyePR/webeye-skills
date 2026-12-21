// Evaluate an expression read from a file: node sdeval.js <exprFile> [port]
const http = require('http');
const fs = require('fs');
const code = fs.readFileSync(process.argv[2], 'utf8');
const port = parseInt(process.argv[3] || '9333', 10);
const data = JSON.stringify({ op: 'eval', expr: code });
const req = http.request({ host: '127.0.0.1', port, method: 'POST', path: '/' }, (res) => {
  let b = '';
  res.on('data', (d) => (b += d));
  res.on('end', () => {
    try {
      const o = JSON.parse(b);
      console.log(o.ok ? (typeof o.out === 'string' ? o.out : JSON.stringify(o.out)) : 'ERR ' + o.err);
    } catch (e) {
      console.log('BAD', b.slice(0, 200));
    }
  });
});
req.on('error', (e) => console.log('REQERR', e.message));
req.end(data);
