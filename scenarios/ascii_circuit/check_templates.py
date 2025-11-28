#!/usr/bin/env python3
"""
Template Checker for ASCII Circuit.
Iterates through all templates in manual_templates.py and renders them.
Helps the user verify visual quality and logic correctness.
"""

import os
import sys
import json

# Add path to import local modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from manual_templates import TEMPLATES
    from generator import ManualTemplateGenerator
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

def main():
    # Check for command line argument to filter by index
    target_index = None
    if len(sys.argv) > 1:
        try:
            target_index = int(sys.argv[1])
        except ValueError:
            print("Usage: python3 check_templates.py [index]")
            sys.exit(1)

    print(f"Loaded {len(TEMPLATES)} templates from manual_templates.py")
    print("="*60)
    
    success_count = 0
    fail_count = 0
    
    for i, tmpl in enumerate(TEMPLATES):
        # If target_index is specified, skip others
        if target_index is not None and i != target_index:
            continue

        # Create a fresh generator for each template to avoid deduplication collisions
        gen = ManualTemplateGenerator()
        
        print(f"\n--- Template Index: {i} ---")
        print(f"Difficulty: {tmpl.get('difficulty')}, Logic: {tmpl.get('logic_type')}")
        
        # Attempt generation
        try:
            # Try up to 5 times to get a valid sample (in case of random collisions)
            sample = None
            for _ in range(5):
                sample = gen.generate_sample(tmpl)
                if sample: break
            
            if sample:
                print("Render SUCCESS:")
                print("-" * 20)
                for line in sample['flowchart']:
                    print(line)
                print("-" * 20)
                q = sample['questions'][0]
                print(f"Question: {q['question']}")
                print(f"Answer:   {q['answer']}")
                success_count += 1
            else:
                print("Render FAILED: Generator returned None (Check placeholders?)")
                print(f"Raw Template:\n{tmpl.get('template')}")
                fail_count += 1
                
        except Exception as e:
            print(f"Render EXCEPTION: {e}")
            fail_count += 1
            
        print("="*60)

    print(f"\nSummary: {success_count} passed, {fail_count} failed.")

if __name__ == "__main__":
    main()
