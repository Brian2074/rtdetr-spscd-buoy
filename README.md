# RT-DETR Training for SPSCD + Buoy Dataset

使用 Ultralytics RT-DETR 訓練 SPSCD 資料集並加入 SMD 的 Buoy 資料

## 📋 專案說明

本專案從 SMD 資料集中篩選出包含 Buoy（浮標）的圖片，並與 SPSCD 資料集合併，使用 RT-DETR 進行物件偵測訓練。採用 **YAML 配置驅動** 的通用化設計，可靈活應用於其他資料集合併場景。

### 資料集整合策略

1. **SPSCD 資料集**：保留所有原始資料（12 個船隻類別）
2. **SMD 資料集**：
   - 只選取包含 **Buoy** 的圖片
   - 圖片中的其他物件必須能對應到 SPSCD 的 12 個類別
   - 排除包含 Swimming person、Flying bird/plane、Other 的圖片

### 類別對應關係

參考 [docs/CATEGORY_MAPPING.md](docs/CATEGORY_MAPPING.md) 查看完整的類別對應表。

#### SMD → SPSCD 類別映射：
- Ferry → Medium Ferry (Cat. ID 9)
- Vessel/ship → Large Passenger Ship (Cat. ID 4)
- Speed boat → High Speed Craft (Cat. ID 11)
- Boat → Small Fishing Boat (Cat. ID 1)
- Kayak → Small Craft (Cat. ID 0)
- Sail boat → Sailing Boat (Cat. ID 5)
- **Buoy → Buoy (Cat. ID 12)** ← 新增類別

### 最終類別（13 個）

```
0: Small Craft
1: Small Fishing Boat
2: Small Passenger Ship
3: Fishing Trawler
4: Large Passenger Ship
5: Sailing Boat
6: Speed Craft
7: Motorboat
8: Pleasure Yacht
9: Medium Ferry
10: Large Ferry
11: High Speed Craft
12: Buoy  ← 新增
```

## 🚀 快速開始

### 環境需求

- Python 3.8+
- CUDA 11.8+ (建議使用 GPU)
- 16GB+ GPU 記憶體（推薦 RTX 4090 / RTX 5090）
- Mixed Precision (AMP) 自動啟用以加速訓練

### 安裝依賴

```bash
pip install -r requirements_rtdetr.txt
```

### 設定 HuggingFace Token（可選，用於自動上傳）

```bash
# 在 ~/.bashrc 或 ~/.zshrc 中添加
export HUGGINGFACE_TOKEN='hf_your_token_here'
source ~/.bashrc
```

### 完整流程

#### 方法 1: 一鍵執行（推薦）
```bash
# 1. 合併資料集（使用 YAML 配置）
python3 merge_datasets.py --config configs/spscd_plus_buoy.yaml

# 2. 轉換為 YOLO 格式
python3 convert_to_yolo_format.py \
    --input spscd_plus_buoy \
    --output spscd_plus_buoy_yolo \
    --classes data/spscd_plus_buoy_classes.txt

# 3. 訓練模型
./scripts/train.sh
```

#### 方法 2: 舊版分步執行

**步驟 1: 合併資料集（YAML 配置驅動）**
```bash
python3 merge_datasets.py --config configs/spscd_plus_buoy.yaml
```

**步驟 2: 轉換為 YOLO 格式**
```bash
python3 convert_to_yolo_format.py \
    --input spscd_plus_buoy \
    --output spscd_plus_buoy_yolo \
    --classes data/spscd_plus_buoy_classes.txt
```

**步驟 3: 訓練 RT-DETR（使用訓練腳本）**
```bash
# 編輯 scripts/train.sh 調整參數，然後執行
./scripts/train.sh

# 或直接使用 Python 命令
python3 train_rtdetr.py \
    --data spscd_plus_buoy_yolo/dataset.yaml \
    --model rtdetr-l.pt \
    --epochs 100 \
    --batch 4 \
    --imgsz 1280 \
    --workers 16 \
    --project runs/rtdetr \
    --name spscd_buoy_experiment \
    --hf_repo your-username/rtdetr-spscd-buoy \
    --hf_push_period 10
```

**步驟 4: 執行推論**
```bash
python inference_rtdetr.py \
    --model runs/rtdetr/spscd_plus_buoy_300epochs/weights/best.pt \
    --source your_image.jpg \
    --conf 0.25 \
    --save
```

## 📁 檔案結構

```
rtdetr_spscd_buoy/
├── README.md                          # 本說明文件
├── requirements_rtdetr.txt            # Python 依賴套件
├── docs/                              # 文檔目錄
│   ├── CATEGORY_MAPPING.md            # 類別對應詳細說明
│   ├── QUICKSTART.md                  # 快速開始指南
│   └── HUGGINGFACE_GUIDE.md           # HuggingFace 整合說明
├── scripts/                           # 腳本目錄
│   ├── train.sh                       # 訓練腳本
│   ├── validate.sh                    # 驗證腳本
│   └── finetune.sh                    # 微調腳本
├── configs/
│   └── spscd_plus_buoy.yaml          # 資料集合併配置（YAML 驅動）
├── data/
│   ├── spscd_plus_buoy_classes.txt   # 類別定義（13 類）
│   └── unified_classes.txt           # 統一類別定義
├── merge_datasets.py                 # 通用資料集合併工具（YAML 配置）
├── convert_to_yolo_format.py         # HuggingFace → YOLO 格式轉換
├── train_rtdetr.py                   # RT-DETR 訓練主程式
├── inference_rtdetr.py               # RT-DETR 推論主程式
└── runs/                             # 訓練輸出目錄
    └── rtdetr/
        └── <experiment_name>/
            ├── weights/
            │   ├── best.pt           # 最佳模型
            │   └── last.pt           # 最後模型
            ├── results.csv           # 訓練指標
            ├── results.png           # 訓練曲線
            └── README.md             # 模型說明（自動生成）
```

## 🎯 訓練參數說明

### train.sh 腳本參數

編輯 [scripts/train.sh](scripts/train.sh) 調整以下參數：

```bash
# 模型配置
MODEL="rtdetr-l.pt"          # rtdetr-l (large) 或 rtdetr-x (extra-large)

# 訓練參數
EPOCHS=100                   # 訓練輪數
BATCH=4                      # 批次大小（依據 GPU 記憶體調整）
IMGSZ=1280                   # 圖片尺寸（1920/1280/640）
WORKERS=16                   # 數據加載線程數

# 學習率
LR0=0.0001                   # 初始學習率
LRF=0.01                     # 最終學習率系數

# HuggingFace 自動上傳（可選）
HF_REPO="username/repo-name" # 取消註解以啟用
HF_PUSH_PERIOD=10            # 每 N 個 epoch 推送一次

# 混合精度
AMP="--amp"                  # 自動啟用（提升速度）
```

### 基本參數
### Python 命令行參數
- `--data`: 資料集 YAML 配置檔路徑
- `--model`: RT-DETR 模型變體（`rtdetr-l.pt` 或 `rtdetr-x.pt`）
- `--epochs`: 訓練輪數（預設 100）
- `--batch`: Batch size（預設 4）
- `--imgsz`: 輸入影像大小（預設 1280，僅支援正方形）
- `--workers`: 數據加載線程數（預設 16）
- `--amp` / `--no-amp`: 啟用/禁用混合精度（預設啟用）

### HuggingFace 整合
- `--hf_repo`: HuggingFace 倉庫 ID（格式：username/repo-name）
- `--hf_push_period`: 每 N 個 epoch 推送模型（預設 10）
- `--hf_private`: 設為私有倉庫

**注意**：訓練時會自動：
- 每 N 個 epoch 推送模型 checkpoint
- 訓練完成後上傳完整結果（曲線圖、混淆矩陣、README 等）
- README 包含訓練時間、性能指標等完整資訊

### 進階參數
- `--lr0`: 初始學習率（預設 1e-4）
- `--lrf`: 最終學習率比例（預設 0.01）
- `--patience`: Early stopping 耐心值（預設 50）
- `--save_period`: 儲存 checkpoint 間隔（預設 10 epochs）

## 📊 資料統計

### 合併後的資料集規模

執行 `merge_datasets.py` 後：

**SPSCD（12 類船隻）：**
- Train: 11,943 images
- Validation: 3,413 images  
- Test: 1,707 images

**SMD Buoy 篩選結果：**
- 原始包含 Buoy 圖片：1,110 (train) + 280 (val) + 160 (test)
- 過濾後保留：266 (train) + 58 (val) + 30 (test)
- 保留率：~24%（排除含有不可對應類別的圖片）

**最終合併資料集（13 類）：**
- Train: 12,209 images
- Validation: 3,471 images
- Test: 1,737 images

## 🏆 訓練結果

### 最佳模型性能（100 epochs, 1280×1280, batch 4）

- **mAP50**: 0.9925 (99.25%)
- **mAP50-95**: 0.8596 (85.96%)
- **訓練時長**: 35h 26m（RTX 5090 24GB, AMP enabled）
- **每 epoch 平均**: 21.3 分鐘

詳細結果請查看：[HuggingFace Model Card](https://huggingface.co/ARG-NCTU/rtdetr-spscd_buoy_joint_1280_b4_e100)

## 📈 訓練監控

訓練過程中：
- ✅ 每個 epoch 自動驗證
- ✅ 自動保存 best.pt 和 last.pt
- ✅ 生成訓練曲線（loss, mAP, precision, recall）
- ✅ （可選）自動推送到 HuggingFace
- ✅ 記錄完整訓練時間

訓練指標保存在 `results.csv`，包含：
- GIoU Loss, Classification Loss, L1 Loss
- Precision, Recall, mAP50, mAP50-95
- Learning rates

## 📊 資料統計（舊版說明）

執行舊版 `merge_spscd_with_buoy.py` 時會顯示：
- SMD 資料集中有多少圖片包含 Buoy
- 其中多少圖片因包含不可對應的物件而被排除
- 最終保留多少張圖片
- 每個類別的實例數量統計

## 🔍 推論參數

```bash
python inference_rtdetr.py \
    --model <模型路徑> \
    --source <輸入來源> \
    --conf 0.25 \          # 信心度閾值
    --iou 0.45 \           # NMS IoU 閾值
    --save \               # 儲存結果
    --show                 # 顯示結果
```

輸入來源支援：
- 單張圖片：`image.jpg`
- 資料夾：`path/to/images/`
- 影片：`video.mp4`
- Webcam：`0`

## 📈 輸出結果

訓練完成後的檔案位置：
- 最佳模型：`runs/rtdetr/<name>/weights/best.pt`
- 最後模型：`runs/rtdetr/<name>/weights/last.pt`
- 訓練曲線：`runs/rtdetr/<name>/results.png`
- 訓練指標：`runs/rtdetr/<name>/results.csv`
- 混淆矩陣：`runs/rtdetr/<name>/confusion_matrix.png`
- 性能曲線：`runs/rtdetr/<name>/BoxF1_curve.png` 等
- 驗證結果：`runs/rtdetr/<name>/val_batch*_pred.jpg`
- 模型說明：`runs/rtdetr/<name>/README.md`（自動生成，包含訓練時間）

## 🔄 恢復訓練

訓練腳本支持自動檢測並恢復訓練：

```bash
# 運行相同的訓練命令，會自動詢問是否恢復
./scripts/train.sh

# 或強制恢復
./scripts/train.sh  # 在 train.sh 中設置 RESUME="--resume"
```

## 🐛 常見問題

### 1. CUDA Out of Memory
減少 batch size 或圖片尺寸：
```bash
# 方法 1: 減少 batch size
BATCH=2 ./scripts/train.sh

# 方法 2: 減少圖片尺寸
IMGSZ=640 ./scripts/train.sh

# 方法 3: 兩者都調整
BATCH=2 IMGSZ=640 ./scripts/train.sh
```

### 2. 圖片尺寸警告
RT-DETR 訓練模式只支持正方形圖片（如 1280×1280）。如果指定兩個值（如 1920 1280），
會自動使用第一個值（1920）並 padding 成正方形。

### 3. 訓練速度慢
- ✅ 確認已啟用混合精度（AMP）：預設已啟用
- ✅ 增加 workers 數量：預設 16，可根據 CPU 核心數調整
- ✅ 使用較小的圖片尺寸：1280 比 1920 快約 2 倍

### 4. HuggingFace 上傳失敗
```bash
# 確認 token 已設置
echo $HUGGINGFACE_TOKEN

# 如果未設置，添加到 ~/.bashrc
export HUGGINGFACE_TOKEN='hf_your_token_here'
source ~/.bashrc
```

### 5. 資料集未找到
確認資料集已下載並放在正確位置：
```bash
# 檢查資料集路徑
ls -la /home/jetseaai/.cache/huggingface/datasets/

# 如果未下載，會在第一次運行時自動下載
python merge_datasets.py --config configs/spscd_plus_buoy.yaml
```

### 6. 繼續訓練失敗
確認 checkpoint 路徑正確：
```bash
# 檢查 checkpoint 是否存在
ls -la runs/rtdetr/spscd_buoy_joint_1280_b4_e100/weights/last.pt

# 使用絕對路徑
RESUME="/home/jetseaai/rtdetr_spscd_buoy/runs/rtdetr/spscd_buoy_joint_1280_b4_e100/weights/last.pt" ./scripts/train.sh
```

### 7. Buoy 類別無資料
確認 SMD 資料集的 `target_classes` 使用字串而非整數：
```yaml
# ✅ 正確
smd:
  target_classes: ["Buoy"]
  
# ❌ 錯誤
smd:
  target_classes: [0]
```

### 8. 類別不匹配
確認使用正確的類別檔案：
```bash
# 檢查類別定義
cat data/spscd_plus_buoy_classes.txt
```

## 📝 授權與引用

本專案基於：
- [Ultralytics RT-DETR](https://github.com/ultralytics/ultralytics)
- SPSCD Dataset (ARG-NCTU)
- SMD Dataset (ARG-NCTU)

## 🤝 貢獻

歡迎提交 Issue 或 Pull Request！

---

**Created by:** ARG-NCTU  
**Date:** December 2025
