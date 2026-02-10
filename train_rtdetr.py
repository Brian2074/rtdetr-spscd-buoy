"""
Train RT-DETR model using Ultralytics on the merged dataset
with HuggingFace integration and periodic validation
"""
import argparse
import torch
from ultralytics import RTDETR
from pathlib import Path
import yaml
import os
from huggingface_hub import HfApi, create_repo
import shutil
import time
try:
    import pynvml
    PYNVML_AVAILABLE = True
except ImportError:
    PYNVML_AVAILABLE = False
    print("⚠️  pynvml not available. Install with: pip install nvidia-ml-py3")


class GPUMonitor:
    """Monitor GPU usage during training"""
    
    def __init__(self, device='0'):
        self.enabled = PYNVML_AVAILABLE
        self.device_id = 0
        
        if self.enabled:
            try:
                pynvml.nvmlInit()
                # Parse device string (e.g., '0' or '0,1')
                self.device_id = int(device.split(',')[0]) if device != 'cpu' else 0
                self.handle = pynvml.nvmlDeviceGetHandleByIndex(self.device_id)
                device_name = pynvml.nvmlDeviceGetName(self.handle)
                print(f"✓ GPU monitoring enabled for device {self.device_id}: {device_name}")
            except Exception as e:
                print(f"⚠️  Failed to initialize GPU monitoring: {e}")
                self.enabled = False
    
    def get_stats(self):
        """Get current GPU statistics"""
        if not self.enabled:
            return None
        
        try:
            # Memory info
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(self.handle)
            mem_used_mb = mem_info.used / 1024**2
            mem_total_mb = mem_info.total / 1024**2
            mem_percent = (mem_info.used / mem_info.total) * 100
            
            # GPU utilization
            util = pynvml.nvmlDeviceGetUtilizationRates(self.handle)
            gpu_util = util.gpu
            
            # Temperature
            try:
                temp = pynvml.nvmlDeviceGetTemperature(self.handle, pynvml.NVML_TEMPERATURE_GPU)
            except:
                temp = 0
            
            # Power usage
            try:
                power_mw = pynvml.nvmlDeviceGetPowerUsage(self.handle)
                power_w = power_mw / 1000
            except:
                power_w = 0
            
            return {
                'gpu_util': gpu_util,
                'mem_used_mb': mem_used_mb,
                'mem_total_mb': mem_total_mb,
                'mem_percent': mem_percent,
                'temperature': temp,
                'power_w': power_w
            }
        except Exception as e:
            print(f"⚠️  Error reading GPU stats: {e}")
            return None
    
    def log_stats(self, prefix=""):
        """Print GPU statistics"""
        stats = self.get_stats()
        if stats:
            print(f"{prefix}GPU: {stats['gpu_util']:.1f}% | "
                  f"VRAM: {stats['mem_used_mb']:.0f}/{stats['mem_total_mb']:.0f}MB ({stats['mem_percent']:.1f}%) | "
                  f"Temp: {stats['temperature']}°C | "
                  f"Power: {stats['power_w']:.1f}W")
        return stats
    
    def __del__(self):
        if self.enabled:
            try:
                pynvml.nvmlShutdown()
            except:
                pass


def parse_args():
    parser = argparse.ArgumentParser(description='Train RT-DETR model with merged dataset')
    
    # Dataset parameters
    parser.add_argument('--data', type=str, default='merged_dataset_yolo/dataset.yaml',
                        help='Path to dataset YAML file')
    
    # Model parameters
    parser.add_argument('--model', type=str, default='rtdetr-l.pt',
                        help='RT-DETR model variant (rtdetr-l.pt, rtdetr-x.pt) or path to custom model weights')
    
    # Training parameters
    parser.add_argument('--epochs', type=int, default=300,
                        help='Number of training epochs')
    parser.add_argument('--batch', type=int, default=4,
                        help='Batch size')
    parser.add_argument('--imgsz', type=int, nargs='+', default=[640],
                        help='Image size (single value for square, or two values [width height] for rectangle)')
    parser.add_argument('--lr0', type=float, default=1e-4,
                        help='Initial learning rate')
    parser.add_argument('--lrf', type=float, default=0.01,
                        help='Final learning rate (lr0 * lrf)')
    
    # Output parameters
    parser.add_argument('--project', type=str, default='runs/rtdetr',
                        help='Project name for saving results')
    parser.add_argument('--name', type=str, default='merged_dataset',
                        help='Experiment name')
    parser.add_argument('--exist_ok', action='store_true',
                        help='Overwrite existing experiment')
    
    # Hardware parameters
    parser.add_argument('--device', type=str, default='0',
                        help='CUDA device, i.e. 0 or 0,1,2,3 or cpu')
    parser.add_argument('--workers', type=int, default=16,
                        help='Number of worker threads for data loading')
    parser.add_argument('--amp', action='store_true', default=True,
                        help='Enable Automatic Mixed Precision (AMP) training for faster speed and lower memory usage')
    parser.add_argument('--no-amp', dest='amp', action='store_false',
                        help='Disable AMP training')
    
    # Other parameters
    parser.add_argument('--resume', action='store_true',
                        help='Resume training from last checkpoint')
    parser.add_argument('--pretrained', type=str, default=None,
                        help='Path to pretrained model weights')
    parser.add_argument('--patience', type=int, default=50,
                        help='Early stopping patience (epochs)')
    parser.add_argument('--save_period', type=int, default=10,
                        help='Save checkpoint every x epochs')
    
    # HuggingFace parameters
    parser.add_argument('--hf_repo', type=str, default=None,
                        help='HuggingFace repository ID (e.g., username/repo-name). Token will be read from HUGGINGFACE_TOKEN env variable')
    parser.add_argument('--hf_push_period', type=int, default=10,
                        help='Push to HuggingFace every x epochs (only if --hf_repo is set)')
    parser.add_argument('--hf_private', action='store_true',
                        help='Make HuggingFace repository private')
    
    return parser.parse_args()

def push_to_huggingface(model_path, repo_id, commit_message="Update model", private=False):
    """
    Push model checkpoint to HuggingFace Hub
    
    Args:
        model_path: Path to model weights
        repo_id: HuggingFace repository ID (username/repo-name)
        commit_message: Commit message
        private: Whether to make repo private
    
    Note:
        Token is automatically read from HF_TOKEN environment variable
    """
    try:
        # Get token from environment variable
        token = os.environ.get('HUGGINGFACE_TOKEN')
        
        if token is None:
            print("⚠️  Warning: HUGGINGFACE_TOKEN environment variable not set. Please set it in your ~/.bashrc or ~/.zshrc")
            print("    Example: export HUGGINGFACE_TOKEN='hf_your_token_here'")
            return False
        
        api = HfApi()
        
        # Create repo if it doesn't exist
        try:
            create_repo(repo_id, token=token, private=private, exist_ok=True, repo_type="model")
            print(f"✓ Repository ready: https://huggingface.co/{repo_id}")
        except Exception as e:
            print(f"Repository creation/check: {e}")
        
        # Upload model file
        model_path = Path(model_path)
        if not model_path.exists():
            print(f"⚠️  Model file not found: {model_path}")
            return False
        
        print(f"📤 Uploading {model_path.name} to HuggingFace...")
        api.upload_file(
            path_or_fileobj=str(model_path),
            path_in_repo=model_path.name,
            repo_id=repo_id,
            token=token,
            commit_message=commit_message,
        )
        
        print(f"✓ Successfully pushed to HuggingFace: https://huggingface.co/{repo_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error pushing to HuggingFace: {e}")
        return False


def setup_callbacks(args, model, gpu_monitor=None):
    """
    Setup training callbacks for HuggingFace pushing and GPU monitoring
    """
    from ultralytics.utils.callbacks import default_callbacks
    
    # Enable TensorBoard logging
    try:
        from torch.utils.tensorboard import SummaryWriter
        # Ultralytics will auto-detect and use TensorBoard if available
        print("✓ TensorBoard logging enabled")
    except ImportError:
        print("⚠️  TensorBoard not available (install: pip install tensorboard)")
    
    # Store epoch counter and GPU stats
    callback_state = {
        'current_epoch': 0,
        'gpu_stats_log': []
    }
    
    def on_train_epoch_end(trainer):
        """Callback executed at the end of each training epoch"""
        callback_state['current_epoch'] = trainer.epoch + 1
        current_epoch = callback_state['current_epoch']
        
        # Log GPU stats
        if gpu_monitor:
            print(f"\n📊 Epoch {current_epoch} GPU Stats:")
            stats = gpu_monitor.log_stats(prefix="   ")
            if stats:
                stats['epoch'] = current_epoch
                callback_state['gpu_stats_log'].append(stats)
                
                # Write to CSV log
                run_dir = Path(args.project) / args.name
                gpu_log_file = run_dir / 'gpu_stats.csv'
                
                # Create header if new file
                if not gpu_log_file.exists():
                    with open(gpu_log_file, 'w') as f:
                        f.write('epoch,gpu_util,mem_used_mb,mem_total_mb,mem_percent,temperature,power_w\n')
                
                # Append stats
                with open(gpu_log_file, 'a') as f:
                    f.write(f"{current_epoch},{stats['gpu_util']:.2f},{stats['mem_used_mb']:.2f},"
                           f"{stats['mem_total_mb']:.2f},{stats['mem_percent']:.2f},"
                           f"{stats['temperature']},{stats['power_w']:.2f}\n")
        
        # Periodic HuggingFace push (只上传模型，减少耗时)
        if args.hf_repo and args.hf_push_period > 0 and current_epoch % args.hf_push_period == 0:
            print(f"🤗 Pushing models to HuggingFace (epoch {current_epoch})...")
            
            try:
                api = HfApi()
                token = os.environ.get('HUGGINGFACE_TOKEN')
                run_dir = Path(args.project) / args.name
                
                # Ensure repository exists (create if needed)
                try:
                    from huggingface_hub import create_repo
                    create_repo(args.hf_repo, token=token, private=args.hf_private, exist_ok=True, repo_type="model")
                except Exception as e:
                    # Repo might already exist, continue anyway
                    pass
                
                # 只上传模型权重，其他文件留到训练结束
                best_model = run_dir / 'weights' / 'best.pt'
                last_model = run_dir / 'weights' / 'last.pt'
                
                uploaded = 0
                if best_model.exists():
                    api.upload_file(
                        path_or_fileobj=str(best_model),
                        path_in_repo='best.pt',
                        repo_id=args.hf_repo,
                        token=token,
                        commit_message=f"Epoch {current_epoch}"
                    )
                    uploaded += 1
                
                if last_model.exists():
                    api.upload_file(
                        path_or_fileobj=str(last_model),
                        path_in_repo='last.pt',
                        repo_id=args.hf_repo,
                        token=token,
                        commit_message=f"Epoch {current_epoch}"
                    )
                    uploaded += 1
                
                if uploaded > 0:
                    print(f"✓ Uploaded {uploaded} model(s)")
                    
            except Exception as e:
                print(f"⚠️  HF upload failed: {e}")
    
    # Add callback
    model.add_callback('on_train_epoch_end', on_train_epoch_end)
    
    return callback_state


def main():
    args = parse_args()
    
    # Process imgsz parameter
    if len(args.imgsz) == 1:
        imgsz_value = args.imgsz[0]  # Single value for square
        imgsz_display = f"{imgsz_value}×{imgsz_value}"
    elif len(args.imgsz) == 2:
        imgsz_value = tuple(args.imgsz)  # Two values for rectangle
        imgsz_display = f"{args.imgsz[0]}×{args.imgsz[1]}"
    else:
        print(f"Error: --imgsz accepts 1 or 2 values, got {len(args.imgsz)}")
        return
    
    # Check for resume checkpoint (auto-detect)
    resume_checkpoint = None
    potential_checkpoint = Path(args.project) / args.name / 'weights' / 'last.pt'
    
    if potential_checkpoint.exists():
        if args.resume:
            # User explicitly requested resume
            resume_checkpoint = str(potential_checkpoint)
            print(f"✓ Found checkpoint: {resume_checkpoint}")
            print(f"✓ Resuming training from checkpoint")
        else:
            # Auto-detect: ask user
            print(f"\n{'='*60}")
            print(f"⚠️  Found existing checkpoint: {potential_checkpoint}")
            print(f"{'='*60}")
            try:
                response = input("Resume training from this checkpoint? [Y/n]: ").strip().lower()
                if response in ['', 'y', 'yes']:
                    resume_checkpoint = str(potential_checkpoint)
                    args.resume = True
                    print(f"✓ Resuming training from checkpoint")
                else:
                    print(f"✓ Starting new training (checkpoint will be overwritten)")
                    args.resume = False
            except (EOFError, KeyboardInterrupt):
                print(f"\n✓ Starting new training (checkpoint will be overwritten)")
                args.resume = False
    elif args.resume:
        print(f"Warning: --resume specified but no checkpoint found at {potential_checkpoint}")
        print("Starting training from scratch...")
        args.resume = False
    
    # Check if dataset YAML exists
    if not Path(args.data).exists():
        print(f"Error: Dataset YAML file not found: {args.data}")
        print("Please run convert_to_yolo_format.py first to convert the dataset.")
        return
    
    # Load dataset config to verify
    with open(args.data, 'r') as f:
        data_config = yaml.safe_load(f)
    
    print("="*60)
    print("RT-DETR Training Configuration")
    print("="*60)
    print(f"Dataset: {args.data}")
    print(f"Number of classes: {data_config.get('nc', 'Unknown')}")
    print(f"Classes: {data_config.get('names', 'Unknown')}")
    print(f"Model: {args.model}")
    print(f"Epochs: {args.epochs}")
    print(f"Batch size: {args.batch}")
    print(f"Image size: {imgsz_display}")
    print(f"Device: {args.device}")
    print(f"Workers: {args.workers}")
    print(f"Mixed Precision (AMP): {'Enabled' if args.amp else 'Disabled'}")
    print(f"Output: {args.project}/{args.name}")
    print(f"\nHuggingFace:")
    if args.hf_repo:
        print(f"  Repository: {args.hf_repo}")
        print(f"  Push period: Every {args.hf_push_period} epochs")
        print(f"  Private: {args.hf_private}")
        print(f"  Token: Read from HUGGINGFACE_TOKEN env variable")
    else:
        print(f"  HuggingFace push: Disabled (use --hf_repo to enable)")
    print("="*60)
    
    # Initialize GPU monitor
    gpu_monitor = GPUMonitor(device=args.device)
    if gpu_monitor.enabled:
        print("\n📊 Initial GPU Status:")
        gpu_monitor.log_stats(prefix="   ")
    
    # Load model
    print(f"\nLoading model: {args.model}")
    if args.resume and resume_checkpoint:
        print(f"Resuming from checkpoint: {resume_checkpoint}")
        model = RTDETR(resume_checkpoint)
    elif args.pretrained:
        print(f"Loading pretrained weights from: {args.pretrained}")
        model = RTDETR(args.pretrained)
    else:
        model = RTDETR(args.model)
    
    # Setup callbacks for periodic validation and HuggingFace pushing
    callback_state = setup_callbacks(args, model, gpu_monitor)
    
    # Start training
    print("\nStarting training...")
    
    # Record training start time
    import time
    import datetime
    training_start_time = time.time()
    training_start_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"Training started at: {training_start_str}")
    
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=imgsz_value,
        lr0=args.lr0,
        lrf=args.lrf,
        device=args.device,
        workers=args.workers,
        project=args.project,
        name=args.name,
        exist_ok=args.exist_ok,
        resume=args.resume and resume_checkpoint is not None,
        patience=args.patience,
        save_period=args.save_period,
        val=True,  # Validate every epoch
        amp=args.amp,  # Enable/disable Automatic Mixed Precision
        plots=True,
        verbose=True,
    )
    
    # Calculate training duration
    training_end_time = time.time()
    training_end_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    training_duration_seconds = int(training_end_time - training_start_time)
    training_hours = training_duration_seconds // 3600
    training_minutes = (training_duration_seconds % 3600) // 60
    training_seconds = training_duration_seconds % 60
    training_duration_str = f"{training_hours}h {training_minutes}m {training_seconds}s"
    
    print("\n" + "="*60)
    print("Training complete!")
    print("="*60)
    print(f"Start time: {training_start_str}")
    print(f"End time: {training_end_str}")
    print(f"Total training time: {training_duration_str}")
    print(f"Best model saved to: {args.project}/{args.name}/weights/best.pt")
    print(f"Last model saved to: {args.project}/{args.name}/weights/last.pt")
    
    # Final validation on test set
    print("\nValidating on test set...")
    metrics = model.val(
        split='test',
        project='runs/detect',
        name=f'{args.name}_test_val'  # Use experiment name for validation folder
    )
    print(f"Test mAP50: {metrics.box.map50:.4f}")
    print(f"Test mAP50-95: {metrics.box.map:.4f}")
    
    # Final push to HuggingFace
    if args.hf_repo:
        print("\n🤗 Final push to HuggingFace...")
        best_model = Path(args.project) / args.name / 'weights' / 'best.pt'
        if best_model.exists():
            push_to_huggingface(
                best_model,
                args.hf_repo,
                "Final model - training complete",
                args.hf_private
            )
        
        # Upload comprehensive training artifacts
        try:
            api = HfApi()
            token = os.environ.get('HUGGINGFACE_TOKEN')
            run_dir = Path(args.project) / args.name
            
            # Upload dataset configuration file
            dataset_yaml_path = Path(args.data)
            if dataset_yaml_path.exists():
                try:
                    api.upload_file(
                        path_or_fileobj=str(dataset_yaml_path),
                        path_in_repo='dataset.yaml',
                        repo_id=args.hf_repo,
                        token=token,
                        commit_message="Upload dataset configuration"
                    )
                    uploaded_count += 1
                    print(f"  ✓ Uploaded dataset.yaml")
                except Exception as e:
                    print(f"  ⚠️  Failed to upload dataset.yaml: {e}")
            
            # Files to upload (with their paths in the repo)
            files_to_upload = [
                # Essential files
                ('results.csv', 'results.csv'),
                ('args.yaml', 'args.yaml'),
                ('gpu_stats.csv', 'gpu_stats.csv'),
                
                # Training curves and metrics
                ('results.png', 'results.png'),
                ('confusion_matrix.png', 'confusion_matrix.png'),
                ('confusion_matrix_normalized.png', 'confusion_matrix_normalized.png'),
                ('F1_curve.png', 'F1_curve.png'),
                ('PR_curve.png', 'PR_curve.png'),
                ('P_curve.png', 'P_curve.png'),
                ('R_curve.png', 'R_curve.png'),
                
                # Dataset statistics
                ('labels.jpg', 'labels.jpg'),
                ('labels_correlogram.jpg', 'labels_correlogram.jpg'),
            ]
            
            # Upload each file if it exists
            uploaded_count = 0
            for local_name, repo_name in files_to_upload:
                file_path = run_dir / local_name
                if file_path.exists():
                    try:
                        api.upload_file(
                            path_or_fileobj=str(file_path),
                            path_in_repo=repo_name,
                            repo_id=args.hf_repo,
                            token=token,
                            commit_message=f"Upload {local_name}"
                        )
                        uploaded_count += 1
                        print(f"  ✓ Uploaded {local_name}")
                    except Exception as e:
                        print(f"  ⚠️  Failed to upload {local_name}: {e}")
            
            # Upload validation batch predictions (sample images)
            val_batches = list(run_dir.glob('val_batch*_pred.jpg'))
            if val_batches:
                # Upload first 3 validation batches as examples
                for batch_file in val_batches[:3]:
                    try:
                        api.upload_file(
                            path_or_fileobj=str(batch_file),
                            path_in_repo=f"samples/{batch_file.name}",
                            repo_id=args.hf_repo,
                            token=token,
                            commit_message=f"Upload {batch_file.name}"
                        )
                        uploaded_count += 1
                        print(f"  ✓ Uploaded {batch_file.name}")
                    except Exception as e:
                        print(f"  ⚠️  Failed to upload {batch_file.name}: {e}")
            
            # Upload validation results (test set evaluation)
            # Look for validation output directory with experiment name
            val_dirs = [
                run_dir.parent.parent / 'detect' / f'{args.name}_test_val',  # runs/detect/{name}_test_val
                run_dir.parent.parent / 'detect' / 'val',  # Fallback to default
                run_dir / 'val',  # Alternative location
            ]
            
            for val_dir in val_dirs:
                if val_dir.exists():
                    # Upload validation curves and images
                    val_files_patterns = [
                        'confusion_matrix.png',
                        'confusion_matrix_normalized.png', 
                        'BoxF1_curve.png',
                        'BoxPR_curve.png',
                        'BoxP_curve.png',
                        'BoxR_curve.png',
                    ]
                    
                    for pattern in val_files_patterns:
                        val_file = val_dir / pattern
                        if val_file.exists():
                            try:
                                api.upload_file(
                                    path_or_fileobj=str(val_file),
                                    path_in_repo=f'validation/{pattern}',
                                    repo_id=args.hf_repo,
                                    token=token,
                                    commit_message=f"Upload validation {pattern}"
                                )
                                uploaded_count += 1
                                print(f"  ✓ Uploaded validation/{pattern}")
                            except Exception as e:
                                print(f"  ⚠️  Failed to upload validation/{pattern}: {e}")
                    
                    # Upload sample validation predictions
                    val_pred_images = list(val_dir.glob('val_batch*_pred.jpg'))
                    if val_pred_images:
                        for pred_img in val_pred_images[:3]:  # Upload first 3
                            try:
                                api.upload_file(
                                    path_or_fileobj=str(pred_img),
                                    path_in_repo=f'validation/predictions/{pred_img.name}',
                                    repo_id=args.hf_repo,
                                    token=token,
                                    commit_message=f"Upload validation prediction"
                                )
                                uploaded_count += 1
                                print(f"  ✓ Uploaded validation/predictions/{pred_img.name}")
                            except Exception as e:
                                print(f"  ⚠️  Failed to upload {pred_img.name}: {e}")
                    
                    break  # Found validation directory, stop searching
            
            # Upload TensorBoard logs if they exist
            # Ultralytics may create TensorBoard logs in different locations
            tensorboard_dirs = [
                run_dir / 'runs',  # Old style
                run_dir / 'tensorboard',  # Alternative
            ]
            
            tensorboard_uploaded = False
            for tb_dir in tensorboard_dirs:
                if tb_dir.exists() and any(tb_dir.iterdir()):
                    try:
                        api.upload_folder(
                            folder_path=str(tb_dir),
                            path_in_repo="tensorboard",
                            repo_id=args.hf_repo,
                            token=token,
                            commit_message="Upload TensorBoard logs"
                        )
                        uploaded_count += 1
                        print(f"  ✓ Uploaded TensorBoard logs from {tb_dir.name}")
                        tensorboard_uploaded = True
                        break
                    except Exception as e:
                        print(f"  ⚠️  Failed to upload TensorBoard logs: {e}")
            
            if not tensorboard_uploaded:
                print(f"  ℹ️  No TensorBoard logs found (Ultralytics may not generate them by default)")

            
            # Create and upload a README with model information
            readme_content = f"""---
license: apache-2.0
tags:
- object-detection
- rt-detr
- ship-detection
- buoy-detection
- ultralytics
library_name: ultralytics
pipeline_tag: object-detection
datasets:
- ARG-NCTU/Split_Port_Ship_Classification_Dataset_coco
- ARG-NCTU/Singapore_Maritime_Dataset_coco
metrics:
- mAP50
- mAP50-95
model-index:
- name: RT-DETR SPSCD+Buoy
  results:
  - task:
      type: object-detection
    metrics:
    - type: mAP50
      value: {metrics.box.map50:.4f}
      name: mAP@0.5
    - type: mAP50-95
      value: {metrics.box.map:.4f}
      name: mAP@0.5:0.95
---

# RT-DETR Training Results

## Model Information
- **Model**: {args.model}
- **Dataset**: {args.data}
- **Classes**: {data_config.get('nc', 'Unknown')}
- **Image Size**: {imgsz_display}
- **Batch Size**: {args.batch}
- **Epochs**: {args.epochs}
- **Workers**: {args.workers}

## Training Configuration
- Initial Learning Rate: {args.lr0}
- Final Learning Rate Factor: {args.lrf}
- Patience: {args.patience}
- Mixed Precision (AMP): {'Enabled' if args.amp else 'Disabled'}

## Training Time
- **Start**: {training_start_str}
- **End**: {training_end_str}
- **Duration**: {training_duration_str} ({training_duration_seconds:,} seconds)

## Final Test Results
- **mAP50**: {metrics.box.map50:.4f}
- **mAP50-95**: {metrics.box.map:.4f}

## Files in this Repository

### Model Files
- `best.pt` - Best model checkpoint
- `dataset.yaml` - Dataset configuration used for training

### Training Metrics & Logs
- `results.csv` - Complete training metrics per epoch
- `gpu_stats.csv` - GPU monitoring data (utilization, memory, temperature, power) recorded per epoch
- `args.yaml` - Training arguments and hyperparameters

### Training Visualizations
- `results.png` - Training curves (loss, mAP, precision, recall)
- `confusion_matrix.png` - Confusion matrix (raw counts)
- `confusion_matrix_normalized.png` - Normalized confusion matrix
- `F1_curve.png` - F1-Score vs Confidence threshold
- `PR_curve.png` - Precision-Recall curve
- `P_curve.png` - Precision vs Confidence threshold
- `R_curve.png` - Recall vs Confidence threshold
- `labels.jpg` - Dataset label distribution
- `samples/` - Sample training batch predictions

### Validation Results (Test Set)
- `validation/` - Test set evaluation results
  - Confusion matrices, P/R/F1 curves
  - Sample prediction visualizations

Note: TensorBoard logs are included if available. You can also visualize training using `results.csv` and the curve images.

## How to Use
```python
from ultralytics import RTDETR

# Load model
model = RTDETR('best.pt')

# Run inference
results = model('your_image.jpg')
```

## Visualizing Training Progress
- View training curves in `results.png`
- Analyze per-class performance in confusion matrices
- Check `results.csv` for detailed epoch-by-epoch metrics
"""
            
            readme_path = run_dir / 'README.md'
            readme_path.write_text(readme_content)
            try:
                api.upload_file(
                    path_or_fileobj=str(readme_path),
                    path_in_repo='README.md',
                    repo_id=args.hf_repo,
                    token=token,
                    commit_message="Upload README"
                )
                uploaded_count += 1
                print(f"  ✓ Uploaded README.md")
            except Exception as e:
                print(f"  ⚠️  Failed to upload README: {e}")
            
            print(f"\n✓ Successfully uploaded {uploaded_count} files to: https://huggingface.co/{args.hf_repo}")
            print(f"  View TensorBoard: https://huggingface.co/{args.hf_repo}/tensorboard")
            
        except Exception as e:
            print(f"⚠️  Warning: Could not upload additional files: {e}")

if __name__ == '__main__':
    main()
