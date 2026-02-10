# RT-DETR Training Framework - Version History

## 版本說明

### v2.0 - Generic Framework (Current)

**新功能：**
- ✅ YAML 配置驅動的實驗系統
- ✅ 通用資料集合併工具 (`merge_datasets.py`)
- ✅ 完整自動化流程 (`run_experiment.py`)
- ✅ 多種使用範例和模板
- ✅ 詳細的文檔和快速開始指南

**主要檔案：**
- `merge_datasets.py` - 通用合併工具（取代 `merge_spscd_with_buoy.py`）
- `run_experiment.py` - 實驗執行器
- `run_workflow.sh` - 工作流程腳本
- `configs/` - 配置檔目錄
- `examples/` - 範例配置

**文檔：**
- `README_GENERIC.md` - 通用框架完整文檔
- `QUICKSTART.md` - 5 分鐘快速開始指南
- `examples/README.md` - 範例說明

**向後兼容：**
- 保留原始的 `merge_spscd_with_buoy.py` 和相關腳本
- 提供 `configs/spscd_plus_buoy.yaml` 來重現原始實驗

### v1.0 - SPSCD + Buoy Specific

**原始功能：**
- SPSCD 與 SMD Buoy 資料集合併
- 固定的類別映射和過濾規則
- RT-DETR 訓練流程

**主要檔案：**
- `merge_spscd_with_buoy.py` - SPSCD+Buoy 專用合併
- `merge_spscd_buoy_workflow.sh` - SPSCD+Buoy 工作流程
- `train_spscd_plus_buoy.sh` - SPSCD+Buoy 訓練腳本

**文檔：**
- `README.md` - 原始文檔（保留）
- `CATEGORY_MAPPING.md` - 類別映射說明

---

## 使用建議

### 新用戶

**推薦使用 v2.0 Generic Framework：**

1. 閱讀 `QUICKSTART.md` 快速開始
2. 查看 `examples/` 目錄的範例
3. 使用 `run_workflow.sh` 執行實驗

```bash
cp configs/experiment_template.yaml configs/my_experiment.yaml
# 編輯 configs/my_experiment.yaml
./run_workflow.sh configs/my_experiment.yaml
```

### 重現 SPSCD + Buoy 實驗

**使用預先配置好的配置檔：**

```bash
./run_workflow.sh configs/spscd_plus_buoy.yaml
```

或使用原始的 v1.0 腳本：

```bash
./merge_spscd_buoy_workflow.sh
./train_spscd_plus_buoy.sh
```

---

## 功能對照表

| 功能 | v1.0 (Specific) | v2.0 (Generic) |
|------|-----------------|----------------|
| 資料集合併 | ✅ 固定 SPSCD+Buoy | ✅ 任意資料集組合 |
| 類別映射 | ✅ 硬編碼 | ✅ YAML 配置 |
| 過濾條件 | ✅ 固定規則 | ✅ 靈活配置 |
| 配置檔支援 | ❌ | ✅ |
| 一鍵執行 | ✅ Shell 腳本 | ✅ Python + Shell |
| 範例和模板 | ❌ | ✅ |
| 文檔完整度 | 基本 | 詳細 |
| 可擴展性 | 低 | 高 |

---

## 遷移指南

### 從 v1.0 遷移到 v2.0

如果你之前使用 `merge_spscd_with_buoy.py`，現在可以使用配置檔：

**舊方式 (v1.0):**
```bash
python merge_spscd_with_buoy.py \
    --spscd_path ARG-NCTU/SPSCD_dataset \
    --smd_path ARG-NCTU/SMD_dataset \
    --output_path spscd_plus_buoy
```

**新方式 (v2.0):**
```bash
python merge_datasets.py --config configs/spscd_plus_buoy.yaml
```

或直接使用完整流程：
```bash
./run_workflow.sh configs/spscd_plus_buoy.yaml
```

---

**最後更新**: 2025-12-10
