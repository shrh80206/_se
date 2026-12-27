// 本機測試：直接 import worker 的 fetch handler，不需部署
import worker, { deal, pickPair } from './worker.js';
let pass = 0, fail = 0;
const check = (name, cond) => { console.log((cond ? '✔' : '✖') + ' ' + name); cond ? pass++ : fail++; };

const pair = pickPair();
check('pickPair 平民詞與臥底詞不同', pair.civilian !== pair.spy);

const d = deal(6, 1);
check('deal 6 人 1 臥底：人數正確', d.players.length === 6);
check('deal 臥底恰好 1 人', d.players.filter(p => p.role === 'spy').length === 1);
check('deal 平民拿到平民詞', d.players.filter(p => p.role === 'civilian').every(p => p.word === d.civilian));
try { deal(2, 1); check('deal 人數太少丟錯', false); } catch { check('deal 人數太少丟錯', true); }

let r = await worker.fetch(new Request('http://localhost/'));
check('GET / 回 200 且含標題', r.status === 200 && (await r.text()).includes('誰是臥底'));
r = await worker.fetch(new Request('http://localhost/api/words'));
const w = await r.json(); check('GET /api/words 回一組詞', !!w.civilian && !!w.spy);
r = await worker.fetch(new Request('http://localhost/api/deal?n=8&spy=2'));
const dd = await r.json(); check('GET /api/deal?n=8&spy=2 臥底 2 人', dd.players.filter(p => p.role === 'spy').length === 2);
r = await worker.fetch(new Request('http://localhost/api/deal?n=2'));
check('GET /api/deal 人數錯誤回 400', r.status === 400);
r = await worker.fetch(new Request('http://localhost/nope'));
check('未知路徑回 404', r.status === 404);

console.log(`\n結果：${pass} 通過、${fail} 失敗`);
process.exit(fail ? 1 : 0);
