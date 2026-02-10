#!/bin/bash

# Generic RT-DETR Training Workflow Script
# 通用 RT-DETR 訓練流程腳本
#
# Usage:
#   ./run_workflow.sh <config_file> [options]
#
# Examples:
#   ./run_workflow.sh configs/spscd_plus_buoy.yaml
#   ./run_workflow.sh configs/my_experiment.yaml --skip-merge

CONFIG_FILE="$1"

# 檢查是否提供配置文件
if [ -z "$CONFIG_FILE" ]; then
    echo "Error: No configuration file provided!"
    echo ""
    echo "Usage: $0 <config_file> [options]"
    echo ""
    echo "Examples:"
    echo "  $0 configs/spscd_plus_buoy.yaml"
    echo "  $0 configs/my_experiment.yaml --skip-merge"
    echo ""
    exit 1
fi

# 檢查配置文件是否存在
if [ ! -f "$CONFIG_FILE" ]; then
    echo "Error: Configuration file not found: $CONFIG_FILE"
    exit 1
fi

# 移除第一個參數（配置文件），保留其他選項
shift
EXTRA_ARGS="$@"

echo "======================================"
echo "RT-DETR Training Workflow"
echo "======================================"
echo "Config: $CONFIG_FILE"
echo "Extra args: $EXTRA_ARGS"
echo "======================================"

# 執行完整流程
python run_experiment.py --config "$CONFIG_FILE" $EXTRA_ARGS

# 檢查是否成功
if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Workflow failed!"
    exit 1
fi

echo ""
echo "======================================"
echo "✓ Workflow completed successfully!"
echo "======================================"
