# 影片的保存與還原

## 公開發行

[第二集 v1.0](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/releases/tag/episode-02-v1.0) 提供 2K、1080p、繁中字幕與 [SHA256SUMS](releases/episode-02-v1.0/SHA256SUMS)。看影片可選任一版本。要驗證整組，將四個檔案下載至同一目錄，在該目錄執行 `shasum -a 256 -c SHA256SUMS`。只下載一個版本時，可用 `shasum -a 256 Teamwork-02-2K.mp4` 對照清單中的同名項目。

Git 保留規範、劇本、程式與製作輸入。影片放在對應版本的 Release，日後發行新版時建立新標籤並重新計算雜湊。GitHub 自動附的 Source code 壓縮檔只包含該標籤的 Git 內容。另見 [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) 與 [Git 檔案大小限制](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)。

## 個人保存

製作機的 `Teamwork-Film/Archive/` 保留 `Teamwork-Film-2026-12-17.zip` 和同名 `.zip.sha256`。檔案含兩集成片、來源包、字幕、母帶、分軌、第一集 Audio-Plus、兩份原版約定及還原說明。裡面含第一集 macOS 系統語音，僅供個人保存。不要將整包附到公開 Release。

1. 將 ZIP 和校驗檔一起複製到另一個實體儲存裝置，再保留一份自己控制的異地備份。定期從備份讀回驗證。原檔與同一顆磁碟上的 ZIP 仍會一起受磁碟故障影響。
2. 在備份目錄執行 `shasum -a 256 -c Teamwork-Film-2026-12-17.zip.sha256`。確認後解壓至新目錄，依包內說明核對 `Archive-SHA256SUMS`。
3. 兩份來源包分別在不同的空目錄解壓。`Teamwork-Source.zip` 第一層就是程式。`Teamwork-02-Source.zip` 自帶 `Teamwork-02-Source/` 目錄。第一集的 `Aisle.metal`、`occlusion.mm`、`rig.py`、`stage.py` 後來為第二集調整過，重製舊片要採用各自的快照。
4. [Media-SHA256SUMS](Media-SHA256SUMS) 提供原製作目錄的相對檔名及雜湊。可在還原出的 `Teamwork-Film/` 執行 `shasum -a 256 -c /path/to/repo/docs/Media-SHA256SUMS`，先把路徑改為實際倉庫位置。這份清單包含個人媒體，公開發行檔請用上方的三項清單。

2026-12-17 的個人封存已實際解壓校驗。用支援 UTF-8 的解壓工具取回 `Agreements/` 中的繁中檔名。兩個來源包都可用上方的媒體清單核對 ZIP 本身，只有第二集的來源包內另附逐檔 `SHA256SUMS`。第一集請使用外層清單，不要在解出的第一集來源目錄找內部清單。

封存目的是保留當時的位元內容。即使渲染程式可以重跑，也要保留原版 2K 和無損聲音母帶。語音模型權重及虛擬環境不在備份包內，第二集直接使用已保存的合成乾聲即可重製。
