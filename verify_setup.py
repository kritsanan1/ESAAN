#!/usr/bin/env python3

import os
import sys
from pathlib import Path

print("=" * 80)
print("🎵 Isan Music MIR Dataset - Project Structure Verification")
print("=" * 80)
print()

required_dirs = [
    "data/raw/phin",
    "data/raw/khaen",
    "data/raw/ensemble",
    "data/processed",
    "data/augmented",
    "data/features",
    "data/splits/train",
    "data/splits/val",
    "data/splits/test",
    "metadata",
    "annotations",
    "dags",
    "scripts/download",
    "scripts/validation",
    "scripts/normalization",
    "scripts/feature_extraction",
    "scripts/augmentation",
    "scripts/annotation",
    "models/baseline",
    "models/checkpoints",
    "notebooks",
    "docs",
    "tests",
    "logs",
]

print("✓ Checking directory structure...")
all_exist = True
for dir_path in required_dirs:
    path = Path(dir_path)
    if path.exists():
        print(f"  ✓ {dir_path}")
    else:
        print(f"  ✗ {dir_path} (MISSING)")
        all_exist = False

print()

required_files = [
    "README.md",
    "requirements.txt",
    "setup.py",
    ".gitignore",
    "LICENSE",
    "CITATION.bib",
]

print("✓ Checking required files...")
for file_path in required_files:
    path = Path(file_path)
    if path.exists():
        print(f"  ✓ {file_path}")
    else:
        print(f"  ✗ {file_path} (MISSING)")
        all_exist = False

print()
print("=" * 80)
if all_exist:
    print("✅ PROJECT STRUCTURE VERIFICATION PASSED!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Complete Step 2: Metadata Schema design")
    print("3. Continue through remaining steps (3-10)")
    sys.exit(0)
else:
    print("❌ PROJECT STRUCTURE VERIFICATION FAILED!")
    print("=" * 80)
    print()
    print("Some directories or files are missing. Please review the structure.")
    sys.exit(1)
