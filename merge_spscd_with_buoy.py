"""
Filter and merge SMD Buoy data with SPSCD dataset
從 SMD 資料集中提取有 Buoy 的圖片，並與 SPSCD 合併
只保留那些 Buoy 圖片中其他物件都能對應到 SPSCD 12 個類別的資料
"""
import argparse
from pathlib import Path
from datasets import load_dataset, load_from_disk, DatasetDict, concatenate_datasets
from tqdm import tqdm

# SMD 類別到 SPSCD 類別的映射（只包含可對應的）
# SMD original categories:
# 0: Ferry, 1: Buoy, 2: Vessel/ship, 3: Speed boat, 4: Boat, 
# 5: Kayak, 6: Sail boat, 7: Swimming person, 8: Flying bird/plane, 9: Other

SMD_TO_SPSCD_MAPPING = {
    0: 9,   # Ferry -> Medium Ferry (SPSCD Cat. ID 9)
    1: 12,  # Buoy -> Buoy (新類別 Cat. ID 12)
    2: 4,   # Vessel/ship -> Large Passenger Ship (SPSCD Cat. ID 4)
    3: 11,  # Speed boat -> High Speed Craft (SPSCD Cat. ID 11)
    4: 1,   # Boat -> Small Fishing Boat (SPSCD Cat. ID 1)
    5: 0,   # Kayak -> Small Craft (SPSCD Cat. ID 0)
    6: 5,   # Sail boat -> Sailing Boat (SPSCD Cat. ID 5)
    # 7: Swimming person - 不可對應，需要排除
    # 8: Flying bird/plane - 不可對應，需要排除
    # 9: Other - 不可對應，需要排除
}

# 不可對應的 SMD 類別（會導致圖片被排除）
INVALID_SMD_CATEGORIES = {7, 8, 9}  # Swimming person, Flying bird/plane, Other

# 最終的 13 個統一類別
UNIFIED_CLASSES = [
    "Small Craft",              # 0 (SPSCD)
    "Small Fishing Boat",       # 1 (SPSCD)
    "Small Passenger Ship",     # 2 (SPSCD)
    "Fishing Trawler",          # 3 (SPSCD)
    "Large Passenger Ship",     # 4 (SPSCD)
    "Sailing Boat",             # 5 (SPSCD)
    "Speed Craft",              # 6 (SPSCD)
    "Motorboat",                # 7 (SPSCD)
    "Pleasure Yacht",           # 8 (SPSCD)
    "Medium Ferry",             # 9 (SPSCD)
    "Large Ferry",              # 10 (SPSCD)
    "High Speed Craft",         # 11 (SPSCD)
    "Buoy",                     # 12 (新增從 SMD)
]

def check_and_remap_smd_example(example):
    """
    檢查 SMD 樣本是否符合條件並重新映射類別
    
    Returns:
        (is_valid, remapped_example): 
        - is_valid: 是否符合條件（有 Buoy 且其他物件都可對應）
        - remapped_example: 重新映射後的樣本
    """
    if 'objects' not in example or example['objects'] is None:
        return False, example
    
    categories = example['objects'].get('category', [])
    
    if not categories:
        return False, example
    
    # 檢查是否包含 Buoy (Cat. ID 1)
    has_buoy = 1 in categories
    
    if not has_buoy:
        return False, example
    
    # 檢查是否有不可對應的類別
    has_invalid = any(cat in INVALID_SMD_CATEGORIES for cat in categories)
    
    if has_invalid:
        return False, example
    
    # 檢查是否所有類別都可以被映射
    can_map_all = all(cat in SMD_TO_SPSCD_MAPPING for cat in categories)
    
    if not can_map_all:
        return False, example
    
    # 重新映射類別
    new_categories = [SMD_TO_SPSCD_MAPPING[cat] for cat in categories]
    example['objects']['category'] = new_categories
    
    return True, example

def filter_smd_buoy_data(smd_dataset):
    """
    從 SMD 資料集中過濾出符合條件的 Buoy 資料
    """
    filtered_splits = {}
    
    for split_name in smd_dataset.keys():
        print(f"\nFiltering {split_name} split from SMD...")
        split_data = smd_dataset[split_name]
        
        valid_examples = []
        stats = {
            'total': 0,
            'has_buoy': 0,
            'has_invalid_cats': 0,
            'valid': 0
        }
        
        for example in tqdm(split_data, desc=f"Processing {split_name}"):
            stats['total'] += 1
            
            if 'objects' in example and example['objects'] is not None:
                categories = example['objects'].get('category', [])
                
                # 檢查是否有 Buoy
                has_buoy = 1 in categories
                if has_buoy:
                    stats['has_buoy'] += 1
                
                # 檢查並重新映射
                is_valid, remapped = check_and_remap_smd_example(example)
                
                if has_buoy and not is_valid:
                    stats['has_invalid_cats'] += 1
                
                if is_valid:
                    stats['valid'] += 1
                    valid_examples.append(remapped)
        
        print(f"\n{split_name} statistics:")
        print(f"  Total images: {stats['total']}")
        print(f"  Images with Buoy: {stats['has_buoy']}")
        print(f"  Images with Buoy but invalid objects: {stats['has_invalid_cats']}")
        print(f"  Valid images (kept): {stats['valid']}")
        print(f"  Retention rate: {stats['valid']/stats['has_buoy']*100:.1f}% of Buoy images")
        
        # 創建過濾後的資料集
        if valid_examples:
            filtered_splits[split_name] = split_data.select(
                [i for i, ex in enumerate(split_data) 
                 if check_and_remap_smd_example(ex)[0]]
            )
            # 應用映射
            filtered_splits[split_name] = filtered_splits[split_name].map(
                lambda x: check_and_remap_smd_example(x)[1],
                desc=f"Remapping {split_name}"
            )
    
    return DatasetDict(filtered_splits) if filtered_splits else None

def merge_datasets(spscd_dataset, filtered_smd_dataset, output_path):
    """
    合併 SPSCD 和過濾後的 SMD 資料集
    """
    merged_splits = {}
    
    for split_name in spscd_dataset.keys():
        print(f"\nMerging {split_name} split...")
        
        spscd_split = spscd_dataset[split_name]
        print(f"  SPSCD {split_name}: {len(spscd_split)} images")
        
        if filtered_smd_dataset and split_name in filtered_smd_dataset:
            smd_split = filtered_smd_dataset[split_name]
            print(f"  SMD {split_name} (filtered): {len(smd_split)} images")
            
            # 合併
            merged_split = concatenate_datasets([spscd_split, smd_split])
            print(f"  Merged {split_name}: {len(merged_split)} images")
        else:
            merged_split = spscd_split
            print(f"  No SMD data for {split_name}, using SPSCD only")
        
        merged_splits[split_name] = merged_split
    
    # 創建合併的資料集
    merged_dataset = DatasetDict(merged_splits)
    
    # 儲存
    print(f"\nSaving merged dataset to {output_path}...")
    merged_dataset.save_to_disk(output_path)
    
    return merged_dataset

def print_category_statistics(dataset, dataset_name):
    """
    顯示資料集的類別統計
    """
    print(f"\n{'='*60}")
    print(f"Category statistics for {dataset_name}")
    print(f"{'='*60}")
    
    for split_name in dataset.keys():
        print(f"\n{split_name} split:")
        category_counts = {}
        
        for example in dataset[split_name]:
            if 'objects' in example and example['objects'] is not None:
                for cat in example['objects'].get('category', []):
                    category_counts[cat] = category_counts.get(cat, 0) + 1
        
        for cat_id in sorted(category_counts.keys()):
            class_name = UNIFIED_CLASSES[cat_id] if cat_id < len(UNIFIED_CLASSES) else f"Unknown({cat_id})"
            print(f"  Cat. ID {cat_id:2d} ({class_name:25s}): {category_counts[cat_id]:6d} instances")

def main():
    parser = argparse.ArgumentParser(
        description='Filter SMD Buoy data and merge with SPSCD dataset'
    )
    parser.add_argument('--spscd_path', type=str, default='ARG-NCTU/SPSCD_dataset',
                        help='SPSCD dataset path (Hub ID or local path)')
    parser.add_argument('--smd_path', type=str, default='ARG-NCTU/SMD_dataset',
                        help='SMD dataset path (Hub ID or local path)')
    parser.add_argument('--output_path', type=str, default='spscd_plus_buoy',
                        help='Output merged dataset path')
    parser.add_argument('--classes_output', type=str, default='data/spscd_plus_buoy_classes.txt',
                        help='Output classes file path')
    
    args = parser.parse_args()
    
    print("="*60)
    print("SMD Buoy Filter and SPSCD Merge Tool")
    print("="*60)
    print(f"SPSCD dataset: {args.spscd_path}")
    print(f"SMD dataset: {args.smd_path}")
    print(f"Output: {args.output_path}")
    print("="*60)
    
    # 載入 SPSCD 資料集
    print("\nLoading SPSCD dataset...")
    if Path(args.spscd_path).exists():
        spscd_dataset = load_from_disk(args.spscd_path)
    else:
        spscd_dataset = load_dataset(args.spscd_path)
    print(f"SPSCD splits: {list(spscd_dataset.keys())}")
    for split in spscd_dataset.keys():
        print(f"  {split}: {len(spscd_dataset[split])} images")
    
    # 載入 SMD 資料集
    print("\nLoading SMD dataset...")
    if Path(args.smd_path).exists():
        smd_dataset = load_from_disk(args.smd_path)
    else:
        smd_dataset = load_dataset(args.smd_path)
    print(f"SMD splits: {list(smd_dataset.keys())}")
    for split in smd_dataset.keys():
        print(f"  {split}: {len(smd_dataset[split])} images")
    
    # 過濾 SMD 資料（只保留符合條件的 Buoy 圖片）
    print("\n" + "="*60)
    print("Filtering SMD dataset for valid Buoy images...")
    print("="*60)
    filtered_smd = filter_smd_buoy_data(smd_dataset)
    
    if filtered_smd:
        print("\nFiltered SMD dataset:")
        for split in filtered_smd.keys():
            print(f"  {split}: {len(filtered_smd[split])} images")
    else:
        print("\nNo valid Buoy images found in SMD dataset!")
        return
    
    # 合併資料集
    print("\n" + "="*60)
    print("Merging datasets...")
    print("="*60)
    merged_dataset = merge_datasets(spscd_dataset, filtered_smd, args.output_path)
    
    # 顯示統計資訊
    print_category_statistics(merged_dataset, "Merged Dataset")
    
    # 儲存類別列表
    classes_path = Path(args.classes_output)
    classes_path.parent.mkdir(parents=True, exist_ok=True)
    with open(classes_path, 'w') as f:
        for class_name in UNIFIED_CLASSES:
            f.write(f"{class_name}\n")
    
    print(f"\n{'='*60}")
    print("Merge complete!")
    print(f"{'='*60}")
    print(f"Merged dataset saved to: {args.output_path}")
    print(f"Classes saved to: {args.classes_output}")
    print(f"\nTotal classes: {len(UNIFIED_CLASSES)}")
    print("Classes:")
    for i, class_name in enumerate(UNIFIED_CLASSES):
        print(f"  {i:2d}: {class_name}")
    
    print("\nNext steps:")
    print(f"1. Convert to YOLO format:")
    print(f"   python convert_to_yolo_format.py --input {args.output_path} --output {args.output_path}_yolo --classes {args.classes_output}")
    print(f"2. Train RT-DETR:")
    print(f"   python train_rtdetr.py --data {args.output_path}_yolo/dataset.yaml")

if __name__ == '__main__':
    main()
