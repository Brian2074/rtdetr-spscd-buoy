"""
Generic Dataset Merge Tool with YAML Configuration Support
通用資料集合併工具（支援 YAML 配置檔）

可用於任何需要合併和過濾 HuggingFace 資料集的場景
"""
import argparse
import yaml
from pathlib import Path
from datasets import load_dataset, load_from_disk, DatasetDict, concatenate_datasets
from tqdm import tqdm

class DatasetMerger:
    """通用資料集合併器"""
    
    def __init__(self, config_path):
        """從 YAML 配置檔初始化"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # 提取配置
        self.primary_config = self.config['datasets']['primary']
        self.secondary_config = self.config['datasets'].get('secondary')
        self.unified_classes = self.config['unified_classes']
        self.output_config = self.config['output']
        
        # 為 primary 資料集建立映射關係（支援單資料集的類別映射）
        primary_class_mapping = self.primary_config.get('class_mapping', {})
        primary_classes = self.primary_config.get('classes', [])
        primary_filter = self.primary_config.get('filter', {})
        
        # 如果 primary 有 class_mapping，使用它
        if primary_class_mapping:
            self.primary_class_mapping = {int(k): v for k, v in primary_class_mapping.items()}
            self.primary_class_name_to_mapping = {}
            for idx, name in enumerate(primary_classes):
                if idx in self.primary_class_mapping:
                    self.primary_class_name_to_mapping[name] = self.primary_class_mapping[idx]
            
            self.primary_filter_config = primary_filter
            self.primary_exclude_classes = set(primary_filter.get('exclude_classes', []))
            self.primary_target_classes = set(primary_filter.get('target_classes', []))
            self.primary_require_target = primary_filter.get('require_target', False)
        else:
            self.primary_class_mapping = {}
            self.primary_class_name_to_mapping = {}
            self.primary_exclude_classes = set()
            self.primary_target_classes = set()
            self.primary_require_target = False
        
        # 建立 secondary 映射關係
        if self.secondary_config:
            self.class_mapping = self.secondary_config.get('class_mapping', {})
            # 將 YAML 中的 key 轉為 int
            self.class_mapping = {int(k): v for k, v in self.class_mapping.items()}
            
            # 建立類別名稱到映射的字典（用於處理字串類別）
            secondary_classes = self.secondary_config.get('classes', [])
            self.class_name_to_mapping = {}
            for idx, name in enumerate(secondary_classes):
                if idx in self.class_mapping:
                    self.class_name_to_mapping[name] = self.class_mapping[idx]
            
            self.filter_config = self.secondary_config.get('filter', {})
            self.exclude_classes = set(self.filter_config.get('exclude_classes', []))
            self.target_classes = set(self.filter_config.get('target_classes', []))
            self.require_target = self.filter_config.get('require_target', False)
            self.filter_mode = self.filter_config.get('mode', 'include')
        else:
            self.class_mapping = {}
            self.class_name_to_mapping = {}
            self.exclude_classes = set()
            self.target_classes = set()
            self.require_target = False
            self.filter_mode = 'include'
    
    def check_and_remap_example(self, example, is_primary=False):
        """
        檢查樣本是否符合過濾條件並重新映射類別
        
        Args:
            example: 資料樣本
            is_primary: 是否為 primary 資料集
        
        Returns:
            (is_valid, remapped_example)
        """
        if 'objects' not in example or example['objects'] is None:
            return False, example
        
        categories = example['objects'].get('category', [])
        
        if not categories:
            return False, example
        
        # 根據是否為 primary 資料集選擇對應的過濾和映射規則
        if is_primary:
            exclude_classes = self.primary_exclude_classes
            target_classes = self.primary_target_classes
            require_target = self.primary_require_target
            class_mapping = self.primary_class_mapping
            class_name_to_mapping = self.primary_class_name_to_mapping
        else:
            exclude_classes = self.exclude_classes
            target_classes = self.target_classes
            require_target = self.require_target
            class_mapping = self.class_mapping
            class_name_to_mapping = self.class_name_to_mapping
        
        # 檢查是否包含目標類別
        if require_target:
            has_target = any(cat in target_classes for cat in categories)
            if not has_target:
                return False, example
        
        # 檢查是否有要排除的類別
        if exclude_classes:
            has_excluded = any(cat in exclude_classes for cat in categories)
            if has_excluded:
                return False, example
        
        # 檢查是否所有類別都可以被映射
        # 支援字串類別名稱或數字 ID
        can_map_all = True
        for cat in categories:
            if isinstance(cat, str):
                # 字串類別名稱
                if cat not in class_name_to_mapping:
                    can_map_all = False
                    break
            else:
                # 數字 ID
                if cat not in class_mapping:
                    can_map_all = False
                    break
        
        if not can_map_all:
            return False, example
        
        # 重新映射類別（保持為字串格式以便與主資料集合併）
        new_categories = []
        for cat in categories:
            if isinstance(cat, str):
                mapped_id = class_name_to_mapping[cat]
            else:
                mapped_id = class_mapping[cat]
            # 轉換為統一類別名稱
            new_categories.append(self.unified_classes[mapped_id])
        
        example['objects']['category'] = new_categories
        
        return True, example
    
    def filter_and_remap_dataset(self, dataset, dataset_name, is_primary=False):
        """過濾和重新映射資料集"""
        filtered_splits = {}
        
        for split_name in dataset.keys():
            print(f"\nFiltering {split_name} split from {dataset_name}...")
            split_data = dataset[split_name]
            
            stats = {
                'total': 0,
                'has_target': 0,
                'has_excluded': 0,
                'valid': 0
            }
            
            valid_indices = []
            
            for idx, example in enumerate(tqdm(split_data, desc=f"Processing {split_name}")):
                stats['total'] += 1
                
                if 'objects' in example and example['objects'] is not None:
                    categories = example['objects'].get('category', [])
                    
                    # 根據是否為 primary 資料集選擇對應的 target_classes
                    target_classes = self.primary_target_classes if is_primary else self.target_classes
                    
                    # 統計包含目標類別的圖片
                    if target_classes and any(cat in target_classes for cat in categories):
                        stats['has_target'] += 1
                    
                    # 檢查並重新映射
                    is_valid, _ = self.check_and_remap_example(example, is_primary=is_primary)
                    
                    if target_classes and any(cat in target_classes for cat in categories) and not is_valid:
                        stats['has_excluded'] += 1
                    
                    if is_valid:
                        stats['valid'] += 1
                        valid_indices.append(idx)
            
            print(f"\n{split_name} statistics:")
            print(f"  Total images: {stats['total']}")
            if is_primary and self.primary_target_classes or not is_primary and self.target_classes:
                print(f"  Images with target classes: {stats['has_target']}")
                print(f"  Images with target but excluded: {stats['has_excluded']}")
            print(f"  Valid images (kept): {stats['valid']}")
            if stats['has_target'] > 0:
                print(f"  Retention rate: {stats['valid']/stats['has_target']*100:.1f}% of target images")
            
            # 創建過濾後的資料集
            if valid_indices:
                filtered_splits[split_name] = split_data.select(valid_indices)
                # 應用映射
                filtered_splits[split_name] = filtered_splits[split_name].map(
                    lambda x: self.check_and_remap_example(x, is_primary=is_primary)[1],
                    desc=f"Remapping {split_name}"
                )
        
        return DatasetDict(filtered_splits) if filtered_splits else None
    
    def merge_datasets(self, primary_dataset, secondary_dataset=None):
        """合併主要和次要資料集"""
        merged_splits = {}
        
        for split_name in primary_dataset.keys():
            print(f"\nMerging {split_name} split...")
            
            primary_split = primary_dataset[split_name]
            print(f"  {self.primary_config['name']} {split_name}: {len(primary_split)} images")
            
            if secondary_dataset and split_name in secondary_dataset:
                secondary_split = secondary_dataset[split_name]
                print(f"  {self.secondary_config['name']} {split_name} (filtered): {len(secondary_split)} images")
                
                # 合併
                merged_split = concatenate_datasets([primary_split, secondary_split])
                print(f"  Merged {split_name}: {len(merged_split)} images")
            else:
                merged_split = primary_split
                if secondary_dataset:
                    print(f"  No secondary data for {split_name}, using primary only")
            
            merged_splits[split_name] = merged_split
        
        return DatasetDict(merged_splits)
    
    def print_category_statistics(self, dataset, dataset_name):
        """顯示資料集的類別統計"""
        print(f"\n{'='*60}")
        print(f"Category statistics for {dataset_name}")
        print(f"{'='*60}")
        
        # 建立類別名稱到 ID 的映射
        class_name_to_id = {name: idx for idx, name in enumerate(self.unified_classes)}
        
        for split_name in dataset.keys():
            print(f"\n{split_name} split:")
            category_counts = {}
            
            for example in dataset[split_name]:
                if 'objects' in example and example['objects'] is not None:
                    for cat in example['objects'].get('category', []):
                        # 處理可能是 ID 或名稱的情況
                        if isinstance(cat, str):
                            # 如果是字串，從映射中取得 ID
                            cat_id = class_name_to_id.get(cat)
                            if cat_id is None:
                                continue  # 忽略未知類別
                        else:
                            # 如果是數字，直接使用
                            cat_id = int(cat)
                        
                        category_counts[cat_id] = category_counts.get(cat_id, 0) + 1
            
            if not category_counts:
                print("  No objects found")
                continue
                
            for cat_id in sorted(category_counts.keys()):
                class_name = self.unified_classes[cat_id] if cat_id < len(self.unified_classes) else f"Unknown({cat_id})"
                print(f"  Cat. ID {cat_id:2d} ({class_name:25s}): {category_counts[cat_id]:6d} instances")

    
    def run(self):
        """執行完整的合併流程"""
        print("="*60)
        print("Generic Dataset Merge Tool")
        print("="*60)
        print(f"Experiment: {self.config['experiment']['name']}")
        print(f"Description: {self.config['experiment']['description']}")
        print(f"Primary dataset: {self.primary_config['path']}")
        if self.secondary_config:
            print(f"Secondary dataset: {self.secondary_config['path']}")
        print(f"Output: {self.output_config['merged_dataset']}")
        print("="*60)
        
        # 載入主要資料集
        print(f"\nLoading primary dataset ({self.primary_config['name']})...")
        primary_path = self.primary_config['path']
        if Path(primary_path).exists():
            primary_dataset = load_from_disk(primary_path)
        else:
            primary_dataset = load_dataset(primary_path)
        
        print(f"Primary dataset splits: {list(primary_dataset.keys())}")
        for split in primary_dataset.keys():
            print(f"  {split}: {len(primary_dataset[split])} images")
        
        # 如果 primary 需要過濾和映射（有 class_mapping），則處理
        if self.primary_class_mapping:
            print("\n" + "="*60)
            print(f"Filtering and remapping primary dataset ({self.primary_config['name']})...")
            print("="*60)
            primary_dataset = self.filter_and_remap_dataset(
                primary_dataset,
                self.primary_config['name'],
                is_primary=True
            )
            
            if primary_dataset:
                print("\nFiltered primary dataset:")
                for split in primary_dataset.keys():
                    print(f"  {split}: {len(primary_dataset[split])} images")
            else:
                print("\nNo valid data found in primary dataset!")
                return
        
        # 載入並過濾次要資料集
        secondary_dataset = None
        if self.secondary_config:
            print(f"\nLoading secondary dataset ({self.secondary_config['name']})...")
            secondary_path = self.secondary_config['path']
            if Path(secondary_path).exists():
                secondary_raw = load_from_disk(secondary_path)
            else:
                secondary_raw = load_dataset(secondary_path)
            
            print(f"Secondary dataset splits: {list(secondary_raw.keys())}")
            for split in secondary_raw.keys():
                print(f"  {split}: {len(secondary_raw[split])} images")
            
            # 過濾次要資料集
            print("\n" + "="*60)
            print(f"Filtering secondary dataset ({self.secondary_config['name']})...")
            print("="*60)
            secondary_dataset = self.filter_and_remap_dataset(
                secondary_raw, 
                self.secondary_config['name']
            )
            
            if secondary_dataset:
                print("\nFiltered secondary dataset:")
                for split in secondary_dataset.keys():
                    print(f"  {split}: {len(secondary_dataset[split])} images")
            else:
                print("\nNo valid data found in secondary dataset!")
        
        # 合併資料集
        print("\n" + "="*60)
        print("Merging datasets...")
        print("="*60)
        merged_dataset = self.merge_datasets(primary_dataset, secondary_dataset)
        
        # 儲存
        output_path = self.output_config['merged_dataset']
        print(f"\nSaving merged dataset to {output_path}...")
        merged_dataset.save_to_disk(output_path)
        
        # 顯示統計資訊
        self.print_category_statistics(merged_dataset, "Merged Dataset")
        
        # 儲存類別列表
        classes_path = Path(self.output_config['classes_file'])
        classes_path.parent.mkdir(parents=True, exist_ok=True)
        with open(classes_path, 'w', encoding='utf-8') as f:
            for class_name in self.unified_classes:
                f.write(f"{class_name}\n")
        
        print(f"\n{'='*60}")
        print("Merge complete!")
        print(f"{'='*60}")
        print(f"Merged dataset saved to: {output_path}")
        print(f"Classes saved to: {classes_path}")
        print(f"\nTotal classes: {len(self.unified_classes)}")
        print("Classes:")
        for i, class_name in enumerate(self.unified_classes):
            print(f"  {i:2d}: {class_name}")
        
        print("\nNext steps:")
        print(f"1. Convert to YOLO format:")
        print(f"   python convert_to_yolo_format.py --input {output_path} --output {self.output_config['yolo_dataset']} --classes {classes_path}")
        print(f"2. Train RT-DETR:")
        print(f"   python train_rtdetr.py --data {self.output_config['yolo_dataset']}/dataset.yaml --epochs 300")


def main():
    parser = argparse.ArgumentParser(
        description='Generic dataset merge tool with YAML configuration',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use config file
  python merge_datasets.py --config configs/spscd_plus_buoy.yaml
  
  # Override specific options
  python merge_datasets.py --config configs/spscd_plus_buoy.yaml --output my_dataset
        """
    )
    parser.add_argument('--config', type=str, required=True,
                        help='Path to YAML configuration file')
    parser.add_argument('--output', type=str, default=None,
                        help='Override output path from config')
    parser.add_argument('--classes-output', type=str, default=None,
                        help='Override classes output path from config')
    
    args = parser.parse_args()
    
    # 創建合併器並執行
    merger = DatasetMerger(args.config)
    
    # 覆寫輸出路徑（如果有指定）
    if args.output:
        merger.output_config['merged_dataset'] = args.output
        merger.output_config['yolo_dataset'] = f"{args.output}_yolo"
    if args.classes_output:
        merger.output_config['classes_file'] = args.classes_output
    
    merger.run()


if __name__ == '__main__':
    main()
