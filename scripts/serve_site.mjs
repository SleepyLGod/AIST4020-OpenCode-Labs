import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFile } from 'node:child_process';

const root = fs.realpathSync(process.argv[2] || '_site');
const port = Number(process.argv[3] || 4182);
const mime = {'.html':'text/html; charset=utf-8', '.css':'text/css', '.js':'text/javascript',
  '.svg':'image/svg+xml', '.png':'image/png', '.jpg':'image/jpeg', '.json':'application/json',
  '.zip':'application/zip', '.tgz':'application/gzip', '.txt':'text/plain', '.md':'text/plain; charset=utf-8', '.ts':'text/plain'};
const server = http.createServer((req, res) => {
  let file;
  try {
    file = fs.realpathSync(path.resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://localhost').pathname)));
    if (file !== root && !file.startsWith(root + path.sep)) throw Error('Outside website');
    if (fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    if (!fs.statSync(file).isFile()) throw Error('Not a file');
  } catch {
    res.writeHead(404).end('Not found');
    return;
  }
  res.writeHead(200, {'Content-Type':mime[path.extname(file)] || 'application/octet-stream', 'Cache-Control':'no-cache'});
  const stream = fs.createReadStream(file);
  stream.on('error', () => res.destroy());
  stream.pipe(res);
});
server.on('error', error => {
  console.error(error.code === 'EADDRINUSE'
    ? `Port ${port} is occupied. Choose another port: node serve_site.mjs "${root}" ${port + 1}`
    : error.message);
  process.exitCode = 1;
});
server.listen(port, '127.0.0.1', () => {
  const url = `http://127.0.0.1:${port}/lessons/harness-engineering/`;
  console.log(`OpenCode Labs: ${url}\nCtrl+C stops this local server.`);
  if (process.argv.includes('--open')) execFile('/usr/bin/open', [url], error => {
    if (error) console.error(`Open this URL in your browser: ${url}`);
  });
});
