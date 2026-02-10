# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- GPU monitoring with nvidia-ml-py3 (temperature, utilization, memory, power)
- Automatic validation after training with named output directories
- HuggingFace integration for automatic model and dataset uploads
- Validation script (`validate_rtdetr.py`) and shell wrapper (`validate.sh`)
- Support for fine-tuning with separate dataset configuration
- Dataset YAML upload to HuggingFace repositories
- Validation results upload (curves, confusion matrices, predictions)
- Comprehensive README in model repositories

### Changed
- Updated `.gitignore` to exclude all converted datasets and training outputs
- Improved validation output naming to match experiment names
- Enhanced README with GPU monitoring information

### Fixed
- Validation curve filenames (BoxP_curve.png vs P_curve.png)
- Primary dataset class mapping in merge_datasets.py
- Model argument validation to accept custom model paths

## [1.0.0] - 2025-12-22

### Added
- Initial release with RT-DETR training pipeline
- YAML-based dataset merging system
- SPSCD + SMD Buoy integration
- Support for 13 classes (12 ships + Buoy)
- Training scripts with HuggingFace push
- YOLO format conversion
- Category mapping documentation

### Features
- Generic dataset merger with filtering
- Class mapping support (string and integer categories)
- Two-stage training support (base + fine-tuning)
- Automatic checkpoint resume
- Mixed precision training (AMP)
- TensorBoard logging
