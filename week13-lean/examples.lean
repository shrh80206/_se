-- 第13週：Lean 數學證明範例
-- 不依賴 Mathlib，只用 Lean 核心函式庫，`lean examples.lean` 即可編譯檢查。
-- 每個 theorem 後面接的證明，本質上是一個「型別為該命題」的程式。

/-! ## 1. 邏輯命題：蘊含的傳遞性
    命題 (P → Q) → (Q → R) → P → R
    證明就是一個函數：拿到兩個函數和一個 P，套上去得到 R。 -/
theorem impl_trans {P Q R : Prop} (hpq : P → Q) (hqr : Q → R) : P → R :=
  fun hp => hqr (hpq hp)

/-! ## 2. 邏輯命題：And 交換律
    P ∧ Q → Q ∧ P，證明是把配對拆開再反過來組回去。 -/
theorem and_comm' {P Q : Prop} (h : P ∧ Q) : Q ∧ P :=
  ⟨h.right, h.left⟩

/-! ## 3. 自然數：加法交換律（自己用歸納法證，不直接引用函式庫定理）
    先證兩個輔助引理，再對 n 歸納。 -/

-- 輔助：0 + n = n（Nat.add 對第二個參數遞迴：n + 0 = n 用 rfl 就能證，
-- 因為第二個參數是 0 可直接化簡；0 + n 的第二個參數是變數 n，
-- 無法直接化簡，所以需要歸納）
theorem zero_add' (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ k ih => rw [Nat.add_succ, ih]

-- 輔助：succ m + n = succ (m + n)
theorem succ_add' (m n : Nat) : Nat.succ m + n = Nat.succ (m + n) := by
  induction n with
  | zero => rfl
  | succ k ih => rw [Nat.add_succ, Nat.add_succ, ih]

-- 主定理：m + n = n + m
theorem add_comm' (m n : Nat) : m + n = n + m := by
  induction n with
  | zero => rw [Nat.add_zero, zero_add']
  | succ k ih => rw [Nat.add_succ, succ_add', ih]

/-! ## 4. 自然數：加法結合律的特例與具體計算
    (a + b) + c = a + (b + c) 對 c 歸納；具體數字則由 rfl 直接驗算。 -/
theorem add_assoc' (a b c : Nat) : (a + b) + c = a + (b + c) := by
  induction c with
  | zero => rfl
  | succ k ih => rw [Nat.add_succ, Nat.add_succ, Nat.add_succ, ih]

example : 2 + 3 = 5 := rfl
example : (2 + 3) + 4 = 2 + (3 + 4) := add_assoc' 2 3 4
example : 7 + 8 = 8 + 7 := add_comm' 7 8

/-! ## 5. 量詞命題：每個自然數都小於它的後繼 -/
theorem lt_succ_self' (n : Nat) : n < n + 1 :=
  Nat.lt_succ_self n

example : ∀ n : Nat, n + 0 = n := fun n => Nat.add_zero n
