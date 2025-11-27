#!/usr/bin/env python3
"""
Validator for ASCII Circuit/Flowchart dataset.
"""

import json
import os
from typing import Dict, List

from generator import ASCIICircuitGenerator, ASCIIFlowchart, CircuitConfig


def validate_dataset(path: str = "../../data/ascii_circuit/ascii_circuit_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["flowchart", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        flowchart_lines = sample["flowchart"]
        if not isinstance(flowchart_lines, list):
            errors.append(f"{sid}: flowchart should be list of strings")
            continue

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "path_tracing":
                # Check answer is valid end node
                if ans not in ["EndA", "EndB"]:
                    errors.append(f"{sid}: path_tracing invalid answer {ans}")
                
                # Validate condition logic
                condition_value = meta.get("condition_value")
                if condition_value is True and ans != "EndB":
                    errors.append(f"{sid}: path_tracing logic error - True should lead to EndB")
                elif condition_value is False and ans != "EndA":
                    errors.append(f"{sid}: path_tracing logic error - False should lead to EndA")

            elif qtype == "circuit_break":
                # Check answer is yes/no
                if ans not in ["yes", "no"]:
                    errors.append(f"{sid}: circuit_break invalid answer {ans}")
                
                # Validate reachability logic (simplified check)
                broken_connection = meta.get("broken_connection")
                still_reachable = meta.get("still_reachable")
                
                if broken_connection and len(broken_connection) != 2:
                    errors.append(f"{sid}: circuit_break invalid broken_connection format")
                
                expected_ans = "yes" if still_reachable else "no"
                if ans != expected_ans:
                    errors.append(f"{sid}: circuit_break answer mismatch")

            elif qtype == "loop_detection":
                # Check answer is yes/no
                if ans not in ["yes", "no"]:
                    errors.append(f"{sid}: loop_detection invalid answer {ans}")
                
                # Validate loop detection logic
                detected_loop = meta.get("detected_loop")
                expected_ans = "yes" if detected_loop else "no"
                
                if ans != expected_ans:
                    errors.append(f"{sid}: loop_detection answer mismatch")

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
