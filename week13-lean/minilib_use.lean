-- 第13週：minilib 引用驗證
-- 引用課程函式庫 lean-minilib（https://github.com/ccc-lean/lean-minilib）
-- 的 Minilib.Logic，使用其排中律 Minilib.em 與雙重否定消去 Minilib.dne。
-- 編譯方式見同資料夾 README「minilib 引用驗證」一節。

import Minilib.Logic

-- 排中律：每個命題非真即假，直接用 minilib 的公理 em 證明。
example (p : Prop) : p ∨ ¬ p := Minilib.em p

-- 雙重否定消去：由 ¬¬p 推出 p，用 minilib 的定理 dne 證明。
example {p : Prop} (h : ¬ ¬ p) : p := Minilib.dne h
