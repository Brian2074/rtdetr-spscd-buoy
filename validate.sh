#!/bin/bash

# RT-DETR Validation Script
# Validates a trained model on test/validation dataset

# ==================== Configuration ====================

# Model to validate (change this to your trained model path)
MODEL="runs/rtdetr/spscd_buoy_joint_1280_b8_e100/weights/best.pt"

# Dataset configuration
DATA="smd_13cls_yolo/dataset.yaml"

# Validation split (train/val/test)
SPLIT="test"

# Validation parameters
BATCH=16
IMGSZ=1280
CONF=0.001  # Confidence threshold
IOU=0.6     # NMS IoU threshold

# Hardware parameters
DEVICE="0"
WORKERS=8

# Output configuration (optional, auto-generated if not specified)
# NAME="my_validation"
# Uncomment and set if you want a custom output name

# ==================== Run Validation ====================

echo "Starting RT-DETR validation..."
echo "Model: $MODEL"
echo "Dataset: $DATA"
echo "Split: $SPLIT"
echo ""

python3 validate_rtdetr.py \
    --model "$MODEL" \
    --data "$DATA" \
    --split "$SPLIT" \
    --batch "$BATCH" \
    --imgsz "$IMGSZ" \
    --conf "$CONF" \
    --iou "$IOU" \
    --device "$DEVICE" \
    --workers "$WORKERS"

# Uncomment to use custom name:
# python3 validate_rtdetr.py \
#     --model "$MODEL" \
#     --data "$DATA" \
#     --split "$SPLIT" \
#     --name "$NAME" \
#     --batch "$BATCH" \
#     --imgsz "$IMGSZ" \
#     --conf "$CONF" \
#     --iou "$IOU" \
#     --device "$DEVICE" \
#     --workers "$WORKERS"

echo ""
echo "Validation complete!"
echo "Check runs/detect/ for results"
