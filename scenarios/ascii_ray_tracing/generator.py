#!/usr/bin/env python3
"""
ASCII Ray Tracing Data Generator

Scenario: ASCII Ray Tracing (line-of-sight & mirror reflections)
Difficulty levels:
  1. direct_visibility   - S/T, walls only, single target LOS
  2. multi_hide          - choose safe hiding spot among candidates
  3. mirror_reflection   - ray reflection with '/' and '\\'

Generates 300 samples total: 100 per difficulty.
"""

import json
import os
import random
import hashlib
import sys
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set, Any

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import Sampler

Coord = Tuple[int, int]  # (row, col)


@dataclass
class GridConfig:
    rows: int = 10
    cols: int = 20


class RayTracingWorld:
    def __init__(self, cfg: GridConfig) -> None:
        self.cfg = cfg
        self.grid = [["#" for _ in range(cfg.cols)] for _ in range(cfg.rows)]
        # carve interior as empty
        for r in range(1, cfg.rows - 1):
            for c in range(1, cfg.cols - 1):
                self.grid[r][c] = " "

        self.S: Optional[Coord] = None
        self.targets: Dict[str, Coord] = {}
        self.mirrors: Dict[Coord, str] = {}  # (r,c)->'/' or '\\'

    # ---------- utility ----------

    def in_bounds(self, pos: Coord) -> bool:
        r, c = pos
        return 0 <= r < self.cfg.rows and 0 <= c < self.cfg.cols

    def is_wall(self, pos: Coord) -> bool:
        r, c = pos
        return self.grid[r][c] == "#"

    def set_cell(self, pos: Coord, ch: str) -> None:
        r, c = pos
        self.grid[r][c] = ch

    def get_cell(self, pos: Coord) -> str:
        r, c = pos
        return self.grid[r][c]

    def place_S(self, pos: Coord) -> None:
        self.S = pos
        self.set_cell(pos, "S")

    def place_target(self, name: str, pos: Coord) -> None:
        self.targets[name] = pos
        self.set_cell(pos, name[0])  # display first char (T)

    def place_wall(self, pos: Coord) -> None:
        self.set_cell(pos, "#")

    def place_mirror(self, pos: Coord, mtype: str) -> None:
        self.mirrors[pos] = mtype
        self.set_cell(pos, mtype)

    def to_lines(self) -> List[str]:
        return ["".join(row) for row in self.grid]

    # ---------- geometry: Bresenham line for LOS ----------

    def _bresenham_line(self, start: Coord, end: Coord) -> List[Coord]:
        """Integer grid line between start and end (inclusive)."""
        (x0, y0) = start
        (x1, y1) = end
        points: List[Coord] = []

        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy

        x, y = x0, y0
        while True:
            points.append((x, y))
            if (x, y) == (x1, y1):
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        return points

    def line_of_sight(self, start: Coord, end: Coord) -> Tuple[bool, List[Coord], List[Coord]]:
        """Check LOS between start and end.

        Returns (visible, path, blocking_cells).
        """
        line = self._bresenham_line(start, end)
        blocking: List[Coord] = []
        # ignore first cell (start), check intermediate cells until end
        for pos in line[1:-1]:
            if self.is_wall(pos):
                blocking.append(pos)
        visible = len(blocking) == 0
        return visible, line, blocking

    # ---------- ray tracing with mirrors ----------

    def step_dir(self, pos: Coord, direction: Coord) -> Coord:
        return pos[0] + direction[0], pos[1] + direction[1]

    def reflect(self, direction: Coord, mirror_type: str) -> Coord:
        dx, dy = direction
        if mirror_type == "/":
            # simple 90deg reflection: (dx, dy) -> (-dy, -dx)
            return -dy, -dx
        elif mirror_type == "\\":
            # (dx, dy) -> (dy, dx)
            return dy, dx
        return direction

    def trace_ray(
        self,
        start: Coord,
        direction: Coord,
        max_steps: int = 200,
        max_reflections: int = 5,
    ) -> Tuple[Optional[str], List[Coord], int]:
        """Trace a ray from start with given direction.

        Returns (hit_target_name or None, path, reflection_count).
        """
        path: List[Coord] = []
        reflections = 0

        pos = start
        dir_vec = direction

        for _ in range(max_steps):
            pos = self.step_dir(pos, dir_vec)
            if not self.in_bounds(pos):
                break
            path.append(pos)

            if self.is_wall(pos):
                break

            cell = self.get_cell(pos)
            # check targets (first letter T or specific names)
            for name, tpos in self.targets.items():
                if pos == tpos:
                    return name, path, reflections

            # mirrors
            if pos in self.mirrors:
                dir_vec = self.reflect(dir_vec, self.mirrors[pos])
                reflections += 1
                if reflections > max_reflections:
                    break

        return None, path, reflections


class AsciiRayTracingGenerator:
    def __init__(self, cfg: GridConfig = GridConfig()) -> None:
        self.cfg = cfg
        self.sampler = Sampler()
    
    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        """Extract features for structural deduplication."""
        # Common features
        features = {
            'difficulty': sample['difficulty'],
        }
        
        q = sample['questions'][0]
        meta = q['meta']
        
        # Difficulty specific features
        if sample['difficulty'] == 1:
            # For direct visibility: visible status, path length bucket, blocking count
            features['visible'] = (q['answer'] == 'visible')
            features['path_len_bucket'] = len(meta.get('los_path', [])) // 3
            features['blocking_count'] = len(meta.get('blocking_cells', []))
            
            # Relative position bucket (quadrant)
            s, t = meta['S'], meta['T']
            dr, dc = t[0] - s[0], t[1] - s[1]
            features['rel_dir'] = (dr > 0, dc > 0, abs(dr) > abs(dc))
            
        elif sample['difficulty'] == 2:
            # Safe hide: safe count, candidate distances
            features['safe_count'] = sum(1 for v in meta.get('visibility', []) if not v)
            
            s = meta['S']
            # Sort candidate properties to be order-invariant
            cand_props = []
            for c, v in zip(meta.get('candidates', []), meta.get('visibility', [])):
                dist = abs(c[0]-s[0]) + abs(c[1]-s[1])
                cand_props.append((v, dist // 4))
            cand_props.sort()
            features['candidate_props'] = cand_props
            
        elif sample['difficulty'] == 3:
            # Mirror reflection: reflection count, path length, hit target
            features['reflections'] = meta.get('reflections', 0)
            features['path_len_bucket'] = len(meta.get('ray_path', [])) // 5
            features['hit_target'] = q['answer']
            features['start_dir'] = meta.get('direction')

        return features

    # ---------- world sampling helpers ----------

    def _random_empty_cell(self, world: RayTracingWorld) -> Coord:
        while True:
            r = random.randint(1, world.cfg.rows - 2)
            c = random.randint(1, world.cfg.cols - 2)
            if world.get_cell((r, c)) == " ":
                return (r, c)

    def _add_random_internal_walls(self, world: RayTracingWorld, count: int) -> None:
        for _ in range(count):
            pos = self._random_empty_cell(world)
            world.place_wall(pos)

    # ---------- difficulty 1: direct visibility ----------

    def _generate_direct_visibility(self, sample_id: int) -> Dict:
        world = RayTracingWorld(self.cfg)
        self._add_random_internal_walls(world, count=random.randint(5, 12))

        S = self._random_empty_cell(world)
        world.place_S(S)

        T_name = "T1"
        T = self._random_empty_cell(world)
        world.place_target(T_name, T)

        visible, path, blocking = world.line_of_sight(S, T)
        answer = "visible" if visible else "blocked"

        question = (
            "From the position of S in the grid, is target T1 directly visible "
            "(with a clear line of sight), or is the view blocked by walls? "
            "Answer 'visible' or 'blocked'."
        )

        sample = {
            "id": f"ascii_ray_{sample_id:03d}",
            "difficulty": 1,
            "grid": world.to_lines(),
            "S": list(S),
            "targets": {T_name: list(T)},
            "mirrors": [],
            "questions": [
                {
                    "type": "direct_visibility",
                    "question": question,
                    "answer": answer,
                    "meta": {
                        "S": list(S),
                        "T": list(T),
                        "los_path": [list(p) for p in path],
                        "blocking_cells": [
                            list(p) for p in blocking
                        ],
                    },
                }
            ],
        }
        return sample

    # ---------- difficulty 2: multi hide / safe position ----------

    def _generate_multi_hide(self, sample_id: int) -> Dict:
        world = RayTracingWorld(self.cfg)
        self._add_random_internal_walls(world, count=random.randint(8, 16))

        S = self._random_empty_cell(world)
        world.place_S(S)

        # candidate hiding spots
        candidates: List[Coord] = []
        while len(candidates) < 2:
            pos = self._random_empty_cell(world)
            if pos not in candidates:
                candidates.append(pos)

        # we do not mark them on the grid as T, keep them visually as empty
        vis_results = []
        for pos in candidates:
            visible, _, _ = world.line_of_sight(S, pos)
            vis_results.append(visible)

        # choose answer as those that are NOT visible (safer)
        safe_positions = [pos for pos, vis in zip(candidates, vis_results) if not vis]
        # if all visible or all blocked (rare), we still give the full list in answer
        if safe_positions:
            answer_positions = safe_positions
        else:
            answer_positions = candidates

        question = (
            "You want to hide from S in this grid. You can choose between the "
            f"two candidate positions {tuple(candidates[0])} and {tuple(candidates[1])}. "
            "Which position is NOT directly visible from S (i.e., blocked by walls)? "
            "Answer with the coordinate, e.g., '(r, c)'."
        )

        sample = {
            "id": f"ascii_ray_{sample_id:03d}",
            "difficulty": 2,
            "grid": world.to_lines(),
            "S": list(S),
            "targets": {},
            "mirrors": [],
            "questions": [
                {
                    "type": "safe_hide",
                    "question": question,
                    "answer": ", ".join(str(tuple(p)) for p in answer_positions),
                    "meta": {
                        "S": list(S),
                        "candidates": [list(p) for p in candidates],
                        "visibility": vis_results,
                    },
                }
            ],
        }
        return sample

    # ---------- difficulty 3: mirrors & ray tracing ----------

    def _generate_mirror_reflection(self, sample_id: int) -> Optional[Dict]:
        # Retry until we get a good ray path (at least 1 reflection)
        for _ in range(50):
            world = RayTracingWorld(self.cfg)
            self._add_random_internal_walls(world, count=random.randint(5, 10))

            S = self._random_empty_cell(world)
            world.place_S(S)

            # place 1-2 targets
            target_names = ["T1", "T2"]
            for name in target_names:
                pos = self._random_empty_cell(world)
                world.place_target(name, pos)

            # place a few mirrors
            num_mirrors = random.randint(2, 5) # Increased mirror count
            mirror_positions: List[Coord] = []
            for _ in range(num_mirrors):
                pos = self._random_empty_cell(world)
                if pos in mirror_positions:
                    continue
                mtype = random.choice(["/", "\\"])
                world.place_mirror(pos, mtype)
                mirror_positions.append(pos)

            # choose a ray direction from 4 cardinal directions
            directions = {
                "up": (-1, 0),
                "down": (1, 0),
                "left": (0, -1),
                "right": (0, 1),
            }
            dir_name, dir_vec = random.choice(list(directions.items()))

            hit, path, reflections = world.trace_ray(S, dir_vec)
            
            # CRITICAL: Difficulty 3 MUST involve reflection.
            if reflections == 0:
                continue
                
            # Soft preference for hits (make 50% of data hits)
            if hit is None and random.random() < 0.5:
                continue

            if hit is None:
                answer = "none"
            else:
                answer = hit

            question = (
                f"From S, a light ray starts moving {dir_name} and reflects off '/' and '\\' "
                "mirrors until it hits a wall or leaves the grid. Which target does it hit "
                "first: T1, T2, or none? Answer 'T1', 'T2', or 'none'."
            )

            sample = {
                "id": f"ascii_ray_{sample_id:03d}",
                "difficulty": 3,
                "grid": world.to_lines(),
                "S": list(S),
                "targets": {name: list(pos) for name, pos in world.targets.items()},
                "mirrors": [
                    {"pos": list(pos), "type": world.mirrors[pos]} for pos in mirror_positions
                ],
                "questions": [
                    {
                        "type": "mirror_ray",
                        "question": question,
                        "answer": answer,
                        "meta": {
                            "S": list(S),
                            "direction": dir_name,
                            "ray_path": [list(p) for p in path],
                            "reflections": reflections,
                        },
                    }
                ],
            }
            return sample
        return None

    # ---------- public dataset API ----------

    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples: List[Dict] = []
        
        # Helper to generate batch
        def generate_batch(diff, gen_func):
            print(f"Generating difficulty {diff}...")
            batch = self.sampler.generate_batch(
                generator_func=gen_func,
                feature_extractor=self._extract_features,
                target_count=per_difficulty,
                max_attempts_factor=20,
                max_per_feature=5
            )
            return batch

        # Difficulty 1
        samples.extend(generate_batch(1, self._generate_direct_visibility))
        
        # Difficulty 2
        samples.extend(generate_batch(2, self._generate_multi_hide))

        # Difficulty 3
        samples.extend(generate_batch(3, self._generate_mirror_reflection))

        # Re-assign sequential IDs across the whole dataset
        for i, sample in enumerate(samples):
            sample['id'] = f"ascii_ray_{i+1:03d}"

        return samples

    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None) -> str:
        if out_dir is None:
             out_dir = "/home/ICML/ASCII-copy/data-enhanced/ascii_ray_tracing"
             
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_ray_tracing_dataset.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)

        print(f"Dataset saved to {path}")
        print(f"Total samples: {len(dataset)}")

        # simple stats
        diff_counts: Dict[int, int] = {}
        qtype_counts: Dict[str, int] = {}
        for s in dataset:
            d = s["difficulty"]
            diff_counts[d] = diff_counts.get(d, 0) + 1
            for q in s["questions"]:
                t = q["type"]
                qtype_counts[t] = qtype_counts.get(t, 0) + 1

        print("\n=== Difficulty distribution ===")
        for d, c in sorted(diff_counts.items()):
            print(f"  {d}: {c}")
        print("=== Question type distribution ===")
        for t, c in qtype_counts.items():
            print(f"  {t}: {c}")

        return path


if __name__ == "__main__":
    gen = AsciiRayTracingGenerator()

    # preview
    sample = gen._generate_direct_visibility(1)
    print("=== Direct visibility sample ===")
    print("\n".join(sample["grid"]))
    print(sample["questions"][0]["question"])
    print("Answer:", sample["questions"][0]["answer"])
    print()

    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
