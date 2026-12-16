# 動畫製作交接

兩集都用 Python 生成場景和動作，Metal 繪製 3D 畫面，Skia 疊加投影和字幕，FFmpeg 封裝。第一集的公開製作檔獨立在 `Episode-01/`。第二集在本目錄使用 `src/`、`work/` 及 `Episode-02/`，後續有改過骨架、表情和材質。兩套程式須分開使用。

## 先預覽，再決定是否完整渲染

使用支援 Metal 光線追蹤的 Apple Silicon Mac、Xcode Command Line Tools、uv、FFmpeg（含 libx264 和 ffprobe），以及 PingFang TC、Menlo、Avenir Next。各集首次執行會準備自己的 Python 3.12 環境及固定版本套件。建議在乾淨的工作副本執行，部分腳本會覆寫同名輸出、步點、字幕與量測檔。

從倉庫根目錄執行，可只跑需要的那一集。

```sh
bash films/Episode-01/rebuild.sh --proof
bash films/Episode-02/rebuild.sh --proof
```

依次產出 `films/Episode-01/work/proof.jpg` 和 `films/Episode-02/work/frames/check.jpg`。在 M4 Max 使用獨立副本驗過兩張預覽。第一集的公開預覽略過音訊合成，沒有原始人聲時口形只跟台詞時段動作。

## 重製第二集

```sh
cd films
bash Episode-02/rebuild.sh
.venv/bin/python -B Episode-02/release_check.py
```

輸出在 `Episode-02/`。`Teamwork-02-2K.mp4` 是 2560 × 1440 主版，`Teamwork-02.mp4` 是 1080p 縮製版。另有 PM 試聽片段與 SRT。`publish.sh` 只在本機封裝，沒有上傳步驟。檢查報告會另存 `Episode-02/work/review/QC.json`。可對照[定版檢查](Episode-02/QC.json)，不同編碼器及硬體可能改變位元內容。

只調整聲音時，在已準備環境的 `films/` 執行以下兩行。若完整渲染留下 `Episode-02/work/encoded/master.mp4`，可再執行 `bash Episode-02/publish.sh`。改過對白、嘴形或時序時需重畫對應畫面。

```sh
.venv/bin/python -B Episode-02/Sound/mix.py --aac
.venv/bin/python -B Episode-02/Sound/verify.py
```

## 找到要改的地方

先看[說明牌、過載表情與白狐耳麥](../docs/visuals/README.md)。新配音請先讀[後續配音的選擇](../docs/HANDOFF.md#後續配音的選擇)。

- **分鏡與節奏**　[定稿](Episode-02/Script-v1.0.zh-TW.md) → [切鏡與時間取樣](Episode-02/direct.py)。開場和兩扇窗在 `memory.py`，三站演進在 `stations.py`，PM 過載在 `weight.py`，輪詢與 Join 在 `events.py`，回報和收工在 `finish.py`。
- **動作與技術圖解**　[角色控制](Episode-02/play.py)、[手勢](Episode-02/gestures.py)、[白狐耳麥](src/fox_headset.py)、[機櫃細節](src/cabinets.py)。[渲染器設定](Episode-02/engine.sh)從 `src/Aisle.metal` 產生本集表情版本。改 shader 時同步檢查替換字串。
- **模型與光影**　第二集直接使用 `work/meshes/4.bin` 晶片、`work/lighting/1.ao` 至 `4.ao` 和 `Episode-02/work/lighting/0.ao`。這幾個檔案已納入版本管理。角色網格或頂點排列變動時，重新生成對應的環境遮蔽資料。`.venv/bin/python src/fox_headset.py` 可輸出 PM 的 GLB 和光照用網格。白狐耳版本合計 654,912 個三角面，含耳麥 227,120 面。
- **對白與口形**　[21 句台詞](Episode-02/lines.json)搭配 [分句時間](Episode-02/Cast/timing.json)與 `Cast/01.wav` 至 `21.wav`。第二集以 [Qwen3-TTS 的 MLX 轉檔](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit/tree/41d3337e8b7f2843a75841595fc14e4b9a7a4b96)在本機合成。重製使用定版乾聲，無須安裝語音模型。另見[選角與試音](Episode-02/Cast/README.md)。
- **配樂與擬音**　[混音說明](Episode-02/Sound/README.md)記錄每個提示音的作用。改時間軸也要對齊腳步、字幕、`chapters.ffmeta`、`preview.sh` 和驗收條件。已驗證在製作機重建的 WAV 與 AAC 母帶雜湊均與原件一致。

## 下一次試映要看什麼

延續第二集時，PM 引導、DEV 提問，助手用短暫動作說明各自在做什麼。先讓觀眾看見問題，再浮現技術名稱。以可讀的繁體字、機櫃近景與角色細節優先，主版維持 2K，另出 1080p。

1. **01:10–01:22**　報告越堆越高時，狐耳垂下，橘色眼睛擠成 `> <`。觀眾是否能跟著那張黃色限制卡，明白 PM 差點忘了什麼？
2. **01:45–01:59**　保留約兩秒的機房底噪。完成提示先後抵達，兩張圖到齊才判讀。確認 1／2 和 2／2 看得清楚。
3. **02:02 起**　回報區分本機模擬與未測實機。檢查 PM 的語氣、耳麥動作及 DEV 的回應。語音辨識與響度數值無法代替試聽。
