# 第一集《消失的「紀錄」》

資料中心版 4.0 · 2026-12-15 · 01:48 · 30 fps · 11 章

![第一集封面](Cover.jpg)

手機標題少了兩個字。回歸測試過了，畫面也回來了，但截圖是哪個版本的？跟著一顆晶片看 DEV 怎麼找出問題，再把結論交回 PM。

[22 鏡完整分鏡](Storyboard.md) · [28 句配音稿](src/dialogue.txt) · [37 段繁中字幕](Teamwork.zh-TW.srt) · [角色特寫](models/Details.jpg) · [模型預覽](models/Preview.jpg)

## 重製與範圍

本目錄以第一集定稿 `Teamwork-Source.zip` 為基礎。`src/cinema.py` 依序載入 `first.py`、`fork.py`、`timeout.py` 與 `final.py`。`src/rig.py` 產生四位角色，[網格統計](models/Tessellation.json)和[關節資料](models/Rig.json)供比較。此版本的 PM 尚未換上第二集的白狐耳麥。

使用支援 Metal 光追的 Mac、Xcode Command Line Tools、uv、FFmpeg 及 PingFang TC、Menlo、Avenir Next。在本目錄執行 `bash rebuild.sh --proof`，可重建模型、光照與 12 格畫面預覽。重製會覆寫同名輸出，請在工作副本執行。

第一集的原配音使用 macOS 系統語音。公開倉庫不含成片、逐句 CAF 或混音。個人保存的原始來源包可在空目錄解壓，確認 `audio/01.caf` 至 `audio/28.caf` 齊全後，在解壓目錄內依原說明執行 `bash rebuild.sh`。`--voice` 會重新產生系統語音，僅供適用授權內的本機使用。若要發布有聲版，先換妥可供公開分享的旁白和角色配音，再複核字幕、嘴形及時間軸。參見 [Apple macOS 授權條款第 2.F 節](https://www.apple.com/legal/sla/docs/macOSTahoe.pdf#page=3)。

第一集另有 Audio-Plus 重混版，保留在個人備份中。其兩句 PM 聲音與原版有別，請分開識別。
