"""
Validate RT-DETR model on a dataset
Generates validation curves and metrics for trained models
"""
import argparse
from ultralytics import RTDETR
from pathlib import Path
import yaml

def parse_args():
    parser = argparse.ArgumentParser(description='Validate RT-DETR model on dataset')
    
    # Model parameters
    parser.add_argument('--model', type=str, required=True,
                        help='Path to model weights (e.g., runs/rtdetr/experiment/weights/best.pt)')
    
    # Dataset parameters
    parser.add_argument('--data', type=str, required=True,
                        help='Path to dataset YAML file')
    parser.add_argument('--split', type=str, default='test', choices=['train', 'val', 'test'],
                        help='Dataset split to validate on')
    
    # Output parameters
    parser.add_argument('--project', type=str, default='runs/detect',
                        help='Project directory for saving results')
    parser.add_argument('--name', type=str, default=None,
                        help='Experiment name (default: auto-generate from model name)')
    parser.add_argument('--exist_ok', action='store_true',
                        help='Overwrite existing experiment')
    
    # Validation parameters
    parser.add_argument('--batch', type=int, default=16,
                        help='Batch size for validation')
    parser.add_argument('--imgsz', type=int, default=640,
                        help='Image size for validation')
    parser.add_argument('--conf', type=float, default=0.001,
                        help='Confidence threshold')
    parser.add_argument('--iou', type=float, default=0.6,
                        help='NMS IoU threshold')
    
    # Hardware parameters
    parser.add_argument('--device', type=str, default='0',
                        help='CUDA device, i.e. 0 or 0,1,2,3 or cpu')
    parser.add_argument('--workers', type=int, default=8,
                        help='Number of worker threads for data loading')
    
    return parser.parse_args()

def main():
    args = parse_args()
    
    # Check if model exists
    model_path = Path(args.model)
    if not model_path.exists():
        print(f"❌ Error: Model file not found: {args.model}")
        return
    
    # Check if dataset YAML exists
    data_path = Path(args.data)
    if not data_path.exists():
        print(f"❌ Error: Dataset YAML file not found: {args.data}")
        return
    
    # Load dataset config
    with open(args.data, 'r') as f:
        data_config = yaml.safe_load(f)
    
    # Auto-generate experiment name if not provided
    if args.name is None:
        # Extract experiment name from model path
        # e.g., runs/rtdetr/spscd_base_1280/weights/best.pt -> spscd_base_1280_val
        if 'weights' in model_path.parts:
            exp_name_parts = []
            for part in model_path.parts:
                if part == 'weights':
                    break
                if part not in ['runs', 'rtdetr', 'detect']:
                    exp_name_parts.append(part)
            if exp_name_parts:
                args.name = f"{'_'.join(exp_name_parts)}_{args.split}_val"
            else:
                args.name = f"{model_path.stem}_{args.split}_val"
        else:
            args.name = f"{model_path.stem}_{args.split}_val"
    
    print("="*60)
    print("RT-DETR Validation Configuration")
    print("="*60)
    print(f"Model: {args.model}")
    print(f"Dataset: {args.data}")
    print(f"Number of classes: {data_config.get('nc', 'Unknown')}")
    print(f"Classes: {data_config.get('names', 'Unknown')}")
    print(f"Split: {args.split}")
    print(f"Batch size: {args.batch}")
    print(f"Image size: {args.imgsz}")
    print(f"Confidence threshold: {args.conf}")
    print(f"IoU threshold: {args.iou}")
    print(f"Device: {args.device}")
    print(f"Workers: {args.workers}")
    print(f"Output: {args.project}/{args.name}")
    print("="*60)
    
    # Load model
    print(f"\n📦 Loading model from {args.model}...")
    model = RTDETR(args.model)
    
    # Run validation
    print(f"\n🔍 Validating on {args.split} set...")
    metrics = model.val(
        data=args.data,
        split=args.split,
        batch=args.batch,
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
        workers=args.workers,
        project=args.project,
        name=args.name,
        exist_ok=args.exist_ok,
        save_json=False,
        save_hybrid=False,
        plots=True,  # Generate all validation plots
        verbose=True,
    )
    
    # Print results
    print("\n" + "="*60)
    print("Validation Results")
    print("="*60)
    print(f"mAP50: {metrics.box.map50:.4f}")
    print(f"mAP50-95: {metrics.box.map:.4f}")
    print(f"Precision: {metrics.box.mp:.4f}")
    print(f"Recall: {metrics.box.mr:.4f}")
    
    # Print per-class results if available
    if hasattr(metrics.box, 'ap_class_index') and hasattr(metrics.box, 'ap50'):
        print(f"\nPer-class AP50:")
        class_names = data_config.get('names', [])
        for idx, ap in zip(metrics.box.ap_class_index, metrics.box.ap50):
            class_name = class_names[idx] if idx < len(class_names) else f"Class {idx}"
            print(f"  {class_name}: {ap:.4f}")
    
    print(f"\n✓ Validation complete!")
    print(f"Results saved to: {args.project}/{args.name}")
    print(f"\nGenerated files:")
    print(f"  - BoxP_curve.png (Precision vs Confidence)")
    print(f"  - BoxR_curve.png (Recall vs Confidence)")
    print(f"  - BoxF1_curve.png (F1-Score vs Confidence)")
    print(f"  - BoxPR_curve.png (Precision-Recall curve)")
    print(f"  - confusion_matrix.png")
    print(f"  - confusion_matrix_normalized.png")
    print(f"  - val_batch*_pred.jpg (sample predictions)")
    print("="*60)

if __name__ == '__main__':
    main()
