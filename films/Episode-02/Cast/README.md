# 第二集配音｜2026-12-16　03:07 台北定版

以下記錄第二集定稿時的做法。重製正片只要現有乾聲。後面的模型下載和試音指令僅供追溯當時流程。新配音先看[交接文件](https://github.com/xdxd-lab/teamwork_agent_swarm_architecture/blob/main/docs/HANDOFF.md#後續配音的選擇)。

剪輯使用本層的 `01.wav` 到 `21.wav`。依 `../lines.json` 的 start 放上時間軸。每一句均為 48 kHz、24 位元、單聲道乾聲，不含音樂、殘響或總線增益。全片 21 段合計 85.110 秒，含句內停頓。配樂與人聲的最終響度由混音工程決定。

`timing.json` 給出 50 組分句字幕，格式為 `[相對秒數起點, 相對秒數終點, 原文]`，以各自 WAV 檔頭為零。字幕保留原稿繁體字及標點。聲音合成使用原詞，調整字形和斷句，例如第 15 句「好了嗎」前停一拍。

## 角色和選角

- PM 由 Serena 演出 15 句。以有笑意、輕快、像在身邊說話的少女聲為方向。第 02 句「你看」前後留空間，讓觀眾跟著看向說明牌。第 08 句反問上揚，第 17 句短促鼓勵，第 21 句用「嗯」回應 DEV。
- DEV 由 Ryan 演出 6 句。年輕男聲，從好奇、試探到最後輕鬆追問。第 20 句最後三個含聲帶振動的取樣區間，基頻中位數依次為 96、114、129 Hz，保留了問句語氣。
- 本機以 Qwen3-TTS 12Hz 1.7B CustomVoice 8bit 的原廠預設音色產生 223 段候選，含 Serena 126 段、Ryan 48 段。沒有使用聲音複製或上傳台詞。選音參考轉寫、音色、基頻、時長、停連和角色意圖。`Candidates.tsv` 保存所有候選的測量值、轉寫和是否入選，數據為剪輯前的原音。只有第 05 句以重取樣升高 3.5%，其餘維持所選音色的原始音高。
- `Originals/` 在 Git 中保存每句合成參數。24 kHz 浮點原音只收在個人來源包 `Teamwork-02-Source.zip`，重製影片只需本層已收錄的 21 句乾聲。`Choices.json` 記錄各句的候選編號、目標秒數、靜音上限和音高修正。`work/` 是試音、模型、虛擬環境與舊版快取，打包可以排除。

## 實測與待聽項目

- `audit.json` 記錄 WAV 的 SHA-256、電平、時間與整體基頻統計。21 句均在分配時間內，起音最晚 17.65 ms，尾留 36.15 至 48.71 ms，最高樣本峰值 −2.05 dBFS。自相關估計的基頻中位數為 PM 267.6 Hz、DEV 137.3 Hz。
- `measure.json` 記錄每句時長、可用秒數、速度及基頻。`performance.json` 提供 Praat 的另一套基頻估計、句尾趨勢、Paraformer 轉寫和音色比對。7 個問句的末端有上揚。每句對同角色其他句的平均音色相似度，均高於對另一位角色的相似度。短句的單次數值易受韻母影響。
- `asr.json` 的 SenseVoice 整句辨識有 17 句與正規化原文一致，另 3 句為無聲調拼音相同的字形差異，含「紀錄／記錄」「它／他」「實機／時機、喔／哦」。第 02 句從 Serena 的 20 種演出中選 N，保留原速。整句辨識兩套引擎都輸出「交卷了」，分離 1.32 至 1.57 秒附近的音節時，分別得到「啦」及「到啦」，都保有「啦」韻。若要回聽，重點在第一個「啦」，以及第 19 句的「實機」。
- 這些是離線辨識和聲學檢查，未經人耳逐句試聽。口音、可愛程度、自然感與最後混音仍需以實際聽感為準。

## 重建與覆核

以下均在 Cast 目錄執行。此機使用 Python 3.12.14、FFmpeg 9.0.2。既有環境可直接執行下一段。重建新環境時可在 Apple Silicon 安裝以下固定版本。

```sh
uv venv --python 3.12 work/neural
uv pip install --python work/neural/bin/python -r requirements-neural.txt
```

以下原音復原與重錄比對都要先從個人來源包的 `Teamwork-02-Source/Episode-02/Cast/Originals/` 取回 21 段原音，放到本層的 `Originals/`。離線從保存的原音重建，不需要下載模型。輸出到 `work/restored/`，逐句比對已交付的 SHA-256。定版時實測 21 檔均相同。不同 FFmpeg 或 libsndfile 版本可能造成位元差異。

```sh
work/neural/bin/python -B rebuild.py
```

若要重跑合成，`fetch.py` 按 `Models.json` 下載並檢查官方模型社群轉檔的 SHA-256。模型來源為 [mlx-community 的 Qwen3-TTS](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit/tree/41d3337e8b7f2843a75841595fc14e4b9a7a4b96)。以下僅示範首尾，省略編號可重錄全部。結果另存 `work/rerecorded/`，不同後端仍可能導致新演繹。

```sh
work/neural/bin/python -B fetch.py
work/neural/bin/python -B rerecord.py 02 20
```

若要重新比對乾聲或成片，先取得本機語音辨識模型。下面最後一行請代入實際影片路徑。

```sh
work/neural/bin/python -B asr_fetch.py
work/neural/bin/python -B para_fetch.py
work/neural/bin/python -B asr_check.py
work/neural/bin/python -B second.py [0-9][0-9].wav
work/neural/bin/python -B asr_check.py --track /path/to/movie.mp4
```

要重跑分句估計和音色分析，可執行下列操作。第一次做音色分析會下載 CAMPPlus 模型並比對雜湊。報告寫入 `work/chosen/`。`freeze.py` 會覆寫正式輸出，僅供新定版使用。

```sh
work/neural/bin/python -B takes.py --map Choices.json
work/neural/bin/python -B performance.py
work/neural/bin/python -B audit_release.py work/chosen
```
