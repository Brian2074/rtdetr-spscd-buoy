#!/bin/bash
# RT-DETR Fine-tuning Script
# 使用 base model 在新資料集上 fine-tune

# ==================== Dataset Configuration ====================
# Fine-tuning 策略（增量學習）：
# - Training: smd_buoy_only (只有 266 張 Buoy 圖片，測試小樣本學習能力)
# - Validation: spscd_only (只有 12 類，監控是否發生 catastrophic forgetting)
# - Test: spscd_plus_buoy (完整 13 類，最終評估)
DATA="finetune_dataset.yaml"
CLASSES_FILE="data/spscd_plus_buoy_classes.txt"

# ==================== Base Model Configuration ====================
# 從已訓練的 base model 開始 fine-tuning
BASE_MODEL="runs/rtdetr/spscd_base_1280_b8_e100/weights/best.pt"

# ==================== Fine-tuning Parameters ====================
EPOCHS=100                    # Fine-tuning 通常使用較少的 epochs
BATCH=8                      # 批次大小 (RTX 5090 24GB: batch 4-8)
IMGSZ=1280                   # 圖片尺寸（與 base model 訓練時相同）
WORKERS=16                   # 數據加載線程數

# Learning Rate (Fine-tuning 使用更小的學習率)
LR0=0.00001                  # 初始學習率（比訓練時小 10 倍）
LRF=0.01                     # 最終學習率系數

# Early Stopping & Checkpoints
PATIENCE=50                  # 早停耐心值
SAVE_PERIOD=10              # 每 N 個 epoch 保存一次 checkpoint

# ==================== Output Configuration ====================
PROJECT="runs/rtdetr"
NAME="spscd_smd13clsbuoy_finetuned_e${EPOCHS}"

# ==================== Hardware Configuration ====================
DEVICE="0"                   # GPU 設備 (0, 1, 或 0,1 等)
AMP="--amp"                  # 混合精度訓練 (移除此行以禁用)

# ==================== HuggingFace Configuration (可選) ====================
# 取消下面兩行的註釋以啟用 HuggingFace 自動上傳
HF_REPO="ARG-NCTU/rtdetr-${NAME}"
HF_PUSH_PERIOD=10          # 每 N 個 epoch 推送一次

# ==================== Run Fine-tuning ====================
echo "=========================================="
echo "RT-DETR Fine-tuning Configuration"
echo "=========================================="
echo "Training Data: smd_13cls_yolo (266 images, focus on Buoy class)"
echo "Validation Data: spscd_only (3,413 images, 12 classes)"
echo "Test Data: spscd_plus_buoy (1,737 images, 13 classes)"
echo "Base Model: $BASE_MODEL"
echo "Epochs: $EPOCHS"
echo "Batch Size: $BATCH"
echo "Image Size: ${IMGSZ}x${IMGSZ}"
echo "Workers: $WORKERS"
echo "Learning Rate: $LR0 (10x smaller than training)"
echo "Output: $PROJECT/$NAME"
echo "=========================================="
echo ""
echo "Experiment: Incremental learning with small dataset"
echo "  - Testing catastrophic forgetting on old 12 classes"
echo "  - Learning new Buoy class from 266 images only"
echo ""

# 檢查 base model 是否存在
if [ ! -f "$BASE_MODEL" ]; then
  echo "❌ Error: Base model not found at $BASE_MODEL"
  echo "Please train a base model first using train.sh"
  exit 1
fi

# 構建 fine-tuning 命令
CMD="python3 train_rtdetr.py \
  --data $DATA \
  --model $BASE_MODEL \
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

# 添加 HuggingFace 參數（如果設置）
if [ -n "$HF_REPO" ]; then
  CMD="$CMD --hf_repo $HF_REPO --hf_push_period $HF_PUSH_PERIOD"
  echo "HuggingFace: $HF_REPO (push every $HF_PUSH_PERIOD epochs)"
fi

echo ""
echo "Running command:"
echo "$CMD"
echo ""

# 執行 fine-tuning
eval $CMD
