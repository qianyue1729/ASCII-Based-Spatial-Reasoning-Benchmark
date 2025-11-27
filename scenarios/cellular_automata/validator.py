#!/usr/bin/env python3
"""
Validator for Cellular Automata dataset.
"""

import json
import os
from typing import Dict, List

from generator import CellularAutomataGenerator, CellularAutomaton, CAConfig


def validate_dataset(path: str = "../../data/cellular_automata/cellular_automata_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    cfg = CAConfig()
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["rule", "current_state", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        rule = sample["rule"]
        current_state = sample["current_state"]
        
        # Validate grid format
        if not isinstance(current_state, list):
            errors.append(f"{sid}: current_state should be list of strings")
            continue
        
        if len(current_state) != cfg.grid_size:
            errors.append(f"{sid}: incorrect grid height {len(current_state)}, expected {cfg.grid_size}")
            continue

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "next_step_prediction":
                # Validate by recomputing next step
                try:
                    ca = CellularAutomaton(cfg.grid_size, rule)
                    ca.from_ascii(current_state)
                    next_ca = ca.step()
                    expected_answer = "\n".join(next_ca.to_ascii())
                    
                    if ans != expected_answer:
                        errors.append(f"{sid}: next_step_prediction answer mismatch")
                except Exception as e:
                    errors.append(f"{sid}: next_step_prediction validation error: {e}")

            elif qtype == "reverse_engineering":
                # For reverse engineering, we check if the provided answer
                # could lead to the current state (simplified validation)
                try:
                    lines = ans.split('\n')
                    if len(lines) != cfg.grid_size:
                        errors.append(f"{sid}: reverse_engineering answer wrong grid size")
                    
                    # Check if answer contains valid characters
                    for line in lines:
                        clean_line = line.replace(' ', '')
                        if not all(c in '.#' for c in clean_line):
                            errors.append(f"{sid}: reverse_engineering invalid characters in answer")
                            break
                except Exception as e:
                    errors.append(f"{sid}: reverse_engineering validation error: {e}")

            elif qtype == "stability_analysis":
                # Check answer is valid choice
                if ans not in ["A", "B", "C", "D"]:
                    errors.append(f"{sid}: stability_analysis invalid answer {ans}")
                
                # Validate behavior analysis (simplified)
                behavior = meta.get("behavior", "")
                if ans == "A" and behavior != "stable":
                    errors.append(f"{sid}: stability_analysis answer/behavior mismatch")
                elif ans == "B" and behavior != "oscillates_period_2":
                    errors.append(f"{sid}: stability_analysis answer/behavior mismatch")

            else:
                errors.append(f"{sid}: unknown question type {qtype}")

    if errors:
        print(f"\nFound {len(errors)} errors:")
        for e in errors[:20]:
            print(" -", e)
        if len(errors) > 20:
            print(" ... and", len(errors) - 20, "more")
        return False

    print("\n✅ Dataset is consistent.")
    return True


if __name__ == "__main__":
    ok = validate_dataset()
    if not ok:
        raise SystemExit(1)
