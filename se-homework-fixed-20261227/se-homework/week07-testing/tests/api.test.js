// 2. 系統測試（API 測試）：真的開 server，用 HTTP 打每個 API 端點
import test, { before, after } from 'node:test';
import assert from 'node:assert';
import { createServer } from '../server.js';

let server, base;
before(async () => { server = createServer(); await new Promise(r => server.listen(0, r)); base = `http://localhost:${server.address().port}`; });
after(() => server.close());

test('POST /api/todos 新增後 GET 列表看得到', async () => {
  const r = await fetch(base + '/api/todos', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title:'交作業'})});
  assert.equal(r.status, 201);
  const item = await r.json(); assert.equal(item.title, '交作業');
  const list = await (await fetch(base + '/api/todos')).json();
  assert.ok(list.some(i => i.id === item.id));
});
test('POST 空標題回 400', async () => {
  const r = await fetch(base + '/api/todos', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title:''})});
  assert.equal(r.status, 400);
});
test('toggle 與 DELETE', async () => {
  const item = await (await fetch(base + '/api/todos', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title:'測試'})})).json();
  const t = await (await fetch(`${base}/api/todos/${item.id}/toggle`, {method:'POST'})).json();
  assert.equal(t.done, true);
  const d = await fetch(`${base}/api/todos/${item.id}`, {method:'DELETE'});
  assert.equal(d.status, 200);
  const d2 = await fetch(`${base}/api/todos/${item.id}`, {method:'DELETE'});
  assert.equal(d2.status, 404);
});
