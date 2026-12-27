import http from 'node:http';
import { pathToFileURL } from 'node:url';
import { TodoStore, validateTitle } from './todo.js';

export function createServer(store = new TodoStore()) {
  return http.createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const send = (code, obj) => { res.writeHead(code, {'Content-Type':'application/json; charset=utf-8'}); res.end(JSON.stringify(obj)); };
    const body = () => new Promise((ok, no) => { let d=''; req.on('data',c=>d+=c);
      req.on('end',()=>{ try { ok(d?JSON.parse(d):{}) } catch(e) { no(e) } }); });

    if (url.pathname === '/' && req.method === 'GET') {
      res.writeHead(200, {'Content-Type':'text/html; charset=utf-8'});
      return res.end(`<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>待辦事項</title></head>
<body><h1>待辦事項</h1><input id="t" placeholder="輸入待辦"><button id="add">新增</button><ul id="list"></ul>
<script>
async function load(){const r=await fetch('/api/todos');const d=await r.json();
 document.getElementById('list').innerHTML=d.map(i=>'<li>'+i.title+(i.done?'（完成）':'')+'</li>').join('');}
document.getElementById('add').onclick=async()=>{await fetch('/api/todos',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:document.getElementById('t').value})});load();};
load();
</script></body></html>`);
    }
    if (url.pathname === '/api/todos' && req.method === 'GET') return send(200, store.list());
    if (url.pathname === '/api/todos' && req.method === 'POST') {
      return body().then(b => {
        if (!validateTitle(b.title)) return send(400, {error:'title 不可為空且最多100字'});
        send(201, store.create(b.title));
      }).catch(()=>send(400,{error:'JSON 格式錯誤'}));
    }
    const m = url.pathname.match(/^\/api\/todos\/(\d+)(\/toggle)?$/);
    if (m && req.method === 'POST' && m[2]) { const i = store.toggle(+m[1]); return i ? send(200,i) : send(404,{error:'找不到'}); }
    if (m && req.method === 'DELETE') { return store.remove(+m[1]) ? send(200,{ok:true}) : send(404,{error:'找不到'}); }
    send(404, {error:'not found'});
  });
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = process.env.PORT || 3000;
  createServer().listen(port, () => console.log(`待辦事項 server: http://localhost:${port}`));
}
