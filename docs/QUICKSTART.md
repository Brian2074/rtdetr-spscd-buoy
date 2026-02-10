# Quick Start Guide - RT-DETR Generic Training Framework

快速開始指南 - 5 分鐘內開始你的第一個實驗

## 🎯 情境選擇

根據你的需求選擇相應的情境：

### 情境 A: 我有一個資料集，想直接訓練
👉 [跳到情境 A](#情境-a-單一資料集訓練)

### 情境 B: 我有兩個資料集，想合併後訓練
👉 [跳到情境 B](#情境-b-合併兩個資料集)

### 情境 C: 我想重現 SPSCD + Buoy 實驗
👉 [跳到情境 C](#情境-c-spscd--buoy-實驗)

---

## 情境 A: 單一資料集訓練

### 步驟 1: 創建配置檔

```bash
cp examples/single_dataset.yaml configs/my_dataset.yaml
```

### 步驟 2: 編輯配置檔

使用編輯器打開 `configs/my_dataset.yaml`，修改：

```yaml
experiment:
  name: "my_first_experiment"  # 改成你的實驗名稱

datasets:
  primary:
    path: "YOUR_USERNAME/YOUR_DATASET"  # 改成你的資料集路徑
    classes:  # 改成你的類別
      - "Class A"
      - "Class B"
      - "Class C"

unified_classes:  # 和 primary.classes 相同
  - "Class A"
  - "Class B"
  - "Class C"
```

### 步驟 3: 執行

```bash
./run_workflow.sh configs/my_dataset.yaml
```

完成！🎉

---

## 情境 B: 合併兩個資料集

### 步驟 1: 創建配置檔

```bash
cp examples/two_dataset_merge.yaml configs/my_merge.yaml
```

### 步驟 2: 編輯配置檔

```yaml
datasets:
  primary:
    path: "USERNAME/DATASET_A"  # 第一個資料集
    classes:
      - "Cat"
      - "Dog"
  
  secondary:
    path: "USERNAME/DATASET_B"  # 第二個資料集
    classes:
      - "Animal1"
      - "Animal2"
    
    # 類別映射：secondary -> unified
    class_mapping:
      0: 0    # Animal1 -> Cat
      1: 1    # Animal2 -> Dog

unified_classes:
  - "Cat"
  - "Dog"
```

### 步驟 3: （可選）設定過濾條件

如果你想過濾特定類別：

```yaml
secondary:
  filter:
    target_classes: [1]         # 只要包含 class 1
    exclude_classes: [5, 6]     # 排除包含 class 5 或 6
    require_target: true        # 必須包含 target_classes
```

### 步驟 4: 執行

```bash
./run_workflow.sh configs/my_merge.yaml
```

完成！🎉

---

## 情境 C: SPSCD + Buoy 實驗

這是預先配置好的實驗，直接執行即可：

```bash
./run_workflow.sh configs/spscd_plus_buoy.yaml
```

完成！🎉

---

## 📊 查看結果

訓練完成後，你可以在以下位置找到結果：

```
runs/rtdetr/<你的實驗名稱>/
├── weights/
│   ├── best.pt       # 最佳模型
│   └── last.pt       # 最後一次的模型
├── results.png       # 訓練曲線
└── val_batch*.jpg    # 驗證結果視覺化
```

## 🔮 執行推論

使用訓練好的模型進行預測：

```bash
python inference_rtdetr.py \
    --model runs/rtdetr/<你的實驗名稱>/weights/best.pt \
    --source your_image.jpg \
    --save
```

---

## 🛠️ 進階選項

### 只合併資料集，不訓練

```bash
python merge_datasets.py --config configs/my_experiment.yaml
```

### 跳過已完成的步驟

```bash
# 跳過合併（如果已經執行過）
./run_workflow.sh configs/my_experiment.yaml --skip-merge

# 只執行訓練
./run_workflow.sh configs/my_experiment.yaml --skip-merge --skip-convert
```

### 調整訓練參數

編輯配置檔中的 `training` 部分：

```yaml
training:
  epochs: 100          # 減少訓練輪數（更快）
  batch_size: 2        # 減少 batch（如果顯存不足）
  model: "rtdetr-x.pt" # 使用更大的模型
```

---

## ❓ 遇到問題？

### 錯誤：找不到資料集

確認 `path` 設定正確：
- HuggingFace Hub: `"username/dataset"`
- 本地路徑: `"/absolute/path/to/dataset"`

### 錯誤：CUDA Out of Memory

減少 batch size：
```yaml
training:
  batch_size: 2  # 或 1
```

### 錯誤：類別映射錯誤

確認 `class_mapping` 的 key 在次要資料集的類別範圍內。

---

## 📚 更多資訊

- 完整文檔: [README_GENERIC.md](README_GENERIC.md)
- 配置範例: [examples/](examples/)
- 原始 SPSCD+Buoy 實驗: [README.md](README.md)

---

需要幫助？查看 [examples/README.md](examples/README.md) 了解更多範例！
