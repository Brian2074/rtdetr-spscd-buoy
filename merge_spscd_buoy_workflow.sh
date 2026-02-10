#!/bin/bash

# SPSCD + SMD Buoy 資料集合併流程
# Merge SPSCD with filtered SMD Buoy data

echo "======================================"
echo "SPSCD + Buoy 資料集合併流程"
echo "SPSCD + Buoy Dataset Merge Workflow"
echo "======================================"

# 設定路徑
SPSCD_DATASET="ARG-NCTU/SPSCD_dataset"
SMD_DATASET="ARG-NCTU/SMD_dataset"
MERGED_OUTPUT="spscd_plus_buoy"
YOLO_OUTPUT="spscd_plus_buoy_yolo"
CLASSES_FILE="data/spscd_plus_buoy_classes.txt"

# Step 1: 過濾 SMD 並合併到 SPSCD
echo ""
echo "Step 1: Filtering SMD Buoy data and merging with SPSCD..."
echo "  - 只保留 SMD 中有 Buoy 的圖片"
echo "  - 排除含有 Swimming person, Flying bird/plane, Other 的圖片"
echo "  - 重新映射其他物件類別到 SPSCD 分類"
python merge_spscd_with_buoy.py \
    --spscd_path "$SPSCD_DATASET" \
    --smd_path "$SMD_DATASET" \
    --output_path "$MERGED_OUTPUT" \
    --classes_output "$CLASSES_FILE"

# 檢查是否成功
if [ $? -ne 0 ]; then
    echo "Error: Merge failed!"
    exit 1
fi

# Step 2: 轉換為 YOLO 格式
echo ""
echo "Step 2: Converting to YOLO format for RT-DETR..."
python convert_to_yolo_format.py \
    --input "$MERGED_OUTPUT" \
    --output "$YOLO_OUTPUT" \
    --classes "$CLASSES_FILE"

# 檢查是否成功
if [ $? -ne 0 ]; then
    echo "Error: YOLO conversion failed!"
    exit 1
fi

echo ""
echo "======================================"
echo "合併完成！"
echo "Merge complete!"
echo "======================================"
echo ""
echo "資料集資訊："
echo "  合併資料集: $MERGED_OUTPUT"
echo "  YOLO 格式: $YOLO_OUTPUT"
echo "  類別檔案: $CLASSES_FILE"
echo "  總類別數: 13 (SPSCD 12 類 + Buoy)"
echo ""
echo "下一步: 訓練 RT-DETR"
echo "  python train_rtdetr.py --data $YOLO_OUTPUT/dataset.yaml --epochs 300"
echo ""
echo "或使用訓練腳本："
echo "  ./train_spscd_plus_buoy.sh"
