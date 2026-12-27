// 1. 單元測試：只測核心邏輯 TodoStore，不開 server
import test from 'node:test';
import assert from 'node:assert';
import { TodoStore, validateTitle } from '../todo.js';

test('create 新增待辦，id 遞增', () => {
  const s = new TodoStore();
  assert.equal(s.create('買牛奶').id, 1);
  assert.equal(s.create('寫作業').id, 2);
  assert.equal(s.list().length, 2);
});
test('create 空標題丟錯', () => { assert.throws(() => new TodoStore().create('  ')); });
test('toggle 切換完成狀態', () => {
  const s = new TodoStore(); const i = s.create('跑步');
  assert.equal(s.toggle(i.id).done, true);
  assert.equal(s.toggle(i.id).done, false);
  assert.equal(s.toggle(999), null);
});
test('remove 刪除', () => {
  const s = new TodoStore(); const i = s.create('x');
  assert.equal(s.remove(i.id), true); assert.equal(s.remove(i.id), false);
});
test('validateTitle', () => {
  assert.equal(validateTitle('好'), true);
  assert.equal(validateTitle(''), false);
  assert.equal(validateTitle('x'.repeat(101)), false);
});
