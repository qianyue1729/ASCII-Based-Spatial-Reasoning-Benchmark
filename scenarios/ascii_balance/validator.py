#!/usr/bin/env python3
"""
Validator for ASCII Balance dataset.
"""

import json
import os
from typing import Dict, List

from generator import ASCIIBalanceGenerator, Tower, Block, BalanceConfig


def validate_dataset(path: str = "../../data/ascii_balance/ascii_balance_dataset.json") -> bool:
    if not os.path.exists(path):
        print(f"Dataset not found: {path}")
        return False

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"=== Validating {path} ===")
    print(f"Total samples: {len(data)}")

    cfg = BalanceConfig()
    errors: List[str] = []

    for sample in data:
        sid = sample.get("id", "<unknown>")
        diff = sample.get("difficulty")
        
        if diff not in (1, 2, 3):
            errors.append(f"{sid}: invalid difficulty {diff}")
            continue

        for field in ["tower_ascii", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        tower_ascii = sample["tower_ascii"]
        if not isinstance(tower_ascii, list):
            errors.append(f"{sid}: tower_ascii should be list of strings")
            continue

        # Validate questions
        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")
            meta = q.get("meta", {})

            if qtype == "stability_prediction":
                # Check answer is valid stability result
                valid_answers = ["stable", "tips left", "tips right", "unstable"]
                if ans not in valid_answers:
                    errors.append(f"{sid}: stability_prediction invalid answer {ans}")

            elif qtype == "critical_block":
                # Check answer is a single letter (block name)
                if not isinstance(ans, str) or len(ans) != 1 or not ans.isalpha():
                    errors.append(f"{sid}: critical_block invalid answer format {ans}")
                
                # Check if the block exists in the tower
                blocks_meta = sample.get("meta", {}).get("blocks", [])
                if blocks_meta:
                    block_names = [b[0] for b in blocks_meta]
                    if ans not in block_names:
                        errors.append(f"{sid}: critical_block answer {ans} not in tower blocks {block_names}")

            else:
                errors.append(f"{sid}: unknown question type {qtype}")

        # Basic tower structure validation
        try:
            # Reconstruct tower from meta data if available
            blocks_meta = sample.get("meta", {}).get("blocks")
            if blocks_meta:
                tower = Tower(cfg)
                for name, start_col, width, level in blocks_meta:
                    tower.add_block(name, start_col, width, level)
                
                # Check if all blocks have valid positions
                for block in tower.blocks:
                    if block.start_col < 0 or block.width <= 0 or block.level <= 0:
                        errors.append(f"{sid}: invalid block parameters for {block.name}")
        except Exception as e:
            errors.append(f"{sid}: tower reconstruction error: {e}")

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
