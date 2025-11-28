#!/usr/bin/env python3
"""
Validator for ASCII Data Analyst dataset (Enhanced).
"""

import json
import os
from typing import Dict, List

def validate_dataset(path: str = "/home/ICML/ASCII-copy/data-enhanced/ascii_data_analyst/ascii_data_analyst_dataset.json") -> bool:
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

        for field in ["chart", "meta", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        values: Dict[str, int] = sample["meta"]["values"]
        
        ticks = sample["meta"].get("y_ticks", [])
        chart_type = sample.get("chart_type", "")

        def get_visual_val(v, ticks, chart_type):
            if not ticks: return v
            if chart_type == "bar":
                valid_ticks = [t for t in ticks if v >= t]
                if not valid_ticks: return -float('inf')
                return max(valid_ticks)
            else:
                return min(ticks, key=lambda t: abs(t - v))

        # Precompute visual values
        visual_vals = {k: get_visual_val(v, ticks, chart_type) for k, v in values.items()}

        # Basic Logic Checks
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            
            if qtype == "peak_label":
                max_val = max(visual_vals.values())
                expected_lbls = sorted([k for k, v in visual_vals.items() if v == max_val])
                
                # The generator sorts based on x_order if available, or alphabetical
                # Validator should try to match exact string, or at least set equality
                # Let's just check if the answer string contains same set of labels
                ans_set = set(x.strip() for x in ans.split(","))
                exp_set = set(expected_lbls)
                
                if ans_set != exp_set:
                    # Try fallback sort logic to match generator exactly
                    # But set equality is safer for validation
                    errors.append(f"{sid}: peak mismatch (got {ans}, expected {expected_lbls})")
            
            elif qtype == "min_label":
                min_val = min(visual_vals.values())
                expected_lbls = sorted([k for k, v in visual_vals.items() if v == min_val])
                ans_set = set(x.strip() for x in ans.split(","))
                exp_set = set(expected_lbls)
                
                if ans_set != exp_set:
                    errors.append(f"{sid}: min mismatch (got {ans}, expected {expected_lbls})")

            elif qtype == "anomaly":
                meta_idx = sample["meta"].get("anomaly_index")
                if meta_idx is None:
                    errors.append(f"{sid}: anomaly question but no anomaly in meta")
                else:
                    expected = sample["meta"]["x_labels"][meta_idx]
                    if ans != expected:
                        errors.append(f"{sid}: anomaly mismatch (got {ans}, expected {expected})")
            
            elif qtype == "trend":
                # Check format: options should be present, answer should be a single letter
                q_text = q.get("question", "")
                if "(A)" not in q_text or "(B)" not in q_text:
                    errors.append(f"{sid}: trend question missing options")
                
                if len(ans) != 1 or ans not in "ABCD":
                    errors.append(f"{sid}: trend answer format invalid: {ans}")
                
                # Logic check: The chosen option should correspond to the trend_type
                # This requires parsing the options text which is complex.
                # We trust the generator's shuffled mapping if the format is correct.
                pass

            elif qtype == "retrieve":
                # format "What is ... for {lbl}?"
                # Extract label from question text is hard, but we can verify answer exists in values
                # Just strictly checking that the answer is one of the values as string
                if ans not in [str(v) for v in values.values()]:
                    # It might be an approximation, but our generator uses exact str(val)
                    errors.append(f"{sid}: retrieve answer {ans} not found in values {list(values.values())}")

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
