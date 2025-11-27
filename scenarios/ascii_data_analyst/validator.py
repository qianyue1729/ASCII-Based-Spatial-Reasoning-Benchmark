#!/usr/bin/env python3
"""
Validator for ASCII Data Analyst dataset.
"""

import json
import os
from typing import Dict, List

from generator import AsciiChartGenerator, ChartConfig


def validate_dataset(path: str = "../../data/ascii_data_analyst/ascii_data_analyst_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    gen = AsciiChartGenerator(ChartConfig())
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["chart", "axis", "values", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        values: Dict[str, int] = sample["values"]
        months = list(values.keys())

        # recompute expected answers
        peak = gen._peak_month(values)
        min_m = gen._min_month(values)
        next_val = gen._extrapolate_next(values, months)
        anomaly = sample.get("meta", {}).get("anomaly_month")

        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")

            if qtype == "peak_month":
                if ans != peak:
                    errors.append(f"{sid}: peak_month mismatch (got {ans}, expected {peak})")

            elif qtype == "anomaly_month":
                if anomaly is None:
                    errors.append(f"{sid}: anomaly_month question but no anomaly in meta")
                elif ans != anomaly:
                    errors.append(f"{sid}: anomaly_month mismatch (got {ans}, expected {anomaly})")

            elif qtype == "next_value":
                try:
                    got = int(ans)
                except Exception:
                    errors.append(f"{sid}: next_value answer not int: {ans}")
                    continue
                if got != next_val:
                    errors.append(f"{sid}: next_value mismatch (got {got}, expected {next_val})")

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
