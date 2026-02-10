# 🚀 RT-DETR Training Framework - START HERE

歡迎使用 RT-DETR 通用訓練框架！

## ⚡ 快速開始（1 分鐘）

```bash
# 1. 查看可用配置和使用說明
./demo.sh

# 2. 執行預配置的實驗
./run_workflow.sh configs/spscd_plus_buoy.yaml
```

## 📚 文檔導航

根據你的需求選擇：

| 文檔 | 適合 | 時間 |
|------|------|------|
| **[DOC_INDEX.md](DOC_INDEX.md)** | 不確定從哪開始 | 2 min |
| **[QUICKSTART.md](QUICKSTART.md)** | 想快速上手 | 5 min |
| **[README_GENERIC.md](README_GENERIC.md)** | 想了解所有功能 | 15 min |
| **[SUMMARY.md](SUMMARY.md)** | 想了解改造內容 | 5 min |

## 🎯 我想做什麼？

### → 我是新用戶，想學習怎麼用
閱讀 **[QUICKSTART.md](QUICKSTART.md)** 

### → 我想執行 SPSCD + Buoy 實驗
```bash
./run_workflow.sh configs/spscd_plus_buoy.yaml
```

### → 我想創建自己的實驗
```bash
cp configs/experiment_template.yaml configs/my_exp.yaml
# 編輯 configs/my_exp.yaml
./run_workflow.sh configs/my_exp.yaml
```

### → 我想看範例配置
查看 **[examples/](examples/)** 目錄

### → 我想了解版本變化
閱讀 **[VERSION.md](VERSION.md)**

## 📦 這個專案可以做什麼？

- ✅ 合併多個資料集並訓練 RT-DETR
- ✅ 智慧過濾資料（只保留特定類別）
- ✅ 自動類別映射和重新編號
- ✅ 配置驅動（無需修改程式碼）
- ✅ 一鍵執行完整流程
- ✅ 支援單一或多個資料集

## 🎓 推薦學習路徑

```
開始
  ↓
[1] 執行 ./demo.sh
  ↓
[2] 閱讀 QUICKSTART.md (5分鐘)
  ↓
[3] 選擇範例配置
  ↓
[4] 執行實驗
  ↓
[5] 創建自己的配置
  ↓
完成！🎉
```

## 🔧 專案結構簡覽

```
📁 rtdetr_spscd_buoy/
├── 📖 START_HERE.md          ← 你在這裡
├── 🚀 demo.sh                 ← 執行這個開始
├── 📚 DOC_INDEX.md            ← 文檔導航
├── ⚡ QUICKSTART.md           ← 快速開始
├── 📘 README_GENERIC.md       ← 完整文檔
│
├── ⚙️ configs/                ← 配置檔案
│   ├── experiment_template.yaml
│   └── spscd_plus_buoy.yaml
│
├── 📝 examples/               ← 範例配置
│   ├── single_dataset.yaml
│   └── two_dataset_merge.yaml
│
└── 🛠️ 工具腳本
    ├── run_workflow.sh        ← 主要入口
    ├── merge_datasets.py
    ├── train_rtdetr.py
    └── inference_rtdetr.py
```

## 💡 核心概念

1. **配置檔案** - 使用 YAML 定義實驗（不用改程式碼）
2. **資料集合併** - 自動合併和映射類別
3. **智慧過濾** - 只保留你需要的資料
4. **一鍵執行** - 從資料準備到訓練一次完成

## 📞 需要幫助？

1. 🎬 執行 `./demo.sh` 查看快速說明
2. 📚 查看 `DOC_INDEX.md` 找到相關文檔
3. 💡 查看 `examples/` 目錄的範例
4. 🐛 查看文檔中的 troubleshooting 部分

## ⚡ 最快速的開始方式

```bash
# 步驟 1: 查看演示
./demo.sh

# 步驟 2: 複製模板
cp configs/experiment_template.yaml configs/test.yaml

# 步驟 3: 編輯配置（改成你的資料集）
nano configs/test.yaml

# 步驟 4: 執行
./run_workflow.sh configs/test.yaml
```

---

**準備好了嗎？** 執行 `./demo.sh` 開始吧！🚀

或直接閱讀 **[QUICKSTART.md](QUICKSTART.md)** 了解更多！
