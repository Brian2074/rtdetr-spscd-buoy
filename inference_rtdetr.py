"""
Run inference with trained RT-DETR model
"""
import argparse
from ultralytics import RTDETR
from pathlib import Path
import cv2

def parse_args():
    parser = argparse.ArgumentParser(description='Run RT-DETR inference')
    
    parser.add_argument('--model', type=str, required=True,
                        help='Path to trained model weights (e.g., runs/rtdetr/merged_dataset/weights/best.pt)')
    parser.add_argument('--source', type=str, required=True,
                        help='Input source (image, video, directory, or webcam)')
    parser.add_argument('--conf', type=float, default=0.25,
                        help='Confidence threshold')
    parser.add_argument('--iou', type=float, default=0.45,
                        help='IoU threshold for NMS')
    parser.add_argument('--imgsz', type=int, default=640,
                        help='Image size')
    parser.add_argument('--device', type=str, default='0',
                        help='CUDA device, i.e. 0 or cpu')
    parser.add_argument('--save', action='store_true',
                        help='Save inference results')
    parser.add_argument('--show', action='store_true',
                        help='Show inference results')
    parser.add_argument('--project', type=str, default='runs/rtdetr',
                        help='Project name for saving results')
    parser.add_argument('--name', type=str, default='predict',
                        help='Experiment name')
    
    return parser.parse_args()

def main():
    args = parse_args()
    
    # Check if model exists
    if not Path(args.model).exists():
        print(f"Error: Model file not found: {args.model}")
        return
    
    print("="*60)
    print("RT-DETR Inference")
    print("="*60)
    print(f"Model: {args.model}")
    print(f"Source: {args.source}")
    print(f"Confidence: {args.conf}")
    print(f"IoU: {args.iou}")
    print(f"Image size: {args.imgsz}")
    print(f"Device: {args.device}")
    print("="*60)
    
    # Load model
    print("\nLoading model...")
    model = RTDETR(args.model)
    
    # Run inference
    print("\nRunning inference...")
    results = model.predict(
        source=args.source,
        conf=args.conf,
        iou=args.iou,
        imgsz=args.imgsz,
        device=args.device,
        save=args.save,
        show=args.show,
        project=args.project,
        name=args.name,
        verbose=True,
    )
    
    # Print results summary
    print("\n" + "="*60)
    print("Inference complete!")
    print("="*60)
    if args.save:
        print(f"Results saved to: {args.project}/{args.name}")
    
    # Print detection statistics
    total_detections = sum(len(r.boxes) for r in results)
    print(f"Total images processed: {len(results)}")
    print(f"Total detections: {total_detections}")

if __name__ == '__main__':
    main()
