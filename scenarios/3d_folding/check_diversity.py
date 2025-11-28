#!/usr/bin/env python3
import json
import os
import sys
from collections import Counter

def load_dataset(path):
    with open(path, 'r') as f:
        return json.load(f)

def analyze_diversity(dataset):
    total = len(dataset)
    print(f"Analyzing {total} samples...\n")
    
    # 1. Feature Diversity
    # We reconstruct the feature key roughly based on metadata
    feature_keys = []
    for s in dataset:
        # Key = Difficulty + Type + Task + (Rotation/Flip if exists) + (Target Face if exists)
        q = s['questions'][0]
        meta = q.get('meta', {})
        
        key_parts = [
            str(s['difficulty']),
            s['polyhedron_type'],
            q['type'],
            str(s.get('transform_meta', {}).get('rotations')),
            str(s.get('transform_meta', {}).get('flipped'))
        ]
        
        # Add task-specific details to distinguish further
        if 'target_face' in meta:
            key_parts.append(f"tgt:{meta['target_face']}")
        if 'rot_trans' in meta:
            key_parts.append(f"rot:{meta['rot_trans']}")
            
        feature_keys.append("|".join(key_parts))
        
    unique_features = len(set(feature_keys))
    print(f"Unique Feature Combinations: {unique_features} / {total}")
    print(f"Diversity Ratio: {unique_features/total:.2%}")
    if unique_features < total * 0.8:
        print("WARNING: High feature overlap! Many samples share the exact same structure and orientation.")
    else:
        print("OK: Good structural diversity.")
        
    print("-" * 40)

    # 2. ASCII Content Diversity
    # Check if the visual representation is unique
    ascii_hashes = [hash(s['ascii_net']) for s in dataset]
    unique_ascii = len(set(ascii_hashes))
    print(f"Unique ASCII Layouts: {unique_ascii} / {total}")
    if unique_ascii < total * 0.9:
        print("WARNING: Many ASCII nets look identical (duplicate visuals).")
    else:
        print("OK: Visuals are highly unique.")

    print("-" * 40)
    
    # 3. Distribution by Difficulty
    print("Distribution by Difficulty & Type:")
    dist = Counter()
    for s in dataset:
        dist[(s['difficulty'], s['polyhedron_type'])] += 1
        
    for (diff, ptype), count in sorted(dist.items()):
        print(f"  Diff {diff} - {ptype}: {count}")

if __name__ == "__main__":
    # Locate dataset
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(base_dir, "data-enhanced", "3d_folding", "3d_folding_dataset.json")
    
    if not os.path.exists(path):
        print(f"Dataset not found at {path}")
        sys.exit(1)
        
    ds = load_dataset(path)
    analyze_diversity(ds)

