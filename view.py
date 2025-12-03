#!/usr/bin/env python3
"""
Unified Dataset Viewer
Allows viewing any ASCII dataset from the root directory
"""
import os
import sys
import subprocess

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from config import DATASETS, DATASET_CONFIG

def list_datasets():
    """List all available datasets"""
    print("\n" + "="*60)
    print("ASCII Dataset Viewer")
    print("="*60)
    print("\nAvailable Datasets:")
    for i, dataset_name in enumerate(DATASETS, 1):
        config = DATASET_CONFIG[dataset_name]
        print(f"  {i}. {dataset_name:25s} - {config['name']}")
    print("="*60)

def view_dataset(dataset_name):
    """View a specific dataset"""
    if dataset_name not in DATASETS:
        print(f"Error: Dataset '{dataset_name}' not found")
        return False
    
    viewer_path = os.path.join(PROJECT_ROOT, "scenarios", dataset_name, "view_dataset.py")
    
    if not os.path.exists(viewer_path):
        print(f"Error: Viewer not found at {viewer_path}")
        return False
    
    print(f"\nLaunching viewer for {dataset_name}...")
    try:
        subprocess.run([sys.executable, viewer_path])
        return True
    except KeyboardInterrupt:
        print("\nExited")
        return True
    except Exception as e:
        print(f"Error launching viewer: {e}")
        return False

def main():
    """Main function"""
    if len(sys.argv) > 1:
        # Direct dataset name provided
        dataset_name = sys.argv[1]
        view_dataset(dataset_name)
    else:
        # Interactive mode
        while True:
            list_datasets()
            print("\nOptions:")
            print("  Enter dataset number or name to view")
            print("  'q' to quit")
            
            choice = input("\nYour choice: ").strip()
            
            if choice.lower() == 'q':
                break
            
            # Check if it's a number
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(DATASETS):
                    dataset_name = DATASETS[idx]
                    view_dataset(dataset_name)
                else:
                    print(f"Error: Invalid number. Please enter 1-{len(DATASETS)}")
            elif choice in DATASETS:
                view_dataset(choice)
            else:
                print(f"Error: '{choice}' is not a valid dataset name")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited")

