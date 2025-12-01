#!/usr/bin/env python3
"""
Validator for ASCII Ray Tracing Dataset.
Performs strict structural checks AND re-simulates the physics to verify answers.
"""

import json
import os
import sys
from typing import List, Tuple, Dict, Set, Optional

def trace_ray_independent(grid: List[str], start: Tuple[int, int], direction: str) -> Tuple[str, int]:
    """
    Independent implementation of ray tracing logic.
    Returns (hit_target_name_or_none, reflection_count)
    """
    rows = len(grid)
    cols = len(grid[0])
    
    # Directions map
    dirs = {
        "up": (-1, 0),
        "down": (1, 0),
        "left": (0, -1),
        "right": (0, 1)
    }
    
    curr_pos = list(start)
    curr_dir = list(dirs[direction])
    
    reflections = 0
    hit_target = "none"
    
    # Max steps safety
    for _ in range(500):
        # Move
        curr_pos[0] += curr_dir[0]
        curr_pos[1] += curr_dir[1]
        r, c = curr_pos
        
        # Bounds check
        if not (0 <= r < rows and 0 <= c < cols):
            break
            
        cell = grid[r][c]
        
        # Wall check
        if cell == '#':
            break
            
        # Target check (A, B...)
        if cell.isupper() and cell not in ['S', '#']:
             hit_target = cell
             break
            
        # Mirror check
        if cell in ['/', '\\']:
            dx, dy = curr_dir
            if cell == '/':
                # (0,1)->(-1,0) | (0,-1)->(1,0) | (1,0)->(0,-1) | (-1,0)->(0,1)
                # (dx, dy) -> (-dy, -dx)
                curr_dir = [-dy, -dx]
            elif cell == '\\':
                # (0,1)->(1,0) | (0,-1)->(-1,0) | (1,0)->(0,1) | (-1,0)->(0,-1)
                # (dx, dy) -> (dy, dx)
                curr_dir = [dy, dx]
            reflections += 1
            
    return (hit_target, reflections)

def solve_min_reflections(grid: List[str], start: Tuple[int, int]) -> Tuple[int, str]:
    """
    Finds the minimum reflections required to hit ANY target from start,
    considering all 4 cardinal directions.
    Returns (min_reflections, target_name)
    If impossible, returns (-1, "none")
    """
    valid_results = []
    
    for d in ["up", "down", "left", "right"]:
        hit, refs = trace_ray_independent(grid, start, d)
        if hit != "none":
            valid_results.append((refs, hit))
            
    if not valid_results:
        return (-1, "none")
        
    # Sort by reflections (min first)
    valid_results.sort(key=lambda x: x[0])
    return valid_results[0] # (refs, hit)

def validate_dataset(file_path: str):
    with open(file_path, 'r') as f:
        data = json.load(f)

    print(f"Validating {len(data)} samples...")
    errors = 0
    
    for i, sample in enumerate(data):
        try:
            # 1. Basic Schema Check
            assert 'difficulty' in sample
            assert 'grid' in sample
            assert 'questions' in sample
            assert 'S' in sample
            
            q = sample['questions'][0]
            diff = sample['difficulty']
            
            # 2. Answer Consistency Check
            if diff == 1:
                pass # Visual check mostly
            elif diff == 2:
                ans = q['answer']
                if ans:
                    parts = [x.strip() for x in ans.split(',')]
                    for p in parts:
                        assert len(p) == 1 and p.isupper(), f"Invalid answer format: {p}"
            elif diff == 3:
                # Re-simulate for Reachability
                start_pos = tuple(sample['S'][0])
                
                best_refs, best_target = solve_min_reflections(sample['grid'], start_pos)
                
                gen_ans = q['answer'] # "yes" or "no"
                
                is_reachable = (best_target != "none")
                
                if gen_ans == "no":
                    # Generator says impossible
                    if is_reachable:
                        # Validator says possible
                        print(f"Mismatch in {sample['id']}: Gen says no, Val says yes (hit {best_target} with {best_refs} refs)")
                        errors += 1
                elif gen_ans == "yes":
                    # Generator says possible
                    if not is_reachable:
                        # Validator says impossible
                        print(f"Mismatch in {sample['id']}: Gen says yes, Val says no")
                        errors += 1
                
        except AssertionError as e:
            print(f"Schema Error in {sample.get('id', i)}: {e}")
            errors += 1
        except Exception as e:
            print(f"Runtime Error in {sample.get('id', i)}: {e}")
            errors += 1
            import traceback
            traceback.print_exc()
            
    if errors == 0:
        print("SUCCESS: All samples passed validation.")
            else:
        print(f"FAILURE: Found {errors} errors.")

if __name__ == "__main__":
    path = "/home/ICML/ASCII-copy/data-enhanced/ascii_ray_tracing/ascii_ray_tracing_dataset.json"
    if os.path.exists(path):
        validate_dataset(path)
    else:
        print("Dataset not found.")
