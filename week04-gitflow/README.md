# Week 04：Git Flow（Git 分支工作流程）與 GitHub Flow（GitHub 分支工作流程）

- 課程：現代軟體工程
- 作業：week04-gitflow
- 學生 GitHub（程式碼託管平台）帳號：`shrh80206`
- 本機示範目錄：`demo-repo/`
- 說明：本作業的分支示範在本機建立 demo repository（儲存庫）完成；
  本說明與 `demo-repo/app.txt` 隨作業一起上傳到課程倉庫，
  另外已真的完成 fork 與 Pull Request：fork 倉庫 https://github.com/shrh80206/git-examples ，分支 `week04-pr`，新增 `week04-111210516.txt`（內容：111210516 陳昱瑄），Pull Request：https://github.com/se-test-examples/git-examples/pull/3 。
- 注意：上傳的 `demo-repo/` 只含 `app.txt`，不含 `.git` 目錄，
  所以在倉庫裡看不到分支紀錄；分支與合併的完整紀錄（指令與實際輸出）
  寫在本說明第 6 節，以文字紀錄為準。

## 1. 為什麼需要分支工作流程

多人協作時，如果所有人都直接在 `main`（主分支）上修改與 commit（提交），很容易互相覆蓋、讓未完成的功能進入正式版本，也難以追蹤每個變更的目的。

分支工作流程的核心想法是：

1. `main`（主分支）保持可部署、可展示的穩定狀態。
2. 每個功能或修正先在獨立 branch（分支）開發。
3. 完成後透過 review（審查）與 merge（合併）回到主線。
4. 每個 commit（提交）只處理一件事，訊息要能說明變更目的。

## 2. Git Flow（Git 分支工作流程）

Git Flow（Git 分支工作流程）是一套分支較多、規則較完整的模型，適合有明確版本發布週期、需要同時維護多個版本的產品。

常見分支如下：

| 分支 | 用途 | 從哪裡開 | 合併到哪裡 |
|---|---|---|---|
| `main`（主分支） | 正式發布版本 | — | — |
| `develop`（開發分支） | 整合下一個版本的開發成果 | `main`（主分支） | `release/*`（發布分支）或 `main`（主分支） |
| `feature/*`（功能分支） | 開發單一新功能 | `develop`（開發分支） | `develop`（開發分支） |
| `release/*`（發布分支） | 發布前測試、修小錯誤、調整版本號 | `develop`（開發分支） | `main`（主分支）與 `develop`（開發分支） |
| `hotfix/*`（緊急修正分支） | 修正式版的緊急問題 | `main`（主分支） | `main`（主分支）與 `develop`（開發分支） |

優點是版本管理清楚，正式版、開發版與緊急修正互不干擾。缺點是分支與合併步驟多，對小型課程專案或持續部署的網站來說可能太重。

## 3. GitHub Flow（GitHub 分支工作流程）

GitHub Flow（GitHub 分支工作流程）比較輕量：只有一條長期存在的 `main`（主分支），其他工作都開短命的 feature branch（功能分支），完成後開 Pull Request（拉取請求，簡稱 PR）審查，再合併回 `main`（主分支）並部署。

基本步驟：

1. 從 `main`（主分支）開新分支，例如 `feature/login`（登入功能分支）。
2. 在分支上 commit（提交）並 push（推送）到 GitHub（程式碼託管平台）。
3. 開 Pull Request（拉取請求），說明改了什麼、為什麼改、如何測試。
4. 隊友 review（審查）、留言，作者依意見修正並再 push（推送）。
5. 通過後 merge（合併）回 `main`（主分支），刪除已合併的分支。

優點是簡單、回饋快，適合持續整合與持續部署。缺點是若同時維護多個舊版本，單一 `main`（主分支）不一定夠用。

## 4. 兩者差別整理

| 比較項目 | Git Flow（Git 分支工作流程） | GitHub Flow（GitHub 分支工作流程） |
|---|---|---|
| 長期分支 | `main`（主分支）與 `develop`（開發分支） | 只有 `main`（主分支） |
| 功能分支來源 | `develop`（開發分支） | `main`（主分支） |
| 發布方式 | 用 `release/*`（發布分支）準備版本 | 合併回 `main`（主分支）後即可部署 |
| 緊急修正 | 用 `hotfix/*`（緊急修正分支） | 直接開修正分支走 Pull Request（拉取請求） |
| 複雜度 | 高，規則多 | 低，步驟少 |
| 適合情境 | 版本週期明確、需維護多版本 | 網站、課程專案、持續部署 |
| 審查方式 | 可搭配 Pull Request（拉取請求），但不是模型核心 | Pull Request（拉取請求）是核心 |

簡單說：Git Flow（Git 分支工作流程）先把「版本」管理好，GitHub Flow（GitHub 分支工作流程）先把「快速整合與部署」做好。本課程的小組專案通常用 GitHub Flow（GitHub 分支工作流程）就夠了；若老師要求練習 `develop`（開發分支）與 `release/*`（發布分支），再採用完整的 Git Flow（Git 分支工作流程）。

## 5. 實際指令流程

以下指令以學生帳號 `shrh80206` 為例。`<repo>`（儲存庫名稱）與 `<owner>`（原作者帳號）請換成實際名稱；本次 fork / 分支 / Pull Request 已真的執行（fork https://github.com/shrh80206/git-examples ，分支 `week04-pr`，Pull Request https://github.com/se-test-examples/git-examples/pull/3 ）。

### 5.1 Fork（分叉複製）與 Clone（複製到本機）

Fork（分叉複製）是在 GitHub（程式碼託管平台）上把別人的 repository（儲存庫）複製一份到自己帳號下，適合沒有原專案寫入權限時使用。Clone（複製到本機）是把遠端 repository（儲存庫）下載到自己電腦。

```bash
# 先在 GitHub 網頁上按 Fork，把專案複製到 shrh80206 帳號下
git clone https://github.com/shrh80206/<repo>.git
cd <repo>

# 把原專案設為 upstream（上游），之後可以同步原專案更新
git remote add upstream https://github.com/<owner>/<repo>.git
git remote -v
```

### 5.2 設定本機身分（只限這個 repository）

```bash
git config user.name "shrh80206"
git config user.email "shrh80206@example.com"
```

上面沒有加 `--global`（全域），所以只影響目前這個 repository（儲存庫），不會改到整台電腦的 Git（版本控制系統）設定。信箱是示範用範例，正式使用時應換成自己 GitHub（程式碼託管平台）帳號的信箱。

### 5.3 開 Branch（分支）開發

```bash
git checkout main
git pull origin main
git checkout -b feature/add-greeting
git branch
```

`git checkout -b`（建立並切換分支）會從目前位置開新分支並直接切過去。分支名稱建議用 `feature/功能名稱`（功能分支）或 `fix/問題名稱`（修正分支），讓人一看就知道用途。

### 5.4 修改、Commit（提交）

```bash
git status
git add app.txt
git commit -m "feat: add greeting message"
git log --oneline
```

`git status`（查看狀態）先確認改了哪些檔案，`git add`（加入暫存區）挑選要提交的檔案，`git commit`（提交）把變更寫進版本歷史。Commit message（提交訊息）建議用 `feat:`（新功能）、`fix:`（修正）、`docs:`（文件）等前綴。

### 5.5 Push（推送）與 Pull Request（拉取請求）

```bash
git push -u origin feature/add-greeting
```

Push（推送）後到 GitHub（程式碼託管平台）專案頁面按 **Compare & pull request**（比較並建立拉取請求），確認：

- base（合併目標）是原專案的 `main`（主分支）。
- compare（來源分支）是 `shrh80206:feature/add-greeting`（自己分叉複製下的功能分支）。
- 標題與說明寫清楚改了什麼、為什麼改、如何測試。

送出後隊友或老師可以 review（審查）每一行 diff（差異），留言討論；作者修正後只要再 commit（提交）並 push（推送）到同一分支，Pull Request（拉取請求）會自動更新。審查通過後由有權限的人按 **Merge pull request**（合併拉取請求）。

### 5.6 合併後同步與清理

```bash
git checkout main
git pull upstream main
git push origin main
git branch -d feature/add-greeting
```

這幾步是把原專案最新 `main`（主分支）同步回自己的 fork（分叉複製），再刪掉已合併的本機功能分支。遠端分支可以在 GitHub（程式碼託管平台）合併後按 **Delete branch**（刪除分支）清除。

### 5.7 本機直接 Merge（合併）的寫法

不走 Pull Request（拉取請求）時，也可以在本機合併：

```bash
git checkout main
git merge --no-ff feature/add-greeting -m "merge: feature/add-greeting into main"
git log --graph --oneline --all --decorate
```

`--no-ff`（不使用快轉合併）會強制建立一個 merge commit（合併提交），讓 `git log --graph`（圖形化歷史）看得出分支曾經分岔再合回來，方便追蹤功能邊界。

## 6. 本機示範：實際執行紀錄

示範 repository（儲存庫）位於 `demo-repo/`，以下指令與輸出都是實際在本機執行得到的結果（commit hash（提交雜湊值）每次重做都會不同）。

### 6.1 初始化與 main（主分支）第一個 commit（提交）

```bash
mkdir -p demo-repo
cd demo-repo
git init -b main
git config user.name "shrh80206"
git config user.email "shrh80206@example.com"
printf 'Hello Git Flow\n這是 main 分支的初始版本。\n' > app.txt
git add app.txt
git commit -m "feat: initial commit on main"
```

實際輸出：

```text
Initialized empty Git repository in /home/hatch/workspace/se-homework/week04-gitflow/demo-repo/.git/
[main (root-commit) ac32d30] feat: initial commit on main
 1 file changed, 2 insertions(+)
 create mode 100644 app.txt
```

### 6.2 開 feature branch（功能分支）修改並 commit（提交）

```bash
git checkout -b feature/add-greeting
printf 'Hello Git Flow\n這是 main 分支的初始版本。\n新增功能：在 feature/add-greeting 分支加入問候訊息。\n' > app.txt
git add app.txt
git commit -m "feat: add greeting message"
```

實際輸出：

```text
Switched to a new branch 'feature/add-greeting'
[feature/add-greeting c6076c1] feat: add greeting message
 1 file changed, 1 insertion(+)
```

### 6.3 切回 main（主分支）並 merge（合併）

```bash
git checkout main
git merge --no-ff feature/add-greeting -m "merge: feature/add-greeting into main"
```

實際輸出：

```text
Switched to branch 'main'
Merge made by the 'ort' strategy.
 app.txt | 1 +
 1 file changed, 1 insertion(+)
```

### 6.4 用 git log --graph（圖形化歷史）驗證

```bash
git log --graph --oneline --all --decorate
git status
git config --local --list | grep -E 'user\.'
cat app.txt
```

實際輸出：

```text
*   bba8e4f (HEAD -> main) merge: feature/add-greeting into main
|\
| * c6076c1 (feature/add-greeting) feat: add greeting message
|/
* ac32d30 feat: initial commit on main
On branch main
nothing to commit, working tree clean
user.name=shrh80206
user.email=shrh80206@example.com
Hello Git Flow
這是 main 分支的初始版本。
新增功能：在 feature/add-greeting 分支加入問候訊息。
```

從 log graph（歷史圖）可以讀出：`ac32d30` 是 `main`（主分支）的初始 commit（提交），`c6076c1` 是 `feature/add-greeting`（問候功能分支）的 commit（提交），最後 `bba8e4f` 是把功能分支合回 `main`（主分支）的 merge commit（合併提交）。`git status`（查看狀態）顯示工作目錄乾淨，表示合併完成且沒有未提交的修改。

## 7. 常見問題

- **Merge conflict（合併衝突）**：兩邊改到同一行時 Git（版本控制系統）無法自動決定要保留哪一邊，需要手動編輯衝突檔案、刪掉衝突標記後再 `git add`（加入暫存區）與 `git commit`（提交）。
- **忘記開分支就直接改 main（主分支）**：還沒 commit（提交）時可以先 `git checkout -b feature/xxx`（建立並切換分支）把修改帶到新分支。
- **Pull Request（拉取請求）開錯目標**：送出前確認 base（合併目標）與 compare（來源分支），fork（分叉複製）情境下 base（合併目標）通常是原專案、compare（來源分支）是自己帳號下的分支。

## 8. 結論

Git Flow（Git 分支工作流程）適合版本管理嚴謹的產品，GitHub Flow（GitHub 分支工作流程）適合快速迭代的專案。兩者共同的核心都一樣：主線保持穩定、工作在分支進行、合併前經過審查。本作業已在本機完整示範 branch（分支）、commit（提交）、merge（合併）與 log graph（歷史圖）驗證，紀錄見第 6 節（上傳內容不含 `.git`，倉庫裡看不到分支紀錄）；fork（分叉複製）與 Pull Request（拉取請求）已實際完成：https://github.com/se-test-examples/git-examples/pull/3
