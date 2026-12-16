# teamwork_agent_swarm_architecture

**Teamwork 讓工作接得下去，Agent Swarm 讓人手隨任務增減。**

昨天，開發團隊試過把標題縮小，字放得下，卻看不清。今天，兩位測試助手早已離開。誰還記得為什麼改成換行？誰記得使用者只同意在本機驗證？

這個專案用一個跨日的開發案例，記錄在 Codex CLI 與 Claude Code 裡如何分工、保留工作脈絡、等待結果。也收錄了把這個案例拍成兩集 3D 動畫的劇本與製作程式。

[![第二集，四位機器人在資料中心](films/Episode-02/Cover-small.jpg)](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/releases/tag/episode-02-v1.0)

**第二集《昨天四個人，今天怎麼只剩我們兩個？》**　02:26　繁中配音與字幕

[下載 1080p](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/releases/download/episode-02-v1.0/Teamwork-02.mp4)　·　[下載 2K](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/releases/download/episode-02-v1.0/Teamwork-02-2K.mp4)　·　[字幕](films/Episode-02/Teamwork-02.zh-TW.srt)　·　[發行說明與校驗碼](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/releases/tag/episode-02-v1.0)

## 誰記得什麼

[看三張圖理解架構演進](docs/visuals/README.md)　·　[開發交接與目前狀態](docs/HANDOFF.md)

```text
                      使用者可觀察、介入
                     ┌────────┴────────┐
                  PM 目標與授權  ←→  DEV 解法與取捨
                    │                  │
               ┌────┴────┐        ┌────┴────┐
             QA1n      QA2n     QA3n      QA4n
             執行       分析      執行       分析
```

PM 和 DEV 保留各自的工作脈絡。四個 QA 名稱表示兩種能力、兩個回報對象。每格可以有零到多個實例，完成或受阻就回報直接派工者。

以第二集為例，DEV 同時派兩個測試助手驗 390 px 與 430 px。收到第一份截圖時，還有一份未到。兩份到齊後，分析助手核對字級和換行。PM 得知兩項本機驗證通過、實機未測，以及要去哪裡看證據。

## 從哪裡接手

- **了解設計或修訂規範**　先讀[設計理念 v1.1](團隊分工與通訊約定.txt)，再對照[執行約定 v8](團隊分工與通訊約定.md)。單人 CLI 不會因為這個倉庫而自動組隊。
- **交接專案**　讀[目前狀態、設計取捨與待驗證事項](docs/HANDOFF.md)。這裡收錄團隊的工作約定，沒有安裝或啟動常駐服務的步驟。
- **看故事或續拍**　[第一集分鏡](films/Episode-01/Storyboard.md) · [第二集定稿](films/Episode-02/Script-v1.0.zh-TW.md) · [渲染與聲音重製](films/README.md)。
- **保存作品**　[媒體保存與還原](docs/ARCHIVE.md)說明成片、來源包和校驗碼各自的用途。第一集含 macOS 系統語音，公開版只收錄視覺素材、字幕、文字與程式。
