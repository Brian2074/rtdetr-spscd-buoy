# HuggingFace Integration & Periodic Validation Guide

本指南說明如何使用定期驗證和 HuggingFace 自動推送功能。

## 🎯 新增功能

### 1. 定期驗證 (Periodic Validation)
在訓練過程中每隔 N 個 epoch 自動執行驗證，監控模型表現。

### 2. HuggingFace 自動推送
訓練過程中自動將模型上傳到 HuggingFace Hub，方便版本管理和分享。

## 📊 定期驗證

### 啟用方式

**方法 1: 在配置檔中設定**
```yaml
training:
  val_period: 5  # 每 5 個 epoch 執行一次驗證
```

**方法 2: 命令行參數**
```bash
python train_rtdetr.py \
    --data dataset.yaml \
    --epochs 300 \
    --val_period 5
```

### 設定選項

- `val_period: 0` - 停用定期驗證（僅在訓練結束後驗證）
- `val_period: 5` - 每 5 個 epoch 驗證一次
- `val_period: 10` - 每 10 個 epoch 驗證一次

### 輸出示例

```
============================================================
Epoch 5/300 completed
============================================================

📊 Running validation (every 5 epochs)...
✓ Validation Results - mAP50: 0.7234, mAP50-95: 0.5678

============================================================
Epoch 10/300 completed
============================================================

📊 Running validation (every 5 epochs)...
✓ Validation Results - mAP50: 0.7456, mAP50-95: 0.5891
```

訓練結束後會顯示完整的驗證歷史：

```
📊 Validation Results Summary:
Epoch      mAP50      mAP50-95  
------------------------------
5          0.7234     0.5678    
10         0.7456     0.5891    
15         0.7612     0.6023    
```

## 🤗 HuggingFace 整合

### 前置準備

1. **註冊 HuggingFace 帳號**: https://huggingface.co/join

2. **建立 Access Token**:
   - 前往 https://huggingface.co/settings/tokens
   - 點擊 "New token"
   - 選擇 "Write" 權限
   - 複製 token

3. **設定環境變數** (必須):
   ```bash
   # 編輯 ~/.bashrc (或 ~/.zshrc)
   echo 'export HUGGINGFACE_TOKEN="hf_your_token_here"' >> ~/.bashrc
   source ~/.bashrc
   
   # 驗證設定
   echo $HUGGINGFACE_TOKEN
   ```
   
   ⚠️ **重要**: Token 已設定在環境變數中，不要在命令行或配置檔中明確指定！

### 啟用方式

**方法 1: 在配置檔中設定**

編輯 `configs/your_experiment.yaml`:

```yaml
training:
  # ... 其他訓練參數 ...
  
  huggingface:
    enabled: true                       # 啟用 HuggingFace 推送
    repo_id: "username/repo-name"       # 你的儲存庫 ID
    push_period: 10                     # 每 10 個 epoch 推送
    private: false                      # 公開儲存庫
    # Token 自動從 HUGGINGFACE_TOKEN 環境變數讀取（已設定在 ~/.bashrc）
```

然後執行：
```bash
python run_experiment.py --config configs/your_experiment.yaml
```

**方法 2: 命令行參數**

```bash
# Token 自動從環境變數讀取，不需要指定
python train_rtdetr.py \
    --data dataset.yaml \
    --epochs 300 \
    --hf_repo "username/repo-name" \
    --hf_push_period 10
```

### 參數說明

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `--hf_repo` | HuggingFace 儲存庫 ID (例如: `username/model-name`) | None (停用) |
| `--hf_push_period` | 每 N 個 epoch 推送一次 | 10 |
| `--hf_private` | 建立私有儲存庫 | False (公開) |

**注意**: Token 自動從 `HUGGINGFACE_TOKEN` 環境變數讀取，無需在命令行指定。

### 推送內容

每次推送時會上傳：
- `best.pt` - 目前最佳模型
- `last.pt` - 最新的模型 checkpoint

訓練結束後會額外上傳：
- `results.csv` - 完整訓練結果
- `args.yaml` - 訓練配置

### 輸出示例

```
============================================================
Epoch 10/300 completed
============================================================

🤗 Pushing to HuggingFace (every 10 epochs)...
✓ Repository ready: https://huggingface.co/username/repo-name
📤 Uploading best.pt to HuggingFace...
✓ Successfully pushed to HuggingFace: https://huggingface.co/username/repo-name
📤 Uploading last.pt to HuggingFace...
✓ Successfully pushed to HuggingFace: https://huggingface.co/username/repo-name
```

訓練結束：
```
🤗 Final push to HuggingFace...
✓ Successfully pushed to HuggingFace: https://huggingface.co/username/repo-name
✓ Training artifacts uploaded to: https://huggingface.co/username/repo-name
```

## 📝 完整範例

### 範例 1: 啟用所有功能

```yaml
# configs/my_experiment.yaml
training:
  model: "rtdetr-l.pt"
  epochs: 300
  batch_size: 4
  
  val_period: 5                         # 每 5 個 epoch 驗證
  
  huggingface:
    enabled: true
    repo_id: "myusername/ship-detection-rtdetr"
    push_period: 20                     # 每 20 個 epoch 推送
    private: false
    # Token 自動從 HUGGINGFACE_TOKEN 環境變數讀取
```

執行：
```bash
# HUGGINGFACE_TOKEN 已經設定在 ~/.bashrc，直接執行即可
python run_experiment.py --config configs/my_experiment.yaml
```

### 範例 2: 只啟用定期驗證

```yaml
training:
  val_period: 10                        # 每 10 個 epoch 驗證
  
  huggingface:
    enabled: false                      # 不推送到 HuggingFace
```

### 範例 3: 命令行混合使用

```bash
# Token 已在 ~/.bashrc 設定，直接使用即可
python train_rtdetr.py \
    --data spscd_plus_buoy_yolo/dataset.yaml \
    --epochs 300 \
    --batch 4 \
    --val_period 5 \
    --hf_repo "username/my-model" \
    --hf_push_period 15
```

## 🔧 進階設定

### 私有儲存庫

如果你想建立私有儲存庫：

```yaml
huggingface:
  enabled: true
  repo_id: "username/private-model"
  private: true                         # 設為私有
```

或命令行：
```bash
python train_rtdetr.py \
    --hf_repo "username/private-model" \
    --hf_private
```

### 不同的推送頻率

根據訓練時長調整：

- **短期訓練** (< 100 epochs): `push_period: 5`
- **中期訓練** (100-300 epochs): `push_period: 10-20`
- **長期訓練** (> 300 epochs): `push_period: 20-50`

### 驗證頻率建議

- **快速疊代**: `val_period: 1` (每個 epoch)
- **一般訓練**: `val_period: 5-10`
- **長期訓練**: `val_period: 10-20`

## 🐛 故障排除

### HuggingFace Token 錯誤

```
⚠️  Warning: HUGGINGFACE_TOKEN environment variable not set.
```

**解決方法**:
Token 應該已經設定在 `~/.bashrc` 或 `~/.zshrc` 中：

```bash
# 檢查是否已設定
echo $HUGGINGFACE_TOKEN

# 如果沒有，添加到 ~/.bashrc
echo 'export HUGGINGFACE_TOKEN="hf_your_token_here"' >> ~/.bashrc
source ~/.bashrc

# 再次驗證
echo $HUGGINGFACE_TOKEN
```

**安全提示**: 
- ✅ 將 token 設定在 `~/.bashrc` 中（推薦）
- ✅ 確保 `~/.bashrc` 權限正確：`chmod 600 ~/.bashrc`
- ❌ 不要在命令行歷史中留下 token
- ❌ 不要將 token 寫在配置檔或程式碼中
- ❌ 不要將包含 token 的檔案提交到 git

### 推送失敗

```
❌ Error pushing to HuggingFace: ...
```

**可能原因**:
1. Token 權限不足（需要 Write 權限）
2. 儲存庫名稱格式錯誤（應為 `username/repo-name`）
3. 網路連線問題

**解決方法**:
- 檢查 token 權限
- 確認儲存庫 ID 格式正確
- 檢查網路連線

### 驗證失敗

```
⚠️  Validation failed: ...
```

這通常不會中斷訓練，會繼續執行。檢查：
- 資料集路徑是否正確
- 驗證集是否存在

## 📊 查看結果

### 本地結果

```
runs/rtdetr/your_experiment/
├── weights/
│   ├── best.pt
│   └── last.pt
├── results.csv          # 完整訓練日誌
├── results.png          # 訓練曲線圖
└── args.yaml            # 訓練配置
```

### HuggingFace 結果

訪問: `https://huggingface.co/username/repo-name`

你會看到：
- 模型檔案 (`best.pt`, `last.pt`)
- 訓練結果 (`results.csv`)
- 配置檔案 (`args.yaml`)
- 自動生成的 Model Card

## 💡 最佳實踐

1. **Token 管理**
   ```bash
   # 將 token 永久設定在 ~/.bashrc
   echo 'export HUGGINGFACE_TOKEN="hf_your_token"' >> ~/.bashrc
   source ~/.bashrc
   
   # 確保檔案權限安全
   chmod 600 ~/.bashrc
   ```
   
   ⚠️ **永遠不要**將 token 明確寫在：
   - 命令行參數中
   - 配置檔案中
   - 程式碼中
   - Git 提交中

2. **合理設定推送頻率**
   - 避免太頻繁（浪費網路和儲存空間）
   - 避免太少（可能錯過重要的 checkpoint）

3. **定期驗證監控過擬合**
   - 觀察 validation mAP 是否持續提升
   - 如果 validation 下降但 training 上升，可能過擬合

4. **命名儲存庫**
   - 使用有意義的名稱：`ship-detection-rtdetr-v1`
   - 包含資料集資訊：`spscd-buoy-rtdetr`
   - 包含版本號方便管理

5. **備份重要模型**
   - HuggingFace 可作為雲端備份
   - 本地也保留一份最佳模型

## 🎓 範例工作流程

```bash
# 1. 確認 HuggingFace token 已設定（應該已在 ~/.bashrc）
echo $HUGGINGFACE_TOKEN  # 應該顯示 hf_xxxxx

# 2. 如果未設定，添加到 ~/.bashrc
# echo 'export HUGGINGFACE_TOKEN="hf_your_token_here"' >> ~/.bashrc
# source ~/.bashrc

# 3. 編輯配置檔
cp configs/experiment_template.yaml configs/my_ship_detection.yaml
# 編輯 my_ship_detection.yaml，啟用 HuggingFace 和定期驗證

# 4. 執行訓練（token 自動從環境變數讀取）
./run_workflow.sh configs/my_ship_detection.yaml

# 5. 監控訓練（另一個終端）
watch -n 30 tail -n 50 runs/rtdetr/my_experiment/results.csv

# 6. 查看 HuggingFace 儲存庫
# 訪問 https://huggingface.co/username/repo-name
```

---

**需要幫助？** 查看主文檔或提出 issue！
