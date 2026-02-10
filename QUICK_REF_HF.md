# Quick Reference: Validation & HuggingFace

## ⚠️ 重要提醒

**HuggingFace Token**: 應該已經設定在 `~/.bashrc` 中，不需要在命令行或配置檔中指定！

```bash
# 檢查 token 是否已設定
echo $HUGGINGFACE_TOKEN

# 如果未設定，添加到 ~/.bashrc
echo 'export HUGGINGFACE_TOKEN="hf_your_token_here"' >> ~/.bashrc
source ~/.bashrc
```

## 🚀 快速啟用

### 定期驗證

在配置檔中：
```yaml
training:
  val_period: 5  # 每 5 個 epoch 驗證
```

或命令行：
```bash
python train_rtdetr.py --val_period 5 ...
```

### HuggingFace 推送

在配置檔中：
```yaml
training:
  huggingface:
    enabled: true
    repo_id: "username/repo-name"
    push_period: 10
    # Token 自動從 HUGGINGFACE_TOKEN 環境變數讀取
```

或命令行（token 已在 ~/.bashrc 設定）：
```bash
python train_rtdetr.py --hf_repo "username/repo-name" --hf_push_period 10 ...
```

## 📝 參數對照表

| 功能 | 配置檔參數 | 命令行參數 | 預設值 |
|------|-----------|-----------|--------|
| 定期驗證 | `val_period` | `--val_period` | 0 (停用) |
| HF 儲存庫 | `huggingface.repo_id` | `--hf_repo` | None |
| HF 推送頻率 | `huggingface.push_period` | `--hf_push_period` | 10 |
| HF 私有 | `huggingface.private` | `--hf_private` | False |

**注意**: HF Token 自動從 `HUGGINGFACE_TOKEN` 環境變數讀取（已設定在 ~/.bashrc）

## 🎯 常用組合

### 完整監控（推薦）
```bash
# Token 已在 ~/.bashrc 設定，直接執行即可
python train_rtdetr.py \
    --data dataset.yaml \
    --epochs 300 \
    --val_period 5 \
    --hf_repo "username/my-model" \
    --hf_push_period 20
```

### 只驗證不推送
```bash
python train_rtdetr.py \
    --data dataset.yaml \
    --epochs 300 \
    --val_period 10
```

### 快速實驗
```bash
python train_rtdetr.py \
    --data dataset.yaml \
    --epochs 50 \
    --val_period 2 \
    --hf_repo "username/test-model" \
    --hf_push_period 5
```

## 📊 輸出示例

### 驗證輸出
```
============================================================
Epoch 5/300 completed
============================================================
📊 Running validation (every 5 epochs)...
✓ Validation Results - mAP50: 0.7234, mAP50-95: 0.5678
```

### HuggingFace 推送
```
🤗 Pushing to HuggingFace (every 10 epochs)...
📤 Uploading best.pt to HuggingFace...
✓ Successfully pushed to HuggingFace
```

## ⚡ 完整範例命令

```bash
# 完整的訓練命令（包含所有新功能）
# Token 已設定在 ~/.bashrc，直接使用即可

python train_rtdetr.py \
    --data spscd_plus_buoy_yolo/dataset.yaml \
    --model rtdetr-l.pt \
    --epochs 300 \
    --batch 4 \
    --imgsz 640 \
    --val_period 5 \
    --hf_repo "myusername/ship-detection" \
    --hf_push_period 20 \
    --project runs/rtdetr \
    --name my_experiment
```

詳細說明請參考: [HUGGINGFACE_GUIDE.md](HUGGINGFACE_GUIDE.md)
