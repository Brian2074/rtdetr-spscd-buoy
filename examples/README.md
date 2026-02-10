# Example Configuration Files

本目錄包含各種實驗的配置檔案範例。

## 📋 可用範例

### 1. SPSCD + Buoy 實驗
**檔案**: `spscd_plus_buoy.yaml` (已在 `configs/` 目錄)

整合 SPSCD 船隻資料集與 SMD 浮標資料的範例。

### 2. 雙資料集合併範例
**檔案**: `two_dataset_merge.yaml`

展示如何合併兩個資料集，包含：
- 類別過濾
- 類別映射
- 條件式保留資料

### 3. 單一資料集訓練範例
**檔案**: `single_dataset.yaml`

只使用單一資料集進行訓練的簡單配置。

## 🚀 使用方式

1. **複製模板**
   ```bash
   cp configs/experiment_template.yaml configs/my_experiment.yaml
   ```

2. **編輯配置**
   根據你的需求修改 `my_experiment.yaml`

3. **執行實驗**
   ```bash
   python run_experiment.py --config configs/my_experiment.yaml
   ```
   
   或使用腳本：
   ```bash
   ./run_workflow.sh configs/my_experiment.yaml
   ```

## 📝 配置檔案結構

```yaml
experiment:          # 實驗基本資訊
  name: "..."
  description: "..."

datasets:            # 資料集配置
  primary:           # 主要資料集（保留全部）
    name: "..."
    path: "..."
    classes: [...]
  
  secondary:         # 次要資料集（需過濾）
    name: "..."
    path: "..."
    filter:          # 過濾條件
      target_classes: [...]
      exclude_classes: [...]
    class_mapping:   # 類別映射
      0: 5
      1: 12

unified_classes:     # 合併後的統一類別
  - "Class 0"
  - "Class 1"

output:              # 輸出路徑
  merged_dataset: "..."
  yolo_dataset: "..."
  classes_file: "..."

training:            # 訓練參數
  model: "rtdetr-l.pt"
  epochs: 300
  batch_size: 4
  # ...更多參數

inference:           # 推論參數
  confidence: 0.25
  iou: 0.45
```

## 💡 提示

- 使用有意義的實驗名稱
- 詳細記錄實驗描述
- 保留配置檔案以便重現實驗
- 可以在 `configs/` 目錄建立子目錄來組織不同專案的配置
