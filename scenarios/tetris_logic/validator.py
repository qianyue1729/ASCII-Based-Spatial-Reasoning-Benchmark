#!/usr/bin/env python3
"""
Validator for Tetris Logic dataset.
"""

import json
import os
from typing import Dict, List

from generator import TetrisLogicGenerator, TetrisBlock, TetrisWell, TetrisConfig


def validate_dataset(path: str = "../../data/tetris_logic/tetris_logic_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    cfg = TetrisConfig()
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["piece_type", "piece_ascii", "well_ascii", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        piece_type = sample["piece_type"]
        if piece_type not in TetrisBlock.PIECES:
            errors.append(f"{sid}: invalid piece type {piece_type}")
            continue

        # Reconstruct well from ASCII (simplified validation)
        well_lines = sample["well_ascii"]
        if len(well_lines) != cfg.well_height + 1:  # +1 for bottom border
            errors.append(f"{sid}: incorrect well height")
            continue

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "drop_prediction":
                # Validate drop prediction logic
                piece_coords = meta.get("piece_coords", [])
                start_col = meta.get("start_col")
                expected_row = meta.get("final_row")
                
                if ans != expected_row:
                    errors.append(f"{sid}: drop_prediction answer mismatch")

            elif qtype == "optimal_placement":
                # For line clearing, we trust the generator's logic
                # but check that answer is a valid column
                try:
                    col = int(ans)
                    if not (0 <= col < cfg.well_width):
                        errors.append(f"{sid}: optimal_placement invalid column {col}")
                except (ValueError, TypeError):
                    errors.append(f"{sid}: optimal_placement answer not integer")

            elif qtype == "rotation_optimization":
                # Check rotation is valid (0-3)
                try:
                    rotation = int(ans)
                    if not (0 <= rotation <= 3):
                        errors.append(f"{sid}: rotation_optimization invalid rotation {rotation}")
                except (ValueError, TypeError):
                    errors.append(f"{sid}: rotation_optimization answer not integer")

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
