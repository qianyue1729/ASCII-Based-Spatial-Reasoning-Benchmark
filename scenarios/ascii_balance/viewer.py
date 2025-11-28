#!/usr/bin/env python3
import json
import os
import sys
import random

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset(path):
    if not os.path.exists(path):
        print(f"Dataset not found at {path}")
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def view_dataset(dataset_path):
    data = load_dataset(dataset_path)
    if not data:
        return

    print(f"Loaded {len(data)} samples from {dataset_path}")
    
    while True:
        print("\nOptions:")
        print("1. View random sample")
        print("2. View by Difficulty")
        print("q. Quit")
        
        choice = input("Select option: ").strip().lower()
        
        if choice == 'q':
            break
            
        if choice == '1':
            sample = random.choice(data)
            render_sample(sample)
            
        elif choice == '2':
            diff = input("Enter difficulty (1-3): ").strip()
            try:
                diff = int(diff)
                filtered = [d for d in data if d.get('difficulty') == diff]
                if filtered:
                    sample = random.choice(filtered)
                    render_sample(sample)
                else:
                    print(f"No samples found for difficulty {diff}")
            except ValueError:
                print("Invalid difficulty")

def render_sample(sample):
    clear_screen()
    print(f"ID: {sample.get('id')} | Difficulty: {sample.get('difficulty')}")
    print("-" * 40)
    
    tower = sample.get('tower_ascii', [])
    print("TOWER STRUCTURE:")
    for line in tower:
        print(line)
        
    print("-" * 40)
    print("QUESTIONS:")
    for i, q in enumerate(sample.get('questions', [])):
        print(f"Q{i+1}: {q.get('question')}")
        print(f"A{i+1}: {q.get('answer')}")
        if 'meta' in q:
            print(f"Meta: {q['meta']}")
            
    input("\nPress Enter to continue...")

if __name__ == "__main__":
    # Default path check
    paths = [
        "../../data/ascii_balance/ascii_balance_dataset.json",
        "data/ascii_balance/ascii_balance_dataset.json",
        "ascii_balance_dataset.json"
    ]
    
    target_path = None
    for p in paths:
        if os.path.exists(p):
            target_path = p
            break
            
    if not target_path:
        # Try to find where the script is running from
        base_dir = os.path.dirname(os.path.abspath(__file__))
        target_path = os.path.join(base_dir, "../../data/ascii_balance/ascii_balance_dataset.json")

    # If argument provided, use that
    if len(sys.argv) > 1:
        target_path = sys.argv[1]
        
    view_dataset(target_path)

