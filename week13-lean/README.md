# 第13週：用 AI 和 minilib 學習 Lean 數學證明

## Lean 證明的是什麼？

Lean 是一個「定理證明器」：你把數學命題寫成 Lean 的型別，
再寫一個程式（證明項）去滿足這個型別。編譯通過，就代表命題成立。

核心觀念叫 **Curry–Howard 對應**，一句話講完：

> **型別即命題，證明即程式。**

| 邏輯 | 程式 |
|---|---|
| 命題 P | 型別 P |
| P 的證明 | 型別為 P 的值 |
| P → Q（蘊含） | 函數型別 P → Q |
| P ∧ Q（且） | 配對型別（同時持有兩份證明） |
| P ∨ Q（或） | 標記型別（左或右，附證明） |
| ∀ x, P x | 依賴函數型別（給每個 x 一份證明） |
| a = b | 等式型別，`rfl` 是「兩邊算出來一樣」的證明 |

例如「蘊含的傳遞性」`(P → Q) → (Q → R) → P → R`，
證明就是函數組合 `fun hp => hqr (hpq hp)`——寫得出這個函數，
命題就證完了。見 `examples.lean` 第 1 節。

## 為何那樣就算證明完畢？

因為最後把關的不是寫證明的人，也不是 AI，而是 Lean 的 **kernel（核心檢查器）**：

1. 你（或 AI）寫的 tactic 證明（`induction`、`rw` 等）只是「產生證明項的程式」，
   tactic 本身不被信任。
2. tactic 跑完會產出一個證明項（proof term），kernel 逐項檢查：
   這個項的型別，是否真的等於你宣稱的命題。
3. kernel 很小、規則很少（型別檢查、定義展開、歸納型別的消去規則），
   所以「相信 kernel」比「相信一整份手寫證明」可靠得多。
4. 檢查不過就編譯失敗。假命題寫不出通過檢查的證明項——除非你用 `sorry`
   作弊，而 `sorry` 會留下警告，一眼可見。

實際驗證（本機 Lean 4.37.1）：

```bash
lean examples.lean        # 無輸出、exit code 0 = 全部證明通過 kernel 檢查
```

故意寫假證明則被擋下：

```lean
theorem wrong : 2 + 3 = 6 := rfl
-- error: Not a definitional equality: 2 + 3 is not definitionally equal to 6
```

這就是「證明完畢」的意義：不是「看起來合理」，而是「有一個程式，
它的型別恰好是這個命題，且通過了 kernel 的機械檢查」。

## 範例證明（examples.lean，已實際編譯通過）

不依賴 Mathlib，只用 Lean 核心函式庫：

1. **蘊含傳遞性** `(P → Q) → (Q → R) → P → R`：函數組合。
2. **And 交換律** `P ∧ Q → Q ∧ P`：拆配對、反組。
3. **自然數加法交換律** `m + n = n + m`：自己用歸納法證，
   先證輔助引理 `0 + n = n`、`succ m + n = succ (m + n)`，再對 n 歸納。
   注意 Lean 的 `Nat.add` 對第二個參數遞迴，所以 `n + 0 = n` 用 `rfl`
   就能證（第二個參數是 0，定義直接化簡）；`0 + n = n` 才需要歸納，
   因為第二個參數是變數 n、無法直接化簡——這是動手寫才會發現的細節。
4. **加法結合律** `(a + b) + c = a + (b + c)`：對 c 歸納；
   具體數字 `2 + 3 = 5` 由 `rfl` 直接驗算。
5. **量詞命題** `∀ n, n + 0 = n`：證明是一個依賴函數。

## minilib 是什麼？我學到什麼

minilib（ccc-lean/lean-minilib）是課程用的小型 Lean 函式庫，
概念是把邏輯與自然數等基礎內容自己從零建一遍，而不是直接引用
龐大的 Mathlib。好處是每個定義都看得懂、證明鏈短，
適合理解「命題如何變成型別、證明如何變成程式」。

本作業的範例走同樣路線：加法交換律不引用函式庫現成定理，
而是從歸納原理一步步證出來，等於親手體驗 minilib 的精神。
2026-12-27 補測實際使用 minilib：clone https://github.com/ccc-lean/lean-minilib，
其 lean-toolchain 為 v4.36.0。編譯 Minilib/Logic.lean 通過，引用驗證檔
`minilib_use.lean` 已放在本資料夾：`import Minilib.Logic` 後，用其排中律
`Minilib.em` 證 `p ∨ ¬ p`、用雙重否定消去 `Minilib.dne` 由 `¬ ¬ p` 證 `p`，
lean 編譯通過、exit 0。examples.lean 本身仍只用 Lean 核心函式庫。

## 安裝與執行

```bash
# 安裝 elan（Lean 版本管理器，官方方式）
curl https://elan.lean-lang.org -sSf | sh
# 或參考 https://lean-lang.org/install/

lean --version        # 本作業驗證版本：Lean 4.37.1
lean examples.lean    # 編譯並檢查全部證明，無輸出即通過
```

### minilib 引用驗證（minilib_use.lean）

`minilib_use.lean` 需要 lean-minilib 在 Lean 的搜尋路徑上：

```bash
git clone https://github.com/ccc-lean/lean-minilib
# 先把 Minilib/Logic.lean 編譯成 .olean（放在 Minilib/ 子資料夾下）
mkdir -p /tmp/minilib-verify/Minilib
cp lean-minilib/Minilib/Logic.lean /tmp/minilib-verify/Minilib/
lean -o /tmp/minilib-verify/Minilib/Logic.olean /tmp/minilib-verify/Minilib/Logic.lean
# 再用 LEAN_PATH 指向該目錄，編譯本資料夾的引用檔
LEAN_PATH=/tmp/minilib-verify lean minilib_use.lean
# 無輸出、exit code 0 = Minilib.em 與 Minilib.dne 引用驗證通過
```

## 學到的重點

1. 型別即命題、證明即程式：寫證明和寫程式是同一件事的兩面。
2. 可信度來自 kernel 的機械檢查，不來自證明寫得漂不漂亮。
3. AI 很適合幫忙產生 tactic 證明，但最後是否成立由 kernel 說了算——
   這正是 AI + 形式化證明組合的價值：AI 負責想，kernel 負責驗。
