# 📚 Documentation Index

歡迎使用 RT-DETR Generic Training Framework！以下是完整的文檔索引。

## 🚀 開始使用

| 文檔 | 說明 | 適合對象 |
|------|------|---------|
| **[QUICKSTART.md](QUICKSTART.md)** | 5分鐘快速開始指南 | 所有新用戶 ⭐ |
| **[README_GENERIC.md](README_GENERIC.md)** | 通用框架完整文檔 | 詳細了解功能 |
| **[examples/README.md](examples/README.md)** | 配置範例說明 | 學習如何配置 |

## 📖 參考文檔

| 文檔 | 說明 |
|------|------|
| **[VERSION.md](VERSION.md)** | 版本歷史和遷移指南 |
| **[README.md](README.md)** | 原始 SPSCD+Buoy 實驗文檔 |
| **[CATEGORY_MAPPING.md](CATEGORY_MAPPING.md)** | SPSCD+Buoy 類別映射說明 |

## 🗂️ 配置檔案

| 檔案 | 說明 |
|------|------|
| `configs/experiment_template.yaml` | 配置檔模板（複製後修改） |
| `configs/spscd_plus_buoy.yaml` | SPSCD+Buoy 實驗配置 |
| `examples/single_dataset.yaml` | 單一資料集範例 |
| `examples/two_dataset_merge.yaml` | 雙資料集合併範例 |

## 🛠️ 主要工具

| 工具 | 說明 | 使用時機 |
|------|------|---------|
| `run_workflow.sh` | 一鍵執行完整流程 | 大多數情況 ⭐ |
| `run_experiment.py` | Python 實驗執行器 | 需要更多控制 |
| `merge_datasets.py` | 資料集合併工具 | 只合併資料集 |
| `train_rtdetr.py` | 訓練腳本 | 只訓練模型 |
| `inference_rtdetr.py` | 推論腳本 | 模型預測 |

## 📊 決策流程圖

```
開始
  │
  ├─ 我是新用戶
  │   └─> 閱讀 QUICKSTART.md
  │
  ├─ 我想了解所有功能
  │   └─> 閱讀 README_GENERIC.md
  │
  ├─ 我想看範例
  │   └─> 查看 examples/README.md
  │
  ├─ 我要執行 SPSCD+Buoy 實驗
  │   └─> 使用 configs/spscd_plus_buoy.yaml
  │       └─> ./run_workflow.sh configs/spscd_plus_buoy.yaml
  │
  └─ 我要開始新實驗
      └─> 複製模板: cp configs/experiment_template.yaml configs/my_exp.yaml
          └─> 編輯配置檔
              └─> ./run_workflow.sh configs/my_exp.yaml
```

## 🎯 常見任務快速參考

### 任務 1: 執行完整實驗
```bash
./run_workflow.sh configs/my_experiment.yaml
```

### 任務 2: 只合併資料集
```bash
python merge_datasets.py --config configs/my_experiment.yaml
```

### 任務 3: 只訓練模型（資料已準備好）
```bash
python train_rtdetr.py --data dataset_yolo/dataset.yaml --epochs 300
```

### 任務 4: 推論預測
```bash
python inference_rtdetr.py \
    --model runs/rtdetr/experiment/weights/best.pt \
    --source test.jpg \
    --save
```

### 任務 5: 跳過已完成的步驟
```bash
./run_workflow.sh configs/my_experiment.yaml --skip-merge --skip-convert
```

## 🔍 尋找特定資訊

### 我想知道...

- **如何配置資料集？** → [README_GENERIC.md - Dataset Configuration](README_GENERIC.md#2-資料集配置)
- **如何設定過濾條件？** → [examples/two_dataset_merge.yaml](examples/two_dataset_merge.yaml)
- **如何映射類別？** → [README_GENERIC.md - Use Cases](README_GENERIC.md#場景-2-合併兩個資料集)
- **訓練參數怎麼調？** → [README_GENERIC.md - Training Configuration](README_GENERIC.md#5-訓練參數)
- **遇到錯誤怎麼辦？** → [README_GENERIC.md - Troubleshooting](README_GENERIC.md#-常見問題)
- **原始版本在哪？** → [VERSION.md](VERSION.md)

## 📁 專案結構總覽

```
rtdetr_spscd_buoy/
├── 📚 文檔
│   ├── QUICKSTART.md              ⭐ 開始這裡
│   ├── README_GENERIC.md          完整文檔
│   ├── README.md                  原始文檔
│   ├── VERSION.md                 版本歷史
│   ├── CATEGORY_MAPPING.md        類別映射
│   └── DOC_INDEX.md               本檔案
│
├── ⚙️ 配置
│   ├── configs/
│   │   ├── experiment_template.yaml
│   │   └── spscd_plus_buoy.yaml
│   └── examples/
│       ├── README.md
│       ├── single_dataset.yaml
│       └── two_dataset_merge.yaml
│
├── 🛠️ 工具（v2.0 通用版本）
│   ├── run_workflow.sh            ⭐ 一鍵執行
│   ├── run_experiment.py          實驗執行器
│   ├── merge_datasets.py          通用合併工具
│   ├── train_rtdetr.py            訓練腳本
│   ├── inference_rtdetr.py        推論腳本
│   └── convert_to_yolo_format.py  格式轉換
│
├── 🔧 工具（v1.0 原始版本）
│   ├── merge_spscd_with_buoy.py
│   ├── merge_spscd_buoy_workflow.sh
│   └── train_spscd_plus_buoy.sh
│
└── 📦 其他
    ├── requirements_rtdetr.txt    依賴套件
    └── data/                      資料目錄
```

## 💡 學習路徑建議

### 路徑 1: 快速實戰（30 分鐘）
1. 閱讀 `QUICKSTART.md` (5 min)
2. 選擇一個範例配置 (5 min)
3. 執行實驗 (20 min)

### 路徑 2: 深入理解（2 小時）
1. 閱讀 `README_GENERIC.md` (30 min)
2. 研究 `examples/` 中的範例 (30 min)
3. 創建自己的配置並執行 (1 hour)

### 路徑 3: 完整掌握（4 小時）
1. 完成路徑 2 (2 hours)
2. 閱讀原始碼理解實現 (1 hour)
3. 自訂功能和擴展 (1 hour)

## 🆘 需要幫助？

1. **查看文檔**: 先查看相關文檔
2. **檢查範例**: 查看 `examples/` 目錄
3. **查看錯誤**: 閱讀錯誤訊息和 troubleshooting
4. **查看版本**: 確認你使用的是正確版本

---

**快速開始**: [QUICKSTART.md](QUICKSTART.md) ⭐  
**完整文檔**: [README_GENERIC.md](README_GENERIC.md)

Happy Training! 🚀
