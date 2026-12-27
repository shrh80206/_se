// 待辦事項核心邏輯（純函式，可單元測試）
export class TodoStore {
  constructor() { this.items = []; this.nextId = 1; }
  create(title) {
    if (!title || !String(title).trim()) throw new Error('title 不可為空');
    const item = { id: this.nextId++, title: String(title).trim(), done: false };
    this.items.push(item); return item;
  }
  list() { return [...this.items]; }
  get(id) { return this.items.find(i => i.id === id) || null; }
  toggle(id) { const i = this.get(id); if (!i) return null; i.done = !i.done; return i; }
  remove(id) { const n = this.items.length; this.items = this.items.filter(i => i.id !== id); return this.items.length < n; }
}
export function validateTitle(title) {
  return typeof title === 'string' && title.trim().length > 0 && title.length <= 100;
}
