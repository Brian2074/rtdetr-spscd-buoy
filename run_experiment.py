"""
Run Complete Experiment from YAML Configuration
從 YAML 配置執行完整實驗流程

自動執行：資料集合併 -> YOLO 轉換 -> 模型訓練
"""
import argparse
import yaml
import subprocess
import sys
from pathlib import Path

def load_config(config_path):
    """載入 YAML 配置"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def run_command(cmd, description):
    """執行命令並顯示輸出"""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    print(f"Command: {' '.join(cmd)}")
    print()
    
    result = subprocess.run(cmd, capture_output=False, text=True)
    
    if result.returncode != 0:
        print(f"\n❌ Error: {description} failed!")
        sys.exit(1)
    
    print(f"\n✓ {description} completed successfully!")
    return result

def main():
    parser = argparse.ArgumentParser(
        description='Run complete experiment from YAML config',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Experiment Pipeline:
  1. Merge datasets (with filtering and remapping)
  2. Convert to YOLO format
  3. Train RT-DETR model
  
Examples:
  # Run full experiment
  python run_experiment.py --config configs/spscd_plus_buoy.yaml
  
  # Skip merge (if already done)
  python run_experiment.py --config configs/spscd_plus_buoy.yaml --skip-merge
  
  # Skip merge and conversion
  python run_experiment.py --config configs/spscd_plus_buoy.yaml --skip-merge --skip-convert
        """
    )
    parser.add_argument('--config', type=str, required=True,
                        help='Path to YAML configuration file')
    parser.add_argument('--skip-merge', action='store_true',
                        help='Skip dataset merge step')
    parser.add_argument('--skip-convert', action='store_true',
                        help='Skip YOLO conversion step')
    parser.add_argument('--skip-train', action='store_true',
                        help='Skip training step')
    
    args = parser.parse_args()
    
    # 載入配置
    config = load_config(args.config)
    
    print("="*60)
    print("RT-DETR Experiment Pipeline")
    print("="*60)
    print(f"Experiment: {config['experiment']['name']}")
    print(f"Description: {config['experiment']['description']}")
    print(f"Config file: {args.config}")
    print("="*60)
    
    # 步驟 1: 合併資料集
    if not args.skip_merge:
        merge_cmd = [
            'python', 'merge_datasets.py',
            '--config', args.config
        ]
        run_command(merge_cmd, "Step 1: Merge Datasets")
    else:
        print("\n⊳ Skipping dataset merge step")
    
    # 步驟 2: 轉換為 YOLO 格式
    if not args.skip_convert:
        output_config = config['output']
        convert_cmd = [
            'python', 'convert_to_yolo_format.py',
            '--input', output_config['merged_dataset'],
            '--output', output_config['yolo_dataset'],
            '--classes', output_config['classes_file']
        ]
        run_command(convert_cmd, "Step 2: Convert to YOLO Format")
    else:
        print("\n⊳ Skipping YOLO conversion step")
    
    # 步驟 3: 訓練模型
    if not args.skip_train:
        output_config = config['output']
        training_config = config['training']
        
        train_cmd = [
            'python', 'train_rtdetr.py',
            '--data', f"{output_config['yolo_dataset']}/dataset.yaml",
            '--model', training_config['model'],
            '--epochs', str(training_config['epochs']),
            '--batch', str(training_config['batch_size']),
            '--imgsz', str(training_config['image_size']),
            '--lr0', str(training_config['learning_rate']['initial']),
            '--lrf', str(training_config['learning_rate']['final_ratio']),
            '--patience', str(training_config['patience']),
            '--save_period', str(training_config['save_period']),
            '--device', str(training_config['device']),
            '--workers', str(training_config['workers']),
            '--project', training_config['project'],
            '--name', training_config['run_name']
        ]
        
        # Add validation period if specified
        if 'val_period' in training_config:
            train_cmd.extend(['--val_period', str(training_config['val_period'])])
        
        # Add HuggingFace parameters if enabled
        if 'huggingface' in training_config and training_config['huggingface'].get('enabled', False):
            hf_config = training_config['huggingface']
            train_cmd.extend(['--hf_repo', hf_config['repo_id']])
            train_cmd.extend(['--hf_push_period', str(hf_config.get('push_period', 10))])
            if hf_config.get('private', False):
                train_cmd.append('--hf_private')
            # Token is read from HUGGINGFACE_TOKEN environment variable automatically
        
        run_command(train_cmd, "Step 3: Train RT-DETR Model")
    else:
        print("\n⊳ Skipping training step")
    
    # 完成
    print("\n" + "="*60)
    print("🎉 Experiment Pipeline Complete!")
    print("="*60)
    
    if not args.skip_train:
        training_config = config['training']
        best_model = f"{training_config['project']}/{training_config['run_name']}/weights/best.pt"
        print(f"\nBest model: {best_model}")
        print("\nRun inference:")
        print(f"  python inference_rtdetr.py --model {best_model} --source your_image.jpg --save")

if __name__ == '__main__':
    main()
