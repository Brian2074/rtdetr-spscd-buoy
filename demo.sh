#!/bin/bash

# Demo Script - RT-DETR Generic Framework
# 展示如何使用新的通用框架

echo "======================================"
echo "RT-DETR Generic Framework Demo"
echo "======================================"
echo ""

# 檢查是否安裝依賴
echo "Step 1: Checking dependencies..."
if ! python -c "import yaml" 2>/dev/null; then
    echo "⚠️  PyYAML not installed. Installing dependencies..."
    pip install -r requirements_rtdetr.txt
else
    echo "✓ Dependencies installed"
fi
echo ""

# 顯示可用的配置檔
echo "Step 2: Available configurations:"
echo ""
if [ -d "configs" ]; then
    echo "📁 configs/"
    for file in configs/*.yaml; do
        if [ -f "$file" ]; then
            exp_name=$(grep -A 1 "^experiment:" "$file" | grep "name:" | sed 's/.*name: *"\?\([^"]*\)"\?.*/\1/')
            echo "  ├─ $(basename $file)"
            echo "  │  └─ Experiment: $exp_name"
        fi
    done
fi
echo ""

if [ -d "examples" ]; then
    echo "📁 examples/"
    for file in examples/*.yaml; do
        if [ -f "$file" ]; then
            exp_name=$(grep -A 1 "^experiment:" "$file" | grep "name:" | sed 's/.*name: *"\?\([^"]*\)"\?.*/\1/')
            echo "  ├─ $(basename $file)"
            echo "  │  └─ Experiment: $exp_name"
        fi
    done
fi
echo ""

# 使用說明
echo "======================================"
echo "Quick Start Commands"
echo "======================================"
echo ""
echo "1️⃣  Run SPSCD + Buoy experiment (pre-configured):"
echo "   ./run_workflow.sh configs/spscd_plus_buoy.yaml"
echo ""
echo "2️⃣  Create your own experiment:"
echo "   cp configs/experiment_template.yaml configs/my_exp.yaml"
echo "   # Edit configs/my_exp.yaml"
echo "   ./run_workflow.sh configs/my_exp.yaml"
echo ""
echo "3️⃣  Run with skipping steps:"
echo "   ./run_workflow.sh configs/my_exp.yaml --skip-merge"
echo ""
echo "4️⃣  Manual step-by-step:"
echo "   python merge_datasets.py --config configs/my_exp.yaml"
echo "   python convert_to_yolo_format.py --input merged_dataset --output merged_yolo --classes data/classes.txt"
echo "   python train_rtdetr.py --data merged_yolo/dataset.yaml"
echo ""
echo "======================================"
echo "Documentation"
echo "======================================"
echo ""
echo "📚 DOC_INDEX.md      - Documentation index"
echo "🚀 QUICKSTART.md     - 5-minute quick start guide"
echo "📖 README_GENERIC.md - Complete framework documentation"
echo "📝 examples/README.md - Configuration examples"
echo ""
echo "======================================"
echo "Ready to start! 🎉"
echo "======================================"
