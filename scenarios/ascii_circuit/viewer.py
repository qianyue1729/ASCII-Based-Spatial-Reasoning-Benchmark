#!/usr/bin/env python3
import json
import sys
import os

def view_dataset(filepath):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print(f"Loaded {len(data)} samples from {filepath}")
    
    # Show a few samples from each difficulty
    shown_counts = {1: 0, 2: 0, 3: 0}
    limit_per_diff = 2 

    for sample in data:
        diff = sample.get('difficulty', 0)
        if diff in shown_counts and shown_counts[diff] < limit_per_diff:
            print("\n" + "="*60)
            print(f"ID: {sample.get('id')} | Difficulty: {diff}")
            print("="*60)
            
            print("Flowchart:")
            print("-" * 20)
            for line in sample.get('flowchart', []):
                print(line)
            print("-" * 20)
            
            print("Questions:")
            for q in sample.get('questions', []):
                print(f"Q: {q.get('question')}")
                print(f"A: {q.get('answer')}")
            
            shown_counts[diff] += 1

    print("\nDone.")

if __name__ == "__main__":
    target_file = "/home/ICML/ASCII-copy/data-enhanced/ascii_circuit/ascii_circuit_dataset.json"
    if len(sys.argv) > 1:
        target_file = sys.argv[1]
    view_dataset(target_file)

