#!/usr/bin/env python3
"""
Validator for ASCII Ray Tracing dataset.
"""

import json
import os
from typing import Dict, List, Tuple

from generator import AsciiRayTracingGenerator, RayTracingWorld, GridConfig

Coord = Tuple[int, int]


def _rebuild_world(sample: Dict) -> RayTracingWorld:
    cfg = GridConfig(rows=len(sample["grid"]), cols=len(sample["grid"][0]))
    world = RayTracingWorld(cfg)
    # start from walls, then overwrite with sample grid contents
    for r, line in enumerate(sample["grid"]):
        for c, ch in enumerate(line):
            world.grid[r][c] = ch
    # reconstruct S, targets, mirrors from fields
    S = tuple(sample["S"])
    world.S = S
    for name, pos in sample.get("targets", {}).items():
        world.targets[name] = tuple(pos)
    for m in sample.get("mirrors", []):
        pos = tuple(m["pos"])
        mtype = m["type"]
        world.mirrors[pos] = mtype
    return world


def validate_dataset(path: str = "../../data/ascii_ray_tracing/ascii_ray_tracing_dataset.json") -> bool:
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

        for field in ["grid", "S", "questions"]:
            if field not in sample:
                errors.append(f"{sid}: missing field '{field}'")
                continue

        world = _rebuild_world(sample)

        for q in sample["questions"]:
            qtype = q.get("type")
            ans = q.get("answer")

            if qtype == "direct_visibility":
                meta = q.get("meta", {})
                S = tuple(meta.get("S", sample["S"]))  # fallback
                T = tuple(meta.get("T", list(sample["targets"].values())[0]))
                visible, _, blocking = world.line_of_sight(S, T)
                expected = "visible" if visible else "blocked"
                if ans != expected:
                    errors.append(f"{sid}: direct_visibility answer mismatch (got {ans}, expected {expected})")

            elif qtype == "safe_hide":
                # recompute visibility for candidates to see which are blocked
                meta = q.get("meta", {})
                S = tuple(meta.get("S", sample["S"]))
                candidates = [tuple(p) for p in meta.get("candidates", [])]
                if len(candidates) < 2:
                    continue
                vis_results: List[bool] = []
                for pos in candidates:
                    visible, _, _ = world.line_of_sight(S, pos)
                    vis_results.append(visible)
                safe_positions = [pos for pos, vis in zip(candidates, vis_results) if not vis]
                if safe_positions:
                    expected_list = safe_positions
                else:
                    expected_list = candidates
                expected_str = ", ".join(str(tuple(p)) for p in expected_list)
                if ans != expected_str:
                    errors.append(f"{sid}: safe_hide answer mismatch (got {ans}, expected {expected_str})")

            elif qtype == "mirror_ray":
                meta = q.get("meta", {})
                S = tuple(meta.get("S", sample["S"]))
                dir_name = meta.get("direction")
                directions = {
                    "up": (-1, 0),
                    "down": (1, 0),
                    "left": (0, -1),
                    "right": (0, 1),
                }
                if dir_name not in directions:
                    errors.append(f"{sid}: invalid direction {dir_name}")
                    continue
                dir_vec = directions[dir_name]
                hit, _, _ = world.trace_ray(S, dir_vec)
                expected = hit if hit is not None else "none"
                if ans != expected:
                    errors.append(f"{sid}: mirror_ray answer mismatch (got {ans}, expected {expected})")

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
