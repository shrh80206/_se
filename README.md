# 現代軟體工程 期末作業入口

- 學生：陳昱瑄
- 班級：資工四
- 學號：111210516
- GitHub：https://github.com/shrh80206
- 課程倉庫：https://github.com/ccc115a/_se

## 期末檢驗表（11/8 之後作業）

| 第幾週 | 習題內容 | 有上課且準時繳交 | 補交 | 附上請假證明 | 作業連結 |
|---|---|---|---|---|---|
| 第9週 | 網站應用架到 Cloudflare | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week09-cloudflare 與 https://spy-word-dealer.shrh80206.workers.dev |
| 第10週 | 寫套件發布到公開套件庫 | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week10-package 與 https://pypi.org/project/zh-text-tools/0.1.0/ |
| 第11週 | 期末作品整理 README | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week11-final |
| 第12週 | 從 LLM API 到 Agent | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week12-agent |
| 第13週 | 用 AI 和 minilib 學習 Lean 數學證明 | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week13-lean |
| 第14週 | 作品展示登記與上課筆記 | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week14-notes |
| 第15週 | 作品展示登記與上課筆記 | 否 | 是 |  | https://github.com/shrh80206/_se/tree/main/week15-notes |

## 每週作業總表

| 週次 | 主題 | 連結 | 狀態 |
|---|---|---|---|
| 第1週 | 類似 curl 的專案程式 | [week01-curl](./week01-curl/) | ✅ 完成 |
| 第2週 | 類似金門大學校務系統的專案 | [week02-campus](./week02-campus/) | ✅ 完成 |
| 第3週 | 有價值的專案程式（習題3） | [week03-project](./week03-project/) | 完成 |
| 第4週 | git flow / GitHub flow 用法 | [week04-gitflow](./week04-gitflow/) | ✅ 完成 |
| 第5週 | （放假） | — | — |
| 第6週 | Docker 使用（Dockerfile + docker-compose） | [week06-docker](./week06-docker/) | ✅ 完成 |
| 第7週 | 網站應用 + 三種測試（單元/系統/e2e） | [week07-testing](./week07-testing/) | ✅ 完成 |
| 第8週 | 有價值的專案程式（回到習題3實作） | [week08-project](./week08-project/) | 完成 |
| 第9週 | 網站應用架到 Cloudflare | [week09-cloudflare](./week09-cloudflare/) | ✅ 已部署：https://spy-word-dealer.shrh80206.workers.dev |
 | 第10週 | 寫套件發布到公開套件庫 | [week10-package](./week10-package/) | ✅ 已發布到 PyPI：https://pypi.org/project/zh-text-tools/0.1.0/ |
| 第11週 | 期末作品整理 README | [week11-final](./week11-final/) | 完成 |
| 第12週 | 從 LLM API 到 Agent | [week12-agent](./week12-agent/) | ✅ 完成 |
| 第13週 | 用 AI 和 minilib 學習 Lean 數學證明 | [week13-lean](./week13-lean/) | ✅ 完成 |
| 第14週 | 作品展示登記與上課筆記 | [week14-notes](./week14-notes/) | 完成 |
| 第15週 | 作品展示登記與上課筆記 | [week15-notes](./week15-notes/) | 完成 |

> 連結為相對路徑，指向各週資料夾。

## 期末作品：誰是臥底 Online

- 倉庫：https://github.com/shrh80206/undercover-online
- 類型：多人即時網頁遊戲（JavaScript）

「誰是臥底」是經典的派對推理遊戲：多數玩家拿到同一個詞（平民詞），
少數臥底拿到相近但不同的詞。每輪玩家輪流用一句話描述自己的詞，
再投票淘汰最可疑的人；平民要找出臥底，臥底要藏到最後或猜出平民詞。

把它做成 Online 版本的重點：

1. **多人連線**：玩家用房間代碼加入同一局，不需安裝、開瀏覽器就能玩。
2. **遊戲狀態同步**：發詞、描述順序、投票、淘汰與勝負判定，
   所有玩家的畫面要即時一致。
3. **資訊隱藏**：每位玩家只能看到自己的詞，臥底身分與他人的詞
   不能從前端資料外洩，狀態必須由伺服器端控管。
4. **完整流程**：建房 → 等待玩家 → 發詞 → 輪流描述 → 投票 →
   淘汰公布 → 勝負判定 → 再來一局。

這個作品把課程學的東西串起來：網站應用（第7、9週）、
測試觀念（第7週）、部署（第9週），以及用 AI 協助開發的流程（第12週）。

## 本學期學到的重點

- 用 AI 開發的正確姿勢：AI 產生程式與證明，人負責驗證——
  程式靠測試驗證，數學證明靠 Lean kernel 驗證（第13週）。
- Agent 的本質是 LLM + 工具 + 迴圈，安全性由執行端把關（第12週）。
- 作品要能被別人打開就用：部署、README、入口整理缺一不可。

