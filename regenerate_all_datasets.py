#!/usr/bin/env python3
"""
Script to regenerate all datasets with deduplication.
"""

import os
import subprocess
import sys

# List of scenarios to regenerate
scenarios = [
    "3d_folding",
    "ascii_ray_tracing", 
    "tetris_logic",
    "ascii_data_analyst",
    "ascii_circuit",
    "cellular_automata",
    "ascii_balance",
    "ascii_mechanism"
]

def run_generator(scenario_path):
    """Run a generator and capture output."""
    try:
        result = subprocess.run(
            ["python", "generator.py"],
            cwd=scenario_path,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        print(f"\n=== {scenario_path} ===")
        print("STDOUT:")
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        if result.returncode != 0:
            print(f"ERROR: Generator failed with return code {result.returncode}")
            return False
        
        return True
        
    except subprocess.TimeoutExpired:
        print(f"ERROR: Generator timed out for {scenario_path}")
        return False
    except Exception as e:
        print(f"ERROR: Exception running generator for {scenario_path}: {e}")
        return False

def main():
    print("Regenerating all datasets with deduplication...")
    
    success_count = 0
    total_count = len(scenarios)
    
    for scenario in scenarios:
        scenario_path = f"scenarios/{scenario}"
        
        if os.path.exists(scenario_path):
            print(f"\nProcessing {scenario}...")
            if run_generator(scenario_path):
                success_count += 1
            else:
                print(f"Failed to generate dataset for {scenario}")
        else:
            print(f"Scenario path not found: {scenario_path}")
    
    print(f"\n=== Summary ===")
    print(f"Successfully regenerated: {success_count}/{total_count} datasets")
    
    if success_count < total_count:
        print("Some datasets failed to regenerate. Check the output above for details.")
        sys.exit(1)
    else:
        print("All datasets regenerated successfully!")

if __name__ == "__main__":
    main()
