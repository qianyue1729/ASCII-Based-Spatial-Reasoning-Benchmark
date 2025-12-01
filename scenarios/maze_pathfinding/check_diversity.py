
import json
import os
from collections import Counter

def check_diversity():
    # Adjust path to point to data-enhanced
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dataset_path = os.path.join(base_dir, "data-enhanced", "maze_pathfinding", "maze_pathfinding_dataset.json")
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        return

    with open(dataset_path, 'r') as f:
        data = json.load(f)

    total_samples = len(data)
    print(f"=== Maze Pathfinding Dataset Diversity Check ===")
    print(f"Total Samples: {total_samples}")
    print("-" * 40)

    # 1. Exact Duplicates (ASCII Map)
    # For mazes, the ASCII map IS the problem. If maps are unique, samples are unique.
    ascii_maps = [item.get('ascii_maze', '') for item in data]
    unique_maps = len(set(ascii_maps))
    
    print(f"Unique Maze Structures: {unique_maps} / {total_samples}")
    if unique_maps < total_samples:
        print(f"  WARNING: {total_samples - unique_maps} exact duplicate mazes found!")
        # Find which ones are duplicates
        counts = Counter(ascii_maps)
        dupes = [m for m, c in counts.items() if c > 1]
        print(f"  Example duplicate maze:\n{dupes[0]}")
    else:
        print("  OK: All maze structures are unique.")

    print("-" * 40)
    
    # 2. Distributions
    print("Distributions:")
    
    # Difficulty
    diff_counts = Counter(item['difficulty'] for item in data)
    print(f"  Difficulty: {dict(sorted(diff_counts.items()))}")
    
    # Dimensions (WxH)
    dim_counts = Counter(f"{item['width']}x{item['height']}" for item in data)
    # Sort by width then height roughly
    sorted_dims = dict(sorted(dim_counts.items(), key=lambda x: int(x[0].split('x')[0])))
    print(f"  Dimensions (WxH): {sorted_dims}")
    
    # Reachability (Yes/No)
    reach_counts = Counter(item['questions'][0]['answer'] for item in data)
    print(f"  Answer Distribution: {dict(reach_counts)}")
    
    # Path Lengths (for reachable ones)
    path_lengths = [item['questions'][0]['meta']['path_length'] for item in data if item['questions'][0]['meta'].get('reachable')]
    if path_lengths:
        avg_len = sum(path_lengths) / len(path_lengths)
        min_len = min(path_lengths)
        max_len = max(path_lengths)
        print(f"  Path Lengths (Reachable): Min={min_len}, Max={max_len}, Avg={avg_len:.1f}")

if __name__ == "__main__":
    check_diversity()

