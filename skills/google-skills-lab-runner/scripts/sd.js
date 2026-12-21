// CLI: node sd.js '{"op":"eval","expr":"..."}' [port]
const http = require('http');
const j = JSON.parse(process.argv[2]);
const port = parseInt(process.argv[3] || '9333', 10);
const data = JSON.stringify(j);
const req = http.request({ host: '127.0.0.1', port, method: 'POST', path: '/' }, (res) => {
  let b = '';
  res.on('data', (d) => (b += d));
  res.on('end', () => {
    try {
      const o = JSON.parse(b);
      if (o.ok) console.log(typeof o.out === 'string' ? o.out : JSON.stringify(o.out, null, 1));
      else console.log('ERR', o.err);
    } catch (e) {
      console.log('BAD', b.slice(0, 300));
    }
  });
});
req.on('error', (e) => console.log('REQERR', e.message));
req.end(data);
