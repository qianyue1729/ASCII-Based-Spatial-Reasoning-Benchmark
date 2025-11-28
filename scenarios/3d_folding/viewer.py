#!/usr/bin/env python3
import json
import os
import sys
import random

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset(path):
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Dataset not found at {path}")
        sys.exit(1)

def print_sample(sample):
    clear_screen()
    print("=" * 60)
    print(f"ID: {sample['id']} | Difficulty: {sample['difficulty']}")
    print(f"Type: {sample['polyhedron_type']} | Net: {sample.get('net_type', 'N/A')}")
    
    # Show transformation info if available
    if 'transform_meta' in sample:
        rot = sample['transform_meta'].get('rotations', 0) * 90
        flip = "Yes" if sample['transform_meta'].get('flipped') else "No"
        print(f"Transform: Rotated {rot}°, Flipped: {flip}")
        
    print("-" * 60)
    print("ASCII Net:")
    print(sample['ascii_net'])
    print("-" * 60)
    
    for i, q in enumerate(sample['questions']):
        print(f"Question {i+1}:")
        print(q['question'])
        print(f"Answer: {q['answer']}")
        print("-" * 30)
    
    print("=" * 60)

def main():
    # Try to locate the enhanced dataset
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dataset_path = os.path.join(base_dir, "data-enhanced", "3d_folding", "3d_folding_dataset.json")
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        # Fallback to old location if needed, or just prompt user
        dataset_path = input("Enter path to dataset file: ").strip()

    dataset = load_dataset(dataset_path)
    total = len(dataset)
    print(f"Loaded {total} samples.")
    
    current_idx = 0
    while True:
        sample = dataset[current_idx]
        print_sample(sample)
        
        print(f"\nSample {current_idx + 1}/{total}")
        cmd = input("[n]ext, [p]rev, [r]andom, [q]uit, or jump to ID: ").strip().lower()
        
        if cmd == 'q':
            break
        elif cmd == 'n' or cmd == '':
            current_idx = (current_idx + 1) % total
        elif cmd == 'p':
            current_idx = (current_idx - 1 + total) % total
        elif cmd == 'r':
            current_idx = random.randint(0, total - 1)
        elif cmd.isdigit():
            idx = int(cmd) - 1
            if 0 <= idx < total:
                current_idx = idx
        else:
            # Try to find by ID string
            found = False
            for i, s in enumerate(dataset):
                if s['id'] == cmd or s['id'].endswith(cmd):
                    current_idx = i
                    found = True
                    break
            if not found:
                input("ID not found. Press Enter...")

if __name__ == "__main__":
    main()

