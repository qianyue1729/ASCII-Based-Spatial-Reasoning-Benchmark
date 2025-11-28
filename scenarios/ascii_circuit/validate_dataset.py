#!/usr/bin/env python3
"""
Validator for ASCII Circuit Dataset.
Checks JSON structure, field integrity, and basic logic validity.
"""

import json
import os
import sys

def validate_dataset(file_path):
    print(f"Validating: {file_path}")
    
    if not os.path.exists(file_path):
        print("Error: File not found.")
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format - {e}")
        return False

    if not isinstance(data, list):
        print("Error: Root element must be a list.")
        return False

    print(f"Total Samples: {len(data)}")
    
    errors = []
    warnings = []
    
    required_fields = ['id', 'difficulty', 'flowchart', 'questions', 'meta']
    
    for i, item in enumerate(data):
        item_id = item.get('id', f'index_{i}')
        
        # Check required fields
        for field in required_fields:
            if field not in item:
                errors.append(f"[{item_id}] Missing field: {field}")
        
        # Check Flowchart
        if 'flowchart' in item:
            fc = item['flowchart']
            if not isinstance(fc, list) or not fc:
                errors.append(f"[{item_id}] 'flowchart' must be a non-empty list of strings.")
            else:
                # Optional: Check minimum dimensions
                if len(fc) < 3:
                    warnings.append(f"[{item_id}] Flowchart is very short ({len(fc)} lines).")

        # Check Questions
        if 'questions' in item:
            qs = item['questions']
            if not isinstance(qs, list) or not qs:
                errors.append(f"[{item_id}] 'questions' must be a non-empty list.")
            else:
                for q_idx, q in enumerate(qs):
                    if not all(k in q for k in ['type', 'question', 'answer']):
                        errors.append(f"[{item_id}] Q#{q_idx} missing type/question/answer keys.")
                    
                    # Basic Answer Check
                    ans = str(q.get('answer', ''))
                    if not ans.strip():
                        warnings.append(f"[{item_id}] Q#{q_idx} has empty answer.")

        # Check Meta
        if 'meta' in item:
            meta = item['meta']
            if 'type' not in meta:
                warnings.append(f"[{item_id}] Meta missing 'type'.")

    # Summary
    print("="*40)
    print("VALIDATION RESULTS")
    print("="*40)
    
    if errors:
        print(f"FAILED with {len(errors)} errors:")
        for e in errors[:20]: # Limit output
            print(f"  - {e}")
        if len(errors) > 20:
            print(f"  ... and {len(errors)-20} more.")
    else:
        print("PASSED: No critical errors found.")

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings[:10]:
            print(f"  - {w}")
            
    return len(errors) == 0

if __name__ == "__main__":
    dataset_path = "/home/ICML/ASCII-copy/data-enhanced/ascii_circuit/ascii_circuit_dataset.json"
    if len(sys.argv) > 1:
        dataset_path = sys.argv[1]
        
    validate_dataset(dataset_path)

