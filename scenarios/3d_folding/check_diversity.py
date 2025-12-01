
import json
import os
from collections import Counter
import re

def check_diversity():
    dataset_path = 'data0/3d_folding/3d_folding_dataset.json'
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        return

    with open(dataset_path, 'r') as f:
        data = json.load(f)

    total_samples = len(data)
    print(f"=== 3D Folding Dataset Diversity Check ===")
    print(f"Total Samples: {total_samples}")
    print("-" * 40)

    # 1. Exact Duplicates (ASCII + Question)
    samples_hashes = []
    for item in data:
        # Create a hash of the critical content
        ascii_net = item.get('ascii_net', '')
        question = item['questions'][0]['question']
        sample_hash = hash((ascii_net, question))
        samples_hashes.append(sample_hash)
    
    unique_samples = len(set(samples_hashes))
    print(f"Unique Samples (Input+Prompt): {unique_samples} / {total_samples}")
    if unique_samples < total_samples:
        print(f"  WARNING: {total_samples - unique_samples} duplicates found!")
    else:
        print("  OK: No exact duplicates.")

    # 2. Visual Diversity (Unique ASCII Nets)
    unique_ascii = len(set(item.get('ascii_net', '') for item in data))
    print(f"Unique Visual Inputs (ASCII Nets): {unique_ascii} / {total_samples}")
    print(f"  (Note: Same template with different symbols counts as unique visual)")

    # 3. Template Usage Approximation (Skeleton Diversity)
    # Replace all non-structural chars (letters, symbols) with 'X' to see the underlying shape
    # Structural chars: + - | / \ space \n
    skeletons = []
    structural_chars = set(['+', '-', '|', '/', '\\', ' ', '\n'])
    
    for item in data:
        net = item.get('ascii_net', '')
        skeleton = []
        for char in net:
            if char in structural_chars:
                skeleton.append(char)
            else:
                skeleton.append('X') # Content placeholder
        skeletons.append("".join(skeleton))
    
    unique_skeletons = len(set(skeletons))
    print(f"Unique Templates/Shapes Used (Skeleton): {unique_skeletons}")
    
    print("-" * 40)
    # 4. Distributions
    print("Distributions:")
    
    # Difficulty
    diff_counts = Counter(item['difficulty'] for item in data)
    print(f"  Difficulty: {dict(sorted(diff_counts.items()))}")
    
    # Polyhedron Type
    type_counts = Counter(item['polyhedron_type'] for item in data)
    print(f"  Polyhedron Type: {dict(type_counts)}")
    
    # Task Type
    task_counts = Counter(item['task_type'] for item in data)
    print(f"  Task Type: {dict(task_counts)}")
    
    # Question Type (Sub-tasks)
    q_type_counts = Counter(item['questions'][0]['type'] for item in data)
    print(f"  Question Sub-Type: {dict(q_type_counts)}")

    # 5. Symbol Diversity
    # Check how many unique symbols are used across the dataset
    all_symbols = set()
    symbol_pattern = re.compile(r'[^\+\-\|/\\\s]') # Regex for non-structural chars
    for item in data:
        net = item.get('ascii_net', '')
        found = symbol_pattern.findall(net)
        all_symbols.update(found)
    
    print(f"  Unique Symbols Detected in Grids: {len(all_symbols)}")
    print(f"  Symbols: {sorted(list(all_symbols))}")

if __name__ == "__main__":
    check_diversity()
