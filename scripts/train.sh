#!/bin/bash
# RT-DETR Training Script for SPSCD + Buoy Dataset
# 训练 RT-DETR 模型的脚本

# ==================== Dataset Configuration ====================
DATA="smd_13cls_yolo/dataset.yaml"
CLASSES_FILE="data/spscd_plus_buoy_classes.txt"

# ==================== Model Configuration ====================
MODEL="rtdetr-l.pt"          # rtdetr-l.pt (large) or rtdetr-x.pt (extra-large)

# ==================== Training Parameters ====================
EPOCHS=100                   # 训练轮数
BATCH=8                      # 批次大小 (RTX 5090 24GB: batch 4-8)
IMGSZ=1280                   # 图片尺寸 (1920, 1280, 或 640)
WORKERS=16                   # 数据加载线程数

# Learning Rate
LR0=0.0001                   # 初始学习率
LRF=0.01                     # 最终学习率系数

# Early Stopping & Checkpoints
PATIENCE=50                  # 早停耐心值
SAVE_PERIOD=10              # 每 N 个 epoch 保存一次 checkpoint

# ==================== Output Configuration ====================
PROJECT="runs/rtdetr"
NAME="smd_13cls_1280_b8_e${EPOCHS}"

# ==================== Hardware Configuration ====================
DEVICE="0"                   # GPU 设备 (0, 1, 或 0,1 等)
AMP="--amp"                  # 混合精度训练 (移除此行以禁用)

# ==================== HuggingFace Configuration (可选) ====================
# 取消下面两行的注释以启用 HuggingFace 自动上传
HF_REPO="ARG-NCTU/rtdetr-${NAME}"
HF_PUSH_PERIOD=10          # 每 N 个 epoch 推送一次

# ==================== Resume Training (可选) ====================
# 取消下面一行的注释以从上次 checkpoint 恢复训练
RESUME="--resume"

# ==================== Run Training ====================
echo "=========================================="
echo "RT-DETR Training Configuration"
echo "=========================================="
echo "Dataset: $DATA"
echo "Model: $MODEL"
echo "Epochs: $EPOCHS"
echo "Batch Size: $BATCH"
echo "Image Size: ${IMGSZ}x${IMGSZ}"
echo "Workers: $WORKERS"
echo "Output: $PROJECT/$NAME"
echo "=========================================="
echo ""

# 构建训练命令
CMD="python3 train_rtdetr.py \
  --data $DATA \
  --model $MODEL \
  --epochs $EPOCHS \
  --batch $BATCH \
  --imgsz $IMGSZ \
  --lr0 $LR0 \
  --lrf $LRF \
  --device $DEVICE \
  --workers $WORKERS \
  --patience $PATIENCE \
  --save_period $SAVE_PERIOD \
  --project $PROJECT \
  --name $NAME \
  $AMP"

# 添加 HuggingFace 参数（如果设置）
if [ -n "$HF_REPO" ]; then
  CMD="$CMD --hf_repo $HF_REPO --hf_push_period $HF_PUSH_PERIOD"
  echo "HuggingFace: $HF_REPO (push every $HF_PUSH_PERIOD epochs)"
fi

# 添加 Resume 参数（如果设置）
if [ -n "$RESUME" ]; then
  CMD="$CMD $RESUME"
  echo "Resume: Enabled"
fi

echo ""
echo "Running command:"
echo "$CMD"
echo ""

# 执行训练
eval $CMD
