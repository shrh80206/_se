// 3. e2e 測試：模擬使用者從打開首頁到完成一筆待辦的完整流程。
// 這裡用 HTTP 請求模擬瀏覽器行為（抓首頁 HTML、照頁面 JS 的呼叫順序打 API），
// 不需額外安裝。正式專案可用 Playwright 開真瀏覽器點按鈕驗證畫面，流程相同。
import test, { before, after } from 'node:test';
import assert from 'node:assert';
import { createServer } from '../server.js';

let server, base;
before(async () => { server = createServer(); await new Promise(r => server.listen(0, r)); base = `http://localhost:${server.address().port}`; });
after(() => server.close());

test('使用者流程：開首頁 → 新增 → 列表出現 → 標記完成 → 刪除', async () => {
  // 1. 打開首頁，確認有標題與新增按鈕
  const html = await (await fetch(base + '/')).text();
  assert.ok(html.includes('待辦事項')); assert.ok(html.includes('id="add"'));
  // 2. 頁面載入時 JS 會先抓列表（空的）
  assert.deepEqual(await (await fetch(base + '/api/todos')).json(), []);
  // 3. 使用者輸入並按新增
  const item = await (await fetch(base + '/api/todos', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title:'準備期末報告'})})).json();
  // 4. 重新載入列表，新項目出現且未完成
  let list = await (await fetch(base + '/api/todos')).json();
  assert.equal(list.length, 1); assert.equal(list[0].done, false);
  // 5. 標記完成
  await fetch(`${base}/api/todos/${item.id}/toggle`, {method:'POST'});
  list = await (await fetch(base + '/api/todos')).json();
  assert.equal(list[0].done, true);
  // 6. 刪除後列表清空
  await fetch(`${base}/api/todos/${item.id}`, {method:'DELETE'});
  assert.deepEqual(await (await fetch(base + '/api/todos')).json(), []);
});
