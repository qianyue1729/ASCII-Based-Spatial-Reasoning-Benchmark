#!/usr/bin/env python3
"""
ASCII Ray Tracing Data Generator (Enhanced Deduplication)

This version implements "Semantic Deduplication" to ensure unique logic puzzles.
Instead of hashing the raw grid, we hash the topological structure of the solution path.
"""

import json
import os
import random
import hashlib
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set

# Re-use existing classes from generator.py if possible, but for standalone clarity
# I'll include the necessary parts here.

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
        self.generated_samples: Set[str] = set()  # For deduplication
    
    def _get_sample_hash(self, sample: Dict) -> str:
        """
        ENHANCED SEMANTIC HASH
        
        Instead of hashing the raw grid, we extract the 'Semantic Fingerprint'.
        
        Logic:
        1. Difficulty 1 (Direct Visibility):
           - Fingerprint = Relative vector from S to T + Blocking status + Answer
           - (S_r - T_r, S_c - T_c) -> prevents generating same geometric setup just shifted
           
        2. Difficulty 2 (Hide):
           - Fingerprint = Sorted relative vectors of candidates from S + Visibility status
           
        3. Difficulty 3 (Mirrors):
           - Fingerprint = Path Topology (Sequence of lengths and turns)
           - e.g. "Start -> 5 steps -> Turn Left -> 3 steps -> Hit T1"
           - This ensures we don't just shift the whole puzzle.
        """
        
        q_type = sample["questions"][0]["type"]
        meta = sample["questions"][0]["meta"]
        
        fingerprint = {}
        
        if q_type == "direct_visibility":
            # Relative vector S -> T
            S = meta["S"]
            T = meta["T"]
            rel_vector = (T[0] - S[0], T[1] - S[1])
            answer = sample["questions"][0]["answer"]
            
            # For blocking, we care about RELATIVE position of blocking walls
            # but that might be too strict. Let's just use answer + relative vector.
            # If two puzzles have S->T vector (5, 5) and both are 'blocked', 
            # they are likely very similar logic-wise.
            fingerprint = {
                "type": "direct_visibility",
                "rel_vector": rel_vector,
                "answer": answer
            }
            
        elif q_type == "safe_hide":
            S = meta["S"]
            candidates = meta["candidates"]
            visibility = meta["visibility"]
            
            # Sort candidates to ensure order doesn't matter
            # Store relative vectors (dr, dc)
            cand_features = []
            for c, vis in zip(candidates, visibility):
                dr, dc = c[0] - S[0], c[1] - S[1]
                cand_features.append(((dr, dc), vis))
            
            # Sort by vector to make it canonical
            cand_features.sort(key=lambda x: (x[0][0], x[0][1]))
            
            fingerprint = {
                "type": "safe_hide",
                "candidates": cand_features
            }
            
        elif q_type == "mirror_ray":
            # Topology of the path
            path = meta["ray_path"]
            if not path:
                return "empty_path"
                
            # Convert absolute path to sequence of segments
            # Segment = (length, turn_direction_after)
            segments = []
            if len(path) < 2:
                segments.append("short")
            else:
                # Calculate vector sequence
                vecs = []
                # path includes only steps, need to infer start dir
                # meta["direction"] gives start direction name
                
                # Let's simplify: record segment lengths between turns
                # A turn happens when coordinate delta changes
                
                # Reconstruct full point sequence including S
                points = [meta["S"]] + path
                
                current_vec = None
                segment_len = 0
                
                path_signature = []
                
                for i in range(len(points) - 1):
                    p1 = points[i]
                    p2 = points[i+1]
                    vec = (p2[0] - p1[0], p2[1] - p1[1])
                    
                    if current_vec is None:
                        current_vec = vec
                        segment_len = 1
                    elif vec == current_vec:
                        segment_len += 1
                    else:
                        # Turn detected
                        path_signature.append(f"L{segment_len}")
                        # Determine turn type relative to current_vec is hard in ascii, 
                        # just recording vector change is enough for hash uniqueness
                        path_signature.append(f"V{vec}") 
                        current_vec = vec
                        segment_len = 1
                
                path_signature.append(f"L{segment_len}")
                
                fingerprint = {
                    "type": "mirror_ray",
                    "topology": path_signature,
                    "answer": sample["questions"][0]["answer"]
                }

        # Convert to string and hash
        key_str = json.dumps(fingerprint, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()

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

    def _generate_mirror_reflection(self, sample_id: int) -> Dict:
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
        num_mirrors = random.randint(1, 3)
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

    # ---------- public dataset API ----------

    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples: List[Dict] = []
        sid = 1
        max_attempts = per_difficulty * 50  # Increased attempts for stricter deduplication

        # difficulty 1
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_direct_visibility(sid)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sid += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 1")

        # difficulty 2
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_multi_hide(sid)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sid += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 2")

        # difficulty 3
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_mirror_reflection(sid)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sid += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 3")

        return samples

    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/ascii_ray_tracing") -> str:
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
    print("=== Direct visibility sample (preview) ===")
    print("\n".join(sample["grid"]))
    print(sample["questions"][0]["question"])
    print("Answer:", sample["questions"][0]["answer"])
    print()

    print("Generating full dataset (300 samples) with ENHANCED DEDUPLICATION...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds, out_dir="data_enhanced")  # Save to separate dir for comparison

