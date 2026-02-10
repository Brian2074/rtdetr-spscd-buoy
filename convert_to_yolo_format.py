"""
Convert merged HuggingFace dataset to YOLO format for RT-DETR training
"""
import os
import shutil
from datasets import load_from_disk
from pathlib import Path
from tqdm import tqdm
import yaml

def convert_bbox_to_yolo(bbox, img_width, img_height):
    """
    Convert COCO format bbox [x, y, width, height] to YOLO format [x_center, y_center, width, height] (normalized)
    """
    x, y, w, h = bbox
    x_center = (x + w / 2) / img_width
    y_center = (y + h / 2) / img_height
    width = w / img_width
    height = h / img_height
    return [x_center, y_center, width, height]

def convert_dataset_split(dataset, output_dir, split_name, classes):
    """
    Convert one split of the dataset to YOLO format
    """
    # Create class name to ID mapping
    class_to_id = {name: idx for idx, name in enumerate(classes)}
    
    images_dir = output_dir / split_name / 'images'
    labels_dir = output_dir / split_name / 'labels'
    
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nConverting {split_name} split...")
    for idx, item in enumerate(tqdm(dataset)):
        # Get image
        image = item['image']
        img_width = item['width']
        img_height = item['height']
        
        # Save image
        image_filename = f"{split_name}_{idx:06d}.jpg"
        image_path = images_dir / image_filename
        image.save(image_path)
        
        # Create label file
        label_filename = f"{split_name}_{idx:06d}.txt"
        label_path = labels_dir / label_filename
        
        # Write annotations
        with open(label_path, 'w') as f:
            if 'objects' in item and item['objects'] is not None:
                categories = item['objects'].get('category', [])
                bboxes = item['objects'].get('bbox', [])
                
                for category, bbox in zip(categories, bboxes):
                    # Convert category name to ID
                    if isinstance(category, str):
                        category_id = class_to_id.get(category)
                        if category_id is None:
                            print(f"Warning: Unknown category '{category}' in {split_name}_{idx:06d}")
                            continue
                    else:
                        category_id = int(category)
                    
                    # Convert bbox to YOLO format
                    yolo_bbox = convert_bbox_to_yolo(bbox, img_width, img_height)
                    
                    # Write: class x_center y_center width height
                    f.write(f"{category_id} {' '.join([f'{x:.6f}' for x in yolo_bbox])}\n")

def create_yaml_config(output_dir, classes):
    """
    Create YAML configuration file for YOLO training
    """
    yaml_content = {
        'path': str(output_dir.absolute()),
        'train': 'train/images',
        'val': 'validation/images',
        'test': 'test/images',
        'nc': len(classes),
        'names': classes
    }
    
    yaml_path = output_dir / 'dataset.yaml'
    with open(yaml_path, 'w') as f:
        yaml.dump(yaml_content, f, default_flow_style=False, sort_keys=False)
    
    print(f"\nYAML config saved to: {yaml_path}")
    return yaml_path

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Convert HuggingFace dataset to YOLO format')
    parser.add_argument('--input', type=str, default='merged_dataset',
                        help='Input dataset path')
    parser.add_argument('--output', type=str, default='merged_dataset_yolo',
                        help='Output directory path')
    parser.add_argument('--classes', type=str, default='data/merged_classes.txt',
                        help='Classes file path')
    args = parser.parse_args()
    
    # Paths
    merged_dataset_path = args.input
    output_dir = Path(args.output)
    classes_file = args.classes
    
    # Load classes
    print("Loading classes...")
    with open(classes_file, 'r') as f:
        classes = [line.strip() for line in f if line.strip()]
    
    print(f"Number of classes: {len(classes)}")
    print(f"Classes: {classes}")
    
    # Create output directory
    if output_dir.exists():
        response = input(f"\n{output_dir} already exists. Delete and recreate? (y/n): ")
        if response.lower() == 'y':
            shutil.rmtree(output_dir)
        else:
            print("Exiting...")
            return
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load dataset
    print(f"\nLoading dataset from {merged_dataset_path}...")
    dataset = load_from_disk(merged_dataset_path)
    
    print(f"Dataset splits: {list(dataset.keys())}")
    for split in dataset.keys():
        print(f"  {split}: {len(dataset[split])} examples")
    
    # Convert each split
    for split in ['train', 'validation', 'test']:
        if split in dataset:
            convert_dataset_split(dataset[split], output_dir, split, classes)
    
    # Create YAML config
    yaml_path = create_yaml_config(output_dir, classes)
    
    print("\n" + "="*50)
    print("Conversion complete!")
    print("="*50)
    print(f"Output directory: {output_dir.absolute()}")
    print(f"YAML config: {yaml_path.absolute()}")
    print("\nYou can now train with:")
    print(f"python train_rtdetr.py --data {yaml_path}")

if __name__ == '__main__':
    main()
