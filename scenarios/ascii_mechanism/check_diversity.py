
import json
import os
import collections
import hashlib

def calculate_hash(obj):
    """Calculate SHA256 hash of a JSON object."""
    s = json.dumps(obj, sort_keys=True)
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def check_diversity():
    dataset_path = os.path.join("data-enhanced", "ascii_mechanism", "ascii_mechanism_dataset.json")
    if not os.path.exists(dataset_path):
        print(f"Dataset not found: {dataset_path}")
        return

    with open(dataset_path, 'r') as f:
        data = json.load(f)

    print(f"Total Samples: {len(data)}")

    # 1. Uniqueness Check
    hashes = [calculate_hash(item) for item in data]
    unique_hashes = set(hashes)
    print(f"Unique Samples (Full JSON Hash): {len(unique_hashes)}")
    if len(unique_hashes) < len(data):
        print(f"WARNING: {len(data) - len(unique_hashes)} duplicate samples found!")

    # 2. Template Diversity
    # We use the ASCII string as a proxy for the template structure (ignoring variable names)
    # But variable names change the ASCII string.
    # So we use meta.template_idx if available, or just count unique template IDs from meta.
    template_indices = [item['meta']['template_idx'] for item in data]
    template_counts = collections.Counter(template_indices)
    print(f"\nUnique Templates Used: {len(template_counts)}")
    print(f"Avg Samples per Template: {len(data) / len(template_counts):.2f}")

    # 3. Variable Name Diversity
    # Check how many different variable mappings are used for the same template
    # (Just a sample check)
    
    # 4. Question Type Distribution
    q_types = [item['questions'][0]['type'] for item in data]
    print(f"\nQuestion Type Distribution:")
    for q_type, count in collections.Counter(q_types).items():
        print(f"  {q_type}: {count}")

    # 5. Difficulty Distribution
    difficulties = [item['difficulty'] for item in data]
    print(f"\nDifficulty Distribution:")
    for diff, count in collections.Counter(difficulties).items():
        print(f"  Level {diff}: {count}")

    # 6. Gear Count Distribution
    # Count occurrences of distinct letters in ASCII (approximate gear count)
    # Or better, infer from variable map size
    gear_counts = [len(item['meta']['var_map']) for item in data]
    print(f"\nGear Count Distribution:")
    for gc, count in sorted(collections.Counter(gear_counts).items()):
        print(f"  {gc} gears: {count}")

    # 7. Answer Distribution
    answers = [str(item['questions'][0]['answer']) for item in data]
    print(f"\nAnswer Distribution:")
    for ans, count in collections.Counter(answers).items():
        print(f"  {ans}: {count}")

if __name__ == "__main__":
    check_diversity()

