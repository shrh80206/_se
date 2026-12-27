// 誰是臥底發詞小工具 — Cloudflare Workers
// GET /            首頁（發詞介面）
// GET /api/words   隨機一組平民詞/臥底詞
// GET /api/deal?n=6&spy=1  發詞：n 位玩家、spy 位臥底，回傳每人拿到的詞（打亂）
const PAIRS = [
  ['蘋果','梨子'],['貓','老虎'],['咖啡','奶茶'],['籃球','足球'],['鋼琴','吉他'],
  ['醫生','護士'],['火車','捷運'],['西瓜','哈密瓜'],['眼鏡','墨鏡'],['雨傘','雨衣'],
  ['麵包','蛋糕'],['手機','平板'],['月亮','太陽'],['河','湖'],['老師','教授'],
];
export function pickPair(rand = Math.random) {
  const [a, b] = PAIRS[Math.floor(rand() * PAIRS.length)];
  return rand() < 0.5 ? { civilian: a, spy: b } : { civilian: b, spy: a };
}
export function deal(n, spyCount, rand = Math.random) {
  if (!Number.isInteger(n) || n < 3 || n > 20) throw new Error('玩家數需 3~20');
  if (!Number.isInteger(spyCount) || spyCount < 1 || spyCount >= n) throw new Error('臥底數需 1~玩家數-1');
  const { civilian, spy } = pickPair(rand);
  const roles = Array(n).fill('civilian');
  let placed = 0;
  while (placed < spyCount) { const i = Math.floor(rand() * n); if (roles[i] === 'civilian') { roles[i] = 'spy'; placed++; } }
  return { civilian, spy, players: roles.map((r, i) => ({ player: i + 1, role: r, word: r === 'spy' ? spy : civilian })) };
}
const json = (obj, code = 200) => new Response(JSON.stringify(obj), { status: code, headers: { 'Content-Type': 'application/json; charset=utf-8' } });

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (url.pathname === '/api/words') return json(pickPair());
    if (url.pathname === '/api/deal') {
      try { return json(deal(parseInt(url.searchParams.get('n') || '6'), parseInt(url.searchParams.get('spy') || '1'))); }
      catch (e) { return json({ error: e.message }, 400); }
    }
    if (url.pathname === '/') {
      return new Response(`<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>誰是臥底發詞</title></head>
<body><h1>誰是臥底發詞小工具</h1>
<label>玩家數 <input id="n" type="number" value="6" min="3" max="20"></label>
<label>臥底數 <input id="spy" type="number" value="1" min="1"></label>
<button id="go">發詞</button><pre id="out"></pre>
<script>document.getElementById('go').onclick=async()=>{
 const r=await fetch('/api/deal?n='+n.value+'&spy='+spy.value);const d=await r.json();
 out.textContent=d.error||d.players.map(p=>'玩家'+p.player+'：'+p.word).join('\\n');};</script>
</body></html>`, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    }
    return json({ error: 'not found' }, 404);
  }
};
