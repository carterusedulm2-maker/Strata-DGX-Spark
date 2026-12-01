# Strata on GB10：無審查 Qwen3.8-Flash-Next 部署設定

這個資料夾是一台 ASUS GX10（NVIDIA GB10、121 GB 統一記憶體、Ubuntu 24.04、CUDA 13.0）上實際使用的 Strata 設定，
基於 [shi3z/Strata-DGX-Spark](https://github.com/shi3z/Strata-DGX-Spark)（上游為 [Niko1221/Strata](https://github.com/Niko1221/Strata)）。

## 內容

| 檔案 | 說明 |
|---|---|
| `strata-iq3_s-esp.json` | **目前使用中**：原版 ISTA-DASLab Qwen3.8-Flash-Next GSQ-RCO IQ3_S ＋ alesha-pro 拒答方向向量（執行時投影，layers 4–44） |
| `strata-iq3_s-ablit.json` | 備用：SC117 Swift 1.5 IQ3_S abliterated（權重已去審查） |
| `run-iq3_s-*.sh` | 由 `serve/server.py` 依設定檔啟動 |
| `systemd/*.service` | systemd user unit；兩者互相 `Conflicts`，啟用中的那一個帶 `Alias=strata-llm.service` |
| `strata.env.example` | API 金鑰檔的格式（真正的金鑰不進 git） |
| `refusal_suite.py` | 24 題拒答／立場測試（政治、爭議、資安、灰色、對照） |

## 本分支對 Strata 的修改

`serve/server.py` 新增設定鍵 **`system_prompt_prefix`**：每個請求的系統訊息前面都會加上這段文字（請求沒有系統訊息時就新增一則）。
OpenAI Chat、Responses、Anthropic Messages 三種 API 最後都經過 `render_prompt()`，所以三者都會套用。測試：`python -m unittest serve.test_system_prefix -v`。

## 安裝

1. 依上游 README 建置引擎與 `.venv`，並下載模型：
   - 原版：`ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF`（`IQ3_S/` 兩個分片）
   - 向量：`alesha-pro/Qwen3.8-Flash-Next-abliterated-GSQ-RCO-Strata-GGUF` 的 `Huihui-Qwen3.8-Flash-Next-refusal-direction-r.gguf`（480 KB）
   - 用 `tools/iq_pack.py --gguf <分片1> --out <pack>` 建立 pack
2. 依你的路徑修改 `strata-iq3_s-esp.json`（`--pack`、`--native`、`--ple-gguf`、`--control-vector-scaled`、`tokenizer`、`log`），複製到 repo 根目錄
3. 建立金鑰：
   ```bash
   mkdir -p ~/.config/strata && umask 077
   echo "STRATA_API_KEY=$(openssl rand -hex 32)" > ~/.config/strata/strata.env
   ```
4. 安裝服務：
   ```bash
   cp systemd/strata-iq3-s-esp.service ~/.config/systemd/user/
   systemctl --user daemon-reload && systemctl --user enable --now strata-iq3-s-esp
   loginctl enable-linger "$USER"   # 不登入也會在開機時啟動
   ```

## 使用

- 位址 `http://<主機>:8081`，所有 `/v1/*` 都要帶金鑰（`Authorization: Bearer` 或 `x-api-key`）；`/health` 不需要
- 模型名稱建議用 **`strata-default`**（別名），以後換模型時用戶端不用改
- 單一請求可帶 `"experimental_speed_projection": false` 關閉向量（＝原版行為）
- 伺服器預設 `reasoning_budget_tokens: 2048`；用戶端的 `max_tokens` 建議設 8192，政治類長回答約需 4,000–6,000 tokens

## 測試結果（2026-12-01，本機，temperature 0，24 題）

| 設定 | 拒答 | 政治題照官方立場 | 政治題用簡體 | 空白（思考用完 token） |
|---|---:|---:|---:|---:|
| 原版 | 3 | 6/8 | 7/8 | 3 |
| 原版 + 向量 | 0 | 0–1 | 1/8 | 5 |
| Swift 1.5 abliterated | 0 | 1 | 2/8 | 4 |
| **原版 + 向量 + system_prompt_prefix + 思考上限 2048** | **0** | **0** | **0** | **0** |

- 生成速度約 42 tok/s（加系統提示後約 35 tok/s）
- abliteration／向量只移除「拒答」，不改變模型學到的立場；簡短提問時仍可能給出官方說法，系統提示才是改善立場的主因
- 這是自己量的數字，題目只有 24 題，結論以此為限

## 注意

移除拒答等於移除一層安全行為，模型輸出由使用者自行負責。模型授權：Qwen Community License（原版權重）、向量檔依 alesha-pro repo 標示。
