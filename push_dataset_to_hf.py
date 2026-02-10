#!/usr/bin/env python3
"""
Push YOLO format dataset to HuggingFace Hub
"""
import argparse
import os
from pathlib import Path
import yaml
from huggingface_hub import HfApi, create_repo
from tqdm import tqdm
import shutil

def parse_args():
    parser = argparse.ArgumentParser(description='Push YOLO dataset to HuggingFace Hub')
    
    parser.add_argument('--dataset', type=str, required=True,
                        help='Path to YOLO dataset directory (contains dataset.yaml)')
    parser.add_argument('--repo_id', type=str, required=True,
                        help='HuggingFace repository ID (e.g., username/dataset-name)')
    parser.add_argument('--private', action='store_true',
                        help='Make repository private')
    parser.add_argument('--description', type=str, default='',
                        help='Dataset description for README')
    
    return parser.parse_args()


def create_dataset_readme(dataset_yaml, description=''):
    """Create a README.md for the dataset"""
    
    # Load dataset config
    with open(dataset_yaml, 'r') as f:
        config = yaml.safe_load(f)
    
    nc = config.get('nc', 'Unknown')
    names = config.get('names', [])
    
    readme = f"""---
license: apache-2.0
task_categories:
- object-detection
tags:
- yolo
- rt-detr
- ship-detection
- maritime
size_categories:
- 10K<n<100K
---

# YOLO Object Detection Dataset

{description}

## Dataset Information

- **Number of Classes**: {nc}
- **Format**: YOLO (ultralytics)
- **Splits**: train, validation, test

## Classes

"""
    
    for i, name in enumerate(names):
        readme += f"{i}. {name}\n"
    
    readme += """

## Dataset Structure

```
dataset/
├── dataset.yaml          # Dataset configuration
├── train/
│   ├── images/          # Training images
│   └── labels/          # Training labels (YOLO format)
├── validation/
│   ├── images/          # Validation images
│   └── labels/          # Validation labels
└── test/
    ├── images/          # Test images
    └── labels/          # Test labels
```

## YOLO Label Format

Each `.txt` file contains annotations in YOLO format:
```
<class_id> <x_center> <y_center> <width> <height>
```

All values are normalized to [0, 1] relative to image dimensions.

## Usage

### With Ultralytics

```python
from ultralytics import RTDETR

# Train
model = RTDETR('rtdetr-l.pt')
model.train(data='dataset.yaml', epochs=100)

# Validate
model.val()
```

### With Hugging Face Datasets

```python
from datasets import load_dataset

# Load dataset
dataset = load_dataset('your-username/your-dataset')

# Access splits
train = dataset['train']
val = dataset['validation']
test = dataset['test']
```

## Citation

If you use this dataset, please cite:

```bibtex
@dataset{your_dataset,
  title={Your Dataset Name},
  author={Your Name},
  year={2025}
}
```
"""
    
    return readme


def upload_dataset(dataset_path, repo_id, private=False, description=''):
    """Upload YOLO dataset to HuggingFace Hub"""
    
    dataset_path = Path(dataset_path)
    
    # Check if dataset exists
    if not dataset_path.exists():
        print(f"❌ Error: Dataset path not found: {dataset_path}")
        return False
    
    dataset_yaml = dataset_path / 'dataset.yaml'
    if not dataset_yaml.exists():
        print(f"❌ Error: dataset.yaml not found in {dataset_path}")
        return False
    
    # Get HuggingFace token
    token = os.environ.get('HUGGINGFACE_TOKEN')
    if token is None:
        print("❌ Error: HUGGINGFACE_TOKEN environment variable not set")
        print("   Please set it: export HUGGINGFACE_TOKEN='hf_your_token_here'")
        return False
    
    try:
        api = HfApi()
        
        # Create repository
        print(f"📦 Creating repository: {repo_id}")
        create_repo(
            repo_id=repo_id,
            token=token,
            private=private,
            repo_type="dataset",
            exist_ok=True
        )
        print(f"✓ Repository ready: https://huggingface.co/datasets/{repo_id}")
        
        # Create README
        print("\n📝 Creating README.md...")
        readme_content = create_dataset_readme(dataset_yaml, description)
        readme_path = dataset_path / 'README.md'
        readme_path.write_text(readme_content)
        print("✓ README created")
        
        # Upload dataset.yaml first
        print("\n📤 Uploading dataset.yaml...")
        api.upload_file(
            path_or_fileobj=str(dataset_yaml),
            path_in_repo='dataset.yaml',
            repo_id=repo_id,
            repo_type="dataset",
            token=token,
            commit_message="Upload dataset configuration"
        )
        print("✓ Uploaded dataset.yaml")
        
        # Upload README
        print("\n📤 Uploading README.md...")
        api.upload_file(
            path_or_fileobj=str(readme_path),
            path_in_repo='README.md',
            repo_id=repo_id,
            repo_type="dataset",
            token=token,
            commit_message="Upload README"
        )
        print("✓ Uploaded README.md")
        
        # Upload splits (train, validation, test)
        splits = ['train', 'validation', 'test']
        
        for split in splits:
            split_dir = dataset_path / split
            if not split_dir.exists():
                print(f"⚠️  Skipping {split} (not found)")
                continue
            
            print(f"\n📤 Uploading {split} split...")
            
            # Upload images folder
            images_dir = split_dir / 'images'
            if images_dir.exists():
                image_count = len(list(images_dir.glob('*')))
                print(f"  Uploading {split}/images/ ({image_count} files)...")
                
                try:
                    api.upload_folder(
                        folder_path=str(images_dir),
                        path_in_repo=f"{split}/images",
                        repo_id=repo_id,
                        repo_type="dataset",
                        token=token,
                        commit_message=f"Upload {split} images ({image_count} files)"
                    )
                    print(f"  ✓ Uploaded {image_count} images")
                except Exception as e:
                    print(f"  ❌ Failed to upload {split}/images/: {e}")
            
            # Upload labels folder
            labels_dir = split_dir / 'labels'
            if labels_dir.exists():
                label_count = len(list(labels_dir.glob('*.txt')))
                print(f"  Uploading {split}/labels/ ({label_count} files)...")
                
                try:
                    api.upload_folder(
                        folder_path=str(labels_dir),
                        path_in_repo=f"{split}/labels",
                        repo_id=repo_id,
                        repo_type="dataset",
                        token=token,
                        commit_message=f"Upload {split} labels ({label_count} files)"
                    )
                    print(f"  ✓ Uploaded {label_count} labels")
                except Exception as e:
                    print(f"  ❌ Failed to upload {split}/labels/: {e}")
        
        print("\n" + "="*60)
        print("✓ Upload complete!")
        print("="*60)
        print(f"Dataset URL: https://huggingface.co/datasets/{repo_id}")
        print(f"\nYou can now use it with:")
        print(f"  from datasets import load_dataset")
        print(f"  dataset = load_dataset('{repo_id}')")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    args = parse_args()
    
    print("="*60)
    print("HuggingFace Dataset Upload Tool")
    print("="*60)
    print(f"Dataset: {args.dataset}")
    print(f"Repository: {args.repo_id}")
    print(f"Private: {args.private}")
    print("="*60)
    print()
    
    success = upload_dataset(
        args.dataset,
        args.repo_id,
        args.private,
        args.description
    )
    
    if success:
        print("\n✓ Dataset successfully uploaded to HuggingFace!")
    else:
        print("\n❌ Dataset upload failed!")
        exit(1)


if __name__ == '__main__':
    main()
