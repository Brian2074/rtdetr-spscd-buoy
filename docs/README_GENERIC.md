# RT-DETR Generic Training Framework

通用的 RT-DETR 物件偵測訓練框架，支援靈活的資料集合併、過濾和訓練流程。

[English](#english) | [中文](#中文)

---

## 中文

### 📋 專案特色

- ✅ **配置驅動**: 使用 YAML 配置檔定義實驗，無需修改程式碼
- ✅ **資料集合併**: 支援多個資料集合併，自動處理類別映射
- ✅ **智慧過濾**: 根據類別條件過濾資料，只保留需要的樣本
- ✅ **一鍵執行**: 從資料準備到模型訓練的完整自動化流程
- ✅ **可重現**: 配置檔案記錄完整實驗設定，確保可重現性

### 🚀 快速開始

#### 1. 安裝依賴

```bash
pip install -r requirements_rtdetr.txt
```

#### 2. 創建實驗配置

從模板創建你的配置檔：

```bash
cp configs/experiment_template.yaml configs/my_experiment.yaml
```

編輯 `configs/my_experiment.yaml` 設定你的資料集、類別映射和訓練參數。

#### 3. 執行實驗

**方法 1: 使用 Python 腳本**
```bash
python run_experiment.py --config configs/my_experiment.yaml
```

**方法 2: 使用 Shell 腳本**
```bash
./run_workflow.sh configs/my_experiment.yaml
```

### 📁 專案結構

```
rtdetr_spscd_buoy/
├── configs/                              # 配置檔案目錄
│   ├── experiment_template.yaml          # 配置模板
│   └── spscd_plus_buoy.yaml             # SPSCD+Buoy 實驗範例
├── examples/                             # 範例配置
│   ├── README.md                         # 範例說明
│   ├── single_dataset.yaml              # 單一資料集範例
│   └── two_dataset_merge.yaml           # 雙資料集合併範例
├── data/                                 # 資料目錄
│   └── *.txt                            # 類別定義檔
├── merge_datasets.py                     # 通用資料集合併工具
├── run_experiment.py                     # 實驗執行腳本
├── run_workflow.sh                       # 工作流程腳本
├── convert_to_yolo_format.py            # YOLO 格式轉換
├── train_rtdetr.py                      # RT-DETR 訓練
├── inference_rtdetr.py                  # 推論預測
└── README.md                            # 本檔案
```

### 🎯 使用場景

#### 場景 1: 單一資料集訓練

如果你只有一個資料集，不需要合併：

```yaml
datasets:
  primary:
    name: "My Dataset"
    path: "username/my_dataset"
    keep_all: true
    classes:
      - "Class 0"
      - "Class 1"

unified_classes:
  - "Class 0"
  - "Class 1"
```

#### 場景 2: 合併兩個資料集

合併兩個資料集，並映射類別：

```yaml
datasets:
  primary:
    name: "Dataset A"
    path: "username/dataset_a"
    keep_all: true
    classes: [...]
  
  secondary:
    name: "Dataset B"
    path: "username/dataset_b"
    class_mapping:
      0: 2    # Dataset B 的 Class 0 -> 統一的 Class 2
      1: 5    # Dataset B 的 Class 1 -> 統一的 Class 5
```

#### 場景 3: 過濾特定類別

只保留包含特定類別的圖片：

```yaml
secondary:
  filter:
    mode: "include"
    target_classes: [1, 2]        # 必須包含 Class 1 或 2
    exclude_classes: [7, 8]       # 排除包含 Class 7 或 8
    require_target: true          # 強制要求包含目標類別
```

### 📝 配置檔案說明

配置檔包含五個主要部分：

#### 1. 實驗資訊
```yaml
experiment:
  name: "my_experiment"
  description: "實驗描述"
  author: "作者名稱"
  date: "2025-12-10"
```

#### 2. 資料集配置
```yaml
datasets:
  primary:              # 主要資料集（保留全部）
    name: "Dataset A"
    path: "path/to/dataset"
    keep_all: true
    classes: [...]
  
  secondary:            # 次要資料集（可選，需過濾）
    name: "Dataset B"
    path: "path/to/dataset"
    filter: {...}
    class_mapping: {...}
```

#### 3. 統一類別
```yaml
unified_classes:        # 合併後的所有類別
  - "Class 0"
  - "Class 1"
  - "Class 2"
```

#### 4. 輸出設定
```yaml
output:
  merged_dataset: "output_path"
  yolo_dataset: "output_path_yolo"
  classes_file: "data/classes.txt"
```

#### 5. 訓練參數
```yaml
training:
  model: "rtdetr-l.pt"
  epochs: 300
  batch_size: 4
  image_size: 640
  # ...更多參數
```

### 🔧 進階用法

#### 分步執行

如果你想要分步執行流程：

```bash
# 步驟 1: 只合併資料集
python merge_datasets.py --config configs/my_experiment.yaml

# 步驟 2: 只轉換格式
python convert_to_yolo_format.py --input merged_dataset --output merged_dataset_yolo --classes data/classes.txt

# 步驟 3: 只訓練模型
python train_rtdetr.py --data merged_dataset_yolo/dataset.yaml --epochs 300
```

#### 跳過特定步驟

```bash
# 跳過合併（如果已經完成）
python run_experiment.py --config configs/my_experiment.yaml --skip-merge

# 跳過合併和轉換
python run_experiment.py --config configs/my_experiment.yaml --skip-merge --skip-convert

# 只執行訓練
python run_experiment.py --config configs/my_experiment.yaml --skip-merge --skip-convert
```

### 📊 推論使用

訓練完成後執行推論：

```bash
python inference_rtdetr.py \
    --model runs/rtdetr/my_experiment/weights/best.pt \
    --source test_image.jpg \
    --conf 0.25 \
    --save
```

支援的輸入來源：
- 單張圖片: `image.jpg`
- 圖片資料夾: `path/to/images/`
- 影片: `video.mp4`
- 網路攝影機: `0`

### 📚 範例

查看 `examples/` 目錄了解更多範例：
- `single_dataset.yaml` - 單一資料集訓練
- `two_dataset_merge.yaml` - 雙資料集合併
- `spscd_plus_buoy.yaml` - SPSCD + SMD Buoy 實驗（在 `configs/` 目錄）

### 🐛 常見問題

**Q: CUDA Out of Memory?**  
A: 減少 batch size：`batch_size: 2` 或 `batch_size: 1`

**Q: 找不到資料集?**  
A: 確認 `path` 正確，支援 HuggingFace Hub ID 或本地路徑

**Q: 類別映射錯誤?**  
A: 檢查 `class_mapping` 中的 ID 是否在次要資料集的範圍內

**Q: 如何使用本地資料集?**  
A: 將 `path` 設定為本地資料集的絕對路徑

### 📄 授權

基於以下專案：
- [Ultralytics RT-DETR](https://github.com/ultralytics/ultralytics)
- HuggingFace Datasets

---

## English

### 📋 Features

- ✅ **Configuration-Driven**: Define experiments using YAML configs, no code changes needed
- ✅ **Dataset Merging**: Merge multiple datasets with automatic class mapping
- ✅ **Smart Filtering**: Filter data based on class conditions
- ✅ **One-Click Execution**: Fully automated pipeline from data prep to training
- ✅ **Reproducible**: Config files record complete experiment settings

### 🚀 Quick Start

#### 1. Install Dependencies

```bash
pip install -r requirements_rtdetr.txt
```

#### 2. Create Experiment Config

Create your config from template:

```bash
cp configs/experiment_template.yaml configs/my_experiment.yaml
```

Edit `configs/my_experiment.yaml` to set your datasets, class mappings, and training parameters.

#### 3. Run Experiment

**Method 1: Using Python Script**
```bash
python run_experiment.py --config configs/my_experiment.yaml
```

**Method 2: Using Shell Script**
```bash
./run_workflow.sh configs/my_experiment.yaml
```

### 📁 Project Structure

```
rtdetr_spscd_buoy/
├── configs/                              # Configuration files
│   ├── experiment_template.yaml          # Config template
│   └── spscd_plus_buoy.yaml             # SPSCD+Buoy example
├── examples/                             # Example configs
│   ├── README.md                         # Examples documentation
│   ├── single_dataset.yaml              # Single dataset example
│   └── two_dataset_merge.yaml           # Two dataset merge example
├── data/                                 # Data directory
│   └── *.txt                            # Class definition files
├── merge_datasets.py                     # Generic dataset merge tool
├── run_experiment.py                     # Experiment runner
├── run_workflow.sh                       # Workflow script
├── convert_to_yolo_format.py            # YOLO format converter
├── train_rtdetr.py                      # RT-DETR training
├── inference_rtdetr.py                  # Inference
└── README.md                            # This file
```

### 🎯 Use Cases

#### Case 1: Single Dataset Training

If you have one dataset without merging:

```yaml
datasets:
  primary:
    name: "My Dataset"
    path: "username/my_dataset"
    keep_all: true
    classes:
      - "Class 0"
      - "Class 1"

unified_classes:
  - "Class 0"
  - "Class 1"
```

#### Case 2: Merge Two Datasets

Merge two datasets with class mapping:

```yaml
datasets:
  primary:
    name: "Dataset A"
    path: "username/dataset_a"
    keep_all: true
    classes: [...]
  
  secondary:
    name: "Dataset B"
    path: "username/dataset_b"
    class_mapping:
      0: 2    # Dataset B Class 0 -> Unified Class 2
      1: 5    # Dataset B Class 1 -> Unified Class 5
```

#### Case 3: Filter Specific Classes

Keep only images containing specific classes:

```yaml
secondary:
  filter:
    mode: "include"
    target_classes: [1, 2]        # Must contain Class 1 or 2
    exclude_classes: [7, 8]       # Exclude images with Class 7 or 8
    require_target: true          # Enforce target class requirement
```

### 📝 Configuration File Guide

Config file contains five main sections:

#### 1. Experiment Info
```yaml
experiment:
  name: "my_experiment"
  description: "Experiment description"
  author: "Author name"
  date: "2025-12-10"
```

#### 2. Dataset Configuration
```yaml
datasets:
  primary:              # Primary dataset (keep all)
    name: "Dataset A"
    path: "path/to/dataset"
    keep_all: true
    classes: [...]
  
  secondary:            # Secondary dataset (optional, filtered)
    name: "Dataset B"
    path: "path/to/dataset"
    filter: {...}
    class_mapping: {...}
```

#### 3. Unified Classes
```yaml
unified_classes:        # All classes after merging
  - "Class 0"
  - "Class 1"
  - "Class 2"
```

#### 4. Output Settings
```yaml
output:
  merged_dataset: "output_path"
  yolo_dataset: "output_path_yolo"
  classes_file: "data/classes.txt"
```

#### 5. Training Parameters
```yaml
training:
  model: "rtdetr-l.pt"
  epochs: 300
  batch_size: 4
  image_size: 640
  # ...more parameters
```

### 🔧 Advanced Usage

#### Step-by-Step Execution

Execute pipeline steps individually:

```bash
# Step 1: Merge datasets only
python merge_datasets.py --config configs/my_experiment.yaml

# Step 2: Convert to YOLO format only
python convert_to_yolo_format.py --input merged_dataset --output merged_dataset_yolo --classes data/classes.txt

# Step 3: Train model only
python train_rtdetr.py --data merged_dataset_yolo/dataset.yaml --epochs 300
```

#### Skip Specific Steps

```bash
# Skip merge (if already done)
python run_experiment.py --config configs/my_experiment.yaml --skip-merge

# Skip merge and conversion
python run_experiment.py --config configs/my_experiment.yaml --skip-merge --skip-convert

# Training only
python run_experiment.py --config configs/my_experiment.yaml --skip-merge --skip-convert
```

### 📊 Inference

Run inference after training:

```bash
python inference_rtdetr.py \
    --model runs/rtdetr/my_experiment/weights/best.pt \
    --source test_image.jpg \
    --conf 0.25 \
    --save
```

Supported sources:
- Single image: `image.jpg`
- Image folder: `path/to/images/`
- Video: `video.mp4`
- Webcam: `0`

### 📚 Examples

Check `examples/` directory for more examples:
- `single_dataset.yaml` - Single dataset training
- `two_dataset_merge.yaml` - Two dataset merge
- `spscd_plus_buoy.yaml` - SPSCD + SMD Buoy experiment (in `configs/`)

### 🐛 Troubleshooting

**Q: CUDA Out of Memory?**  
A: Reduce batch size: `batch_size: 2` or `batch_size: 1`

**Q: Dataset not found?**  
A: Check `path` is correct, supports HuggingFace Hub ID or local path

**Q: Class mapping error?**  
A: Verify `class_mapping` IDs are within secondary dataset range

**Q: How to use local dataset?**  
A: Set `path` to absolute path of local dataset

### 📄 License

Based on:
- [Ultralytics RT-DETR](https://github.com/ultralytics/ultralytics)
- HuggingFace Datasets

---

**Created by:** ARG-NCTU  
**Updated:** December 2025
