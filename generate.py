#!/usr/bin/env python3
"""
Unified Dataset Generator
Generates all or specific ASCII datasets from the root directory
"""
import os
import sys
import subprocess
import importlib.util

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from config import DATASETS, DATASET_CONFIG, DATA_DIR

def list_datasets():
    """List all available datasets"""
    print("\n" + "="*60)
    print("ASCII Dataset Generator")
    print("="*60)
    print("\nAvailable Datasets:")
    for i, dataset_name in enumerate(DATASETS, 1):
        config = DATASET_CONFIG[dataset_name]
        print(f"  {i}. {dataset_name:25s} - {config['name']}")
    print("="*60)

def generate_dataset(dataset_name):
    """Generate a specific dataset"""
    if dataset_name not in DATASETS:
        print(f"Error: Dataset '{dataset_name}' not found")
        return False
    
    generator_path = os.path.join(PROJECT_ROOT, "scenarios", dataset_name, "generator.py")
    
    if not os.path.exists(generator_path):
        print(f"Error: Generator not found at {generator_path}")
        return False
    
    print(f"\n{'='*60}")
    print(f"Generating: {dataset_name}")
    print(f"{'='*60}")
    
    try:
        # Run the generator
        result = subprocess.run(
            [sys.executable, generator_path],
            cwd=os.path.dirname(generator_path),
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✓ Successfully generated {dataset_name}")
            return True
        else:
            print(f"✗ Failed to generate {dataset_name}")
            return False
            
    except KeyboardInterrupt:
        print("\n\nGeneration interrupted")
        return False
    except Exception as e:
        print(f"Error generating {dataset_name}: {e}")
        import traceback
        traceback.print_exc()
        return False

def generate_all():
    """Generate all datasets"""
    print(f"\n{'='*60}")
    print("Generating ALL Datasets")
    print(f"{'='*60}\n")
    
    success_count = 0
    failed = []
    
    for i, dataset_name in enumerate(DATASETS, 1):
        print(f"\n[{i}/{len(DATASETS)}] Processing {dataset_name}...")
        if generate_dataset(dataset_name):
            success_count += 1
        else:
            failed.append(dataset_name)
    
    # Summary
    print(f"\n{'='*60}")
    print("Generation Summary")
    print(f"{'='*60}")
    print(f"Total datasets: {len(DATASETS)}")
    print(f"Successfully generated: {success_count}")
    print(f"Failed: {len(failed)}")
    
    if failed:
        print(f"\nFailed datasets:")
        for name in failed:
            print(f"  - {name}")
    
    print(f"{'='*60}\n")

def main():
    """Main function"""
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if arg == 'all':
            # Generate all datasets
            generate_all()
        elif arg in DATASETS:
            # Generate specific dataset
            generate_dataset(arg)
        elif arg.isdigit():
            # Generate by number
            idx = int(arg) - 1
            if 0 <= idx < len(DATASETS):
                generate_dataset(DATASETS[idx])
            else:
                print(f"Error: Invalid number. Please enter 1-{len(DATASETS)}")
        else:
            print(f"Error: Unknown dataset '{arg}'")
            print(f"Usage: python generate.py [dataset_name|all|number]")
    else:
        # Interactive mode
        while True:
            list_datasets()
            print("\nOptions:")
            print("  Enter dataset number or name to generate")
            print("  'all' to generate all datasets")
            print("  'q' to quit")
            
            choice = input("\nYour choice: ").strip()
            
            if choice.lower() == 'q':
                break
            elif choice.lower() == 'all':
                generate_all()
                break
            elif choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(DATASETS):
                    generate_dataset(DATASETS[idx])
                else:
                    print(f"Error: Invalid number. Please enter 1-{len(DATASETS)}")
            elif choice in DATASETS:
                generate_dataset(choice)
            else:
                print(f"Error: '{choice}' is not a valid dataset name")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited")

