#!/bin/bash

# 訓練 SPSCD + Buoy 資料集的 RT-DETR 模型
# Train RT-DETR on SPSCD + Buoy dataset

echo "======================================"
echo "RT-DETR Training: SPSCD + Buoy"
echo "======================================"

# 設定
DATA_YAML="spscd_plus_buoy_yolo/dataset.yaml"
MODEL="rtdetr-l.pt"
EPOCHS=300
BATCH=4
IMGSZ=640
PROJECT="runs/rtdetr"
NAME="spscd_plus_buoy_300epochs"

# 檢查資料集是否存在
if [ ! -f "$DATA_YAML" ]; then
    echo "Error: Dataset YAML not found: $DATA_YAML"
    echo "Please run merge_spscd_buoy_workflow.sh first!"
    exit 1
fi

echo "Training Configuration:"
echo "  Data: $DATA_YAML"
echo "  Model: $MODEL"
echo "  Epochs: $EPOCHS"
echo "  Batch size: $BATCH"
echo "  Image size: $IMGSZ"
echo "  Output: $PROJECT/$NAME"
echo "======================================"

# 訓練
python train_rtdetr.py \
    --data "$DATA_YAML" \
    --model "$MODEL" \
    --epochs $EPOCHS \
    --batch $BATCH \
    --imgsz $IMGSZ \
    --project "$PROJECT" \
    --name "$NAME" \
    --device 0 \
    --save_period 10 \
    --patience 50

# 檢查是否成功
if [ $? -ne 0 ]; then
    echo "Error: Training failed!"
    exit 1
fi

echo ""
echo "======================================"
echo "訓練完成！"
echo "Training complete!"
echo "======================================"
echo "Best model: $PROJECT/$NAME/weights/best.pt"
echo "Last model: $PROJECT/$NAME/weights/last.pt"
echo ""
echo "執行推論："
echo "  python inference_rtdetr.py --model $PROJECT/$NAME/weights/best.pt --source your_image.jpg --save"
