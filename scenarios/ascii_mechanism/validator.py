#!/usr/bin/env python3
"""
Validator for ASCII Mechanism dataset.
"""

import json
import os
from typing import Dict, List

from generator import ASCIIMechanismGenerator, MechanismSystem, MechanismConfig, RotationDirection, ConnectionType


def validate_dataset(path: str = "../../data/ascii_mechanism/ascii_mechanism_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    cfg = MechanismConfig()
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["mechanism_ascii", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        mechanism_ascii = sample["mechanism_ascii"]
        if not isinstance(mechanism_ascii, list):
            errors.append(f"{sid}: mechanism_ascii should be list of strings")
            continue

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "rotation_propagation":
                # Check answer is valid rotation
                valid_answers = ["clockwise", "counterclockwise", "jammed", "not rotating"]
                if ans not in valid_answers:
                    errors.append(f"{sid}: rotation_propagation invalid answer {ans}")
                
                # Validate meta data
                drive_gear = meta.get("drive_gear")
                target_gear = meta.get("target_gear")
                all_rotations = meta.get("all_rotations", {})
                
                if not drive_gear or not target_gear:
                    errors.append(f"{sid}: rotation_propagation missing drive/target gear in meta")
                
                if target_gear in all_rotations:
                    expected_rotation = all_rotations[target_gear]
                    # Map rotation enum values to answer strings
                    rotation_map = {
                        "clockwise": "clockwise",
                        "counterclockwise": "counterclockwise", 
                        "jammed": "jammed",
                        "none": "not rotating"
                    }
                    expected_answer = rotation_map.get(expected_rotation, "not rotating")
                    
                    if ans != expected_answer:
                        errors.append(f"{sid}: rotation_propagation answer mismatch: got {ans}, expected {expected_answer}")

            elif qtype == "branch_analysis":
                # Check answer is valid branch comparison
                valid_answers = ["same direction", "opposite directions", "at least one not rotating"]
                if ans not in valid_answers:
                    errors.append(f"{sid}: branch_analysis invalid answer {ans}")

            elif qtype == "jam_detection":
                # Check answer is valid jam status
                valid_answers = ["works normally", "jams"]
                if ans not in valid_answers:
                    errors.append(f"{sid}: jam_detection invalid answer {ans}")
                
                # Validate jam detection logic
                has_jam = meta.get("has_jam", False)
                expected_answer = "jams" if has_jam else "works normally"
                
                if ans != expected_answer:
                    errors.append(f"{sid}: jam_detection answer mismatch: got {ans}, expected {expected_answer}")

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
