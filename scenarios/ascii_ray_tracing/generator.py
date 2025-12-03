#!/usr/bin/env python3
"""
ASCII Ray Tracing Data Generator (Enhanced)

Scenario: ASCII Ray Tracing (line-of-sight & mirror reflections)
Features:
- Structured map generation (Rooms/Corridors) instead of random noise.
- Enhanced Ray Tracing logic with higher reflection depth.
- Sampler with Grid Balancer for uniform distribution.
"""

import json
import os
import random
import hashlib
import sys
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set, Any

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
from utils import Sampler

Coord = Tuple[int, int]  # (row, col)

@dataclass
class GridConfig:
    rows: int = 15
    cols: int = 30

class RayTracingWorld:
    def __init__(self, cfg: GridConfig) -> None:
        self.cfg = cfg
        self.grid = [[" " for _ in range(cfg.cols)] for _ in range(cfg.rows)]
        
        # Border walls
        for r in range(cfg.rows):
            self.grid[r][0] = "#"
            self.grid[r][cfg.cols-1] = "#"
        for c in range(cfg.cols):
            self.grid[0][c] = "#"
            self.grid[cfg.rows-1][c] = "#"

        self.guards: List[Coord] = []
        self.targets: Dict[str, Coord] = {}
        self.mirrors: Dict[Coord, str] = {}

    def in_bounds(self, pos: Coord) -> bool:
        r, c = pos
        return 0 <= r < self.cfg.rows and 0 <= c < self.cfg.cols

    def is_wall(self, pos: Coord) -> bool:
        r, c = pos
        return self.grid[r][c] == "#"
        
    def is_empty(self, pos: Coord) -> bool:
        r, c = pos
        return self.grid[r][c] == " "

    def set_cell(self, pos: Coord, ch: str) -> None:
        r, c = pos
        self.grid[r][c] = ch

    def get_cell(self, pos: Coord) -> str:
        r, c = pos
        return self.grid[r][c]

    def place_guard(self, pos: Coord, label="S") -> None:
        self.guards.append(pos)
        self.set_cell(pos, label)

    def place_target(self, name: str, pos: Coord) -> None:
        self.targets[name] = pos
        self.set_cell(pos, name[0])

    def place_wall(self, pos: Coord) -> None:
        self.set_cell(pos, "#")

    def place_mirror(self, pos: Coord, mtype: str) -> None:
        self.mirrors[pos] = mtype
        self.set_cell(pos, mtype)

    def to_lines(self) -> List[str]:
        return ["".join(row) for row in self.grid]

    def generate_structured_map(self):
        """Generates a map with rooms/corridors or structured obstacles."""
        # 1. Randomly place some internal walls (horizontal or vertical segments)
        num_walls = random.randint(4, 8)
        for _ in range(num_walls):
            # Random length and orientation
            length = random.randint(3, 8)
            orient = random.choice(['h', 'v'])
            
            if orient == 'h':
                r = random.randint(2, self.cfg.rows - 3)
                c_start = random.randint(2, self.cfg.cols - length - 2)
                for c in range(c_start, c_start + length):
                    self.grid[r][c] = "#"
            else:
                c = random.randint(2, self.cfg.cols - 3)
                r_start = random.randint(2, self.cfg.rows - length - 2)
                for r in range(r_start, r_start + length):
                    self.grid[r][c] = "#"

    # ---------- geometry: Bresenham line for LOS ----------

    def _bresenham_line(self, start: Coord, end: Coord) -> List[Coord]:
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
            if (x, y) == (x1, y1): break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        return points

    def line_of_sight(self, start: Coord, end: Coord) -> Tuple[bool, List[Coord], List[Coord]]:
        line = self._bresenham_line(start, end)
        blocking: List[Coord] = []
        # Check intermediate cells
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
        # Rule: Reflect 90 degrees
        if mirror_type == "/":
            # Right (0,1) -> Up (-1,0) => (dx,dy) -> (-dy, -dx)
            return -dy, -dx
        elif mirror_type == "\\":
            # Right (0,1) -> Down (1,0) => (dx,dy) -> (dy, dx)
            return dy, dx
        return direction

    def trace_ray(self, start: Coord, direction: Coord, max_steps: int = 200) -> Tuple[Optional[str], List[Coord], int]:
        path: List[Coord] = []
        reflections = 0
        pos = start
        dir_vec = direction

        for _ in range(max_steps):
            pos = self.step_dir(pos, dir_vec)
            if not self.in_bounds(pos): break
            
            path.append(pos)

            # Check hit wall
            if self.is_wall(pos):
                break

            # Check hit target
            for name, tpos in self.targets.items():
                if pos == tpos:
                    return name, path, reflections

            # Check mirror reflection
            if pos in self.mirrors:
                mtype = self.mirrors[pos]
                new_dir = self.reflect(dir_vec, mtype)
                dir_vec = new_dir
                reflections += 1

        return None, path, reflections


class AsciiRayTracingGenerator:
    def __init__(self):
        self.cfg = GridConfig()
        self.sampler = Sampler()
        # Balanced distribution for Diff 3: Hit T1, Hit T2, None
        self.sampler.init_grid_balancer(["difficulty", "ans_bucket", "ref_bucket"])

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        d = sample['difficulty']
        q = sample['questions'][0]
        meta = q['meta']
        
        features = {'difficulty': d}
        
        if d == 1:
            features['ans'] = q['answer']
            features['blocking_cnt'] = len(meta.get('blocking_cells', []))
        elif d == 2:
            features['ans_len'] = len(q['answer'].split(','))
            features['safe_cnt'] = meta.get('safe_count', 0)
        elif d == 3:
            features['ans'] = q['answer']
            features['reflections'] = meta.get('min_reflections', 0)
            features['hit_target'] = meta.get('hit_target')
            
        # Signature for strict deduplication
        # Grid hash + Question hash
        grid_hash = hashlib.md5("".join(sample['grid']).encode()).hexdigest()[:8]
        features['sig'] = f"{grid_hash}_{q['type']}_{q['answer']}"
        
        # Grid Balancer Features
        features['ans_bucket'] = str(q['answer'])
        features['ref_bucket'] = 'high' if meta.get('min_reflections', 0) >= 2 else 'low'
        
        return features

    def _random_empty_cell(self, world: RayTracingWorld) -> Coord:
        for _ in range(100):
            r = random.randint(1, world.cfg.rows - 2)
            c = random.randint(1, world.cfg.cols - 2)
            if world.is_empty((r, c)):
                return (r, c)
        return (1, 1) # Fallback
        
    def _place_corner_mirror(self, world: RayTracingWorld) -> bool:
        """
        Places a mirror in a 2x2 block surrounded by 3 walls.
        CRITICAL: Ensures the 3x3 area (and entry/exit paths) is clear of other walls.
        Only the 3 structural walls are allowed.
        """
        # Try to place
        for _ in range(50):
            r = random.randint(2, world.cfg.rows - 4)
            c = random.randint(2, world.cfg.cols - 4)
            
            # Check if area is free of CRITICAL elements (S, Targets)
            safe_to_place = True
            for dr in range(-1, 3):
                for dc in range(-1, 3):
                    cell = world.get_cell((r+dr, c+dc))
                    if cell not in [' ', '#']: # If it's S, A, B, or existing Mirror
                        safe_to_place = False
                        break
            if not safe_to_place:
                continue
                
            # Pick a type
            mtype = random.randint(1, 4)
            
            # First, CLEAR the 3x3 area around the target 2x2 block
            for dr in range(-1, 3):
                for dc in range(-1, 3):
                    if world.in_bounds((r+dr, c+dc)):
                        world.set_cell((r+dr, c+dc), ' ')

            # Now place the structure
            if mtype == 1: # / at (r,c) -> Needs Left and Top open
                world.set_cell((r, c), '/')
                world.set_cell((r, c+1), '#')
                world.set_cell((r+1, c), '#')
                world.set_cell((r+1, c+1), '#')
                world.mirrors[(r, c)] = '/'
            elif mtype == 2: # \ at (r, c+1) -> Needs Right and Top open
                world.set_cell((r, c), '#')
                world.set_cell((r, c+1), '\\')
                world.set_cell((r+1, c), '#')
                world.set_cell((r+1, c+1), '#')
                world.mirrors[(r, c+1)] = '\\'
            elif mtype == 3: # \ at (r+1, c) -> Needs Left and Bottom open
                world.set_cell((r, c), '#')
                world.set_cell((r, c+1), '#')
                world.set_cell((r+1, c), '\\')
                world.set_cell((r+1, c+1), '#')
                world.mirrors[(r+1, c)] = '\\'
            elif mtype == 4: # / at (r+1, c+1) -> Needs Right and Bottom open
                world.set_cell((r, c), '#')
                world.set_cell((r, c+1), '#')
                world.set_cell((r+1, c), '#')
                world.set_cell((r+1, c+1), '/')
                world.mirrors[(r+1, c+1)] = '/'
                
            return True
        return False

    # ---------- Generators ----------

    def _generate_direct_visibility(self, sid: int) -> Dict:
        world = RayTracingWorld(self.cfg)
        world.generate_structured_map()

        S = self._random_empty_cell(world)
        world.place_guard(S, "S")

        T = self._random_empty_cell(world)
        world.place_target("T1", T)

        visible, path, blocking = world.line_of_sight(S, T)
        
        ans = "visible" if visible else "blocked"
        q_text = "Is target T1 directly visible from S (straight line)? Answer 'visible' or 'blocked'."
        
        return {
            "id": f"ascii_ray_{sid:03d}",
            "difficulty": 1,
            "grid": world.to_lines(),
            "S": list(S),
            "targets": {"T1": list(T)},
            "mirrors": [],
            "questions": [{
                    "type": "direct_visibility",
                "question": q_text,
                "answer": ans,
                    "meta": {
                    "blocking_cells": [list(p) for p in blocking]
                }
            }]
        }

    def _generate_multi_hide(self, sid: int) -> Dict:
        world = RayTracingWorld(self.cfg)
        world.generate_structured_map()
        
        # Place 2 Guards
        guards = []
        for i in range(2):
            pos = self._random_empty_cell(world)
            world.place_guard(pos, f"{i+1}")
            guards.append(pos)

        # Generate 3-4 candidates
        num_candidates = random.randint(3, 4)
        labels = [chr(ord('A') + i) for i in range(num_candidates)]
        candidates = [] 
        
        for lbl in labels:
            pos = self._random_empty_cell(world)
            world.set_cell(pos, lbl) 
            candidates.append((lbl, pos))
            
        # Evaluate visibility
        # Safe if NOT visible from 1 AND NOT visible from 2
        safe_labels = []
        candidate_details = []
        
        for lbl, pos in candidates:
            vis_s1, _, _ = world.line_of_sight(guards[0], pos)
            vis_s2, _, _ = world.line_of_sight(guards[1], pos)
            
            is_safe = (not vis_s1) and (not vis_s2)
            
            candidate_details.append({
                "label": lbl,
                "pos": list(pos),
                "visible_from_1": vis_s1,
                "visible_from_2": vis_s2
            })
            
            if is_safe:
                safe_labels.append(lbl)
        
        if not safe_labels:
            return None 

        ans_str = ", ".join(safe_labels)
        options_str = ", ".join(labels)
        q_text = (f"There are two guards 1 and 2. Candidate hiding spots are marked {options_str}. "
                  f"Which of these spots are hidden from BOTH guards (not directly visible from either)? "
                  f"Answer with the letter(s).")

        return {
            "id": f"ascii_ray_{sid:03d}",
            "difficulty": 2,
            "grid": world.to_lines(),
            "S": [list(g) for g in guards],
            "targets": {},
            "mirrors": [],
            "questions": [{
                    "type": "safe_hide",
                "question": q_text,
                "answer": ans_str,
                    "meta": {
                    "safe_count": len(safe_labels),
                    "candidates": candidate_details
                }
            }]
        }

    def _generate_mirror_reflection(self, sid: int, force_type: str = "any") -> Optional[Dict]:
        # Retry loop to ensure we get a valid setup
        # If forcing "yes", we might need many retries to find a connected path
        max_retries = 200 if force_type == "yes" else 50
        
        for _ in range(max_retries):
            world = RayTracingWorld(self.cfg)
            world.generate_structured_map()

            S = self._random_empty_cell(world)
            world.place_guard(S, "S")

            # Place Corner Mirrors
            # Slightly increase mirror count to boost 'yes' probability
            for _ in range(random.randint(4, 6)):
                self._place_corner_mirror(world)
            
            # Classify all potential Targets
            candidates_yes = [] # Blocked directly, but reachable via mirrors
            candidates_no = []  # Blocked directly, and NOT reachable via mirrors
            
            # Check all empty cells
            for r in range(1, world.cfg.rows - 1):
                for c in range(1, world.cfg.cols - 1):
                    pos = (r, c)
                    if not world.is_empty(pos): continue
                    if pos == S: continue
                    
                    # 1. Check Direct Visibility (Must be BLOCKED)
                    is_visible, _, _ = world.line_of_sight(S, pos)
                    if is_visible: 
                        continue # We don't want simple direct visibility cases
                    
                    # 2. Check Mirror Reachability
                    # Temporarily place T
                    world.place_target("T", pos)
                    
                    reachable = False
                    path_info = []
                    
                    for dname, dvec in [("up", (-1,0)), ("down", (1,0)), ("left", (0,-1)), ("right", (0,1))]:
                        hit, path, refs = world.trace_ray(S, dvec)
                        if hit == "T" and refs > 0:
                            reachable = True
                            path_info = path
                            break # One path is enough for "yes"
                    
                    del world.targets["T"]
                    world.set_cell(pos, ' ')
                    
                    if reachable:
                        candidates_yes.append((pos, path_info))
            else:
                candidates_no.append(pos)
            
            # Decide Yes or No sample based on force_type
            final_type = force_type
            if final_type == "any":
                final_type = "yes" if random.random() < 0.5 else "no"
            
            if final_type == "yes":
                if not candidates_yes:
                    continue # Retry entire map if we need yes but found none
                chosen_pos, debug_path = random.choice(candidates_yes)
                ans = "yes"
                meta_path = [list(p) for p in debug_path]
                
            else: # no
                if not candidates_no:
                    # Highly unlikely to have NO 'no' candidates (means perfect coverage), but handle it
                    continue 
                chosen_pos = random.choice(candidates_no)
                ans = "no"
                meta_path = []
                
            world.place_target("T", chosen_pos)

            q_text = (f"Mirrors '/' and '\\' are placed in corners. "
                      f"Can a laser shot from S (up, down, left, right) hit target T? "
                      f"Answer 'yes' or 'no'.")
            
            return {
                "id": f"ascii_ray_{sid:03d}",
            "difficulty": 3,
            "grid": world.to_lines(),
                "S": [list(S)],
                "targets": {k: list(v) for k,v in world.targets.items()},
                "mirrors": [{"pos": list(k), "type": v} for k,v in world.mirrors.items()],
                "questions": [{
                    "type": "mirror_reachability",
                    "question": q_text,
                    "answer": ans,
                    "meta": {
                        "reachable": (ans == "yes"),
                        "example_path": meta_path
                    }
                }]
        }
        return None

    def generate_dataset(self, count: int = 300) -> List[Dict]:
        samples = []
        
        # Diff 1: 100
        samples.extend(self.sampler.generate_batch(
            self._generate_direct_visibility, self._extract_features, count//3, 100, 5
        ))
        
        # Diff 2: 100
        samples.extend(self.sampler.generate_batch(
            self._generate_multi_hide, self._extract_features, count//3, 100, 5
        ))
        
        # Diff 3: 100 (50 Yes, 50 No)
        diff3_samples = []
        
        # Generate 50 YES
        yes_samples = self.sampler.generate_batch(
            lambda sid: self._generate_mirror_reflection(sid, force_type="yes"), 
            self._extract_features, count//6, 200, 5
        )
        diff3_samples.extend(yes_samples)
        
        # Generate 50 NO
        no_samples = self.sampler.generate_batch(
            lambda sid: self._generate_mirror_reflection(sid, force_type="no"), 
            self._extract_features, count//6, 200, 5
        )
        diff3_samples.extend(no_samples)
        
        # Shuffle Diff 3 samples to mix Yes/No
        random.shuffle(diff3_samples)
        samples.extend(diff3_samples)
        
        for i, s in enumerate(samples):
            s['id'] = f"ascii_ray_{i+1:03d}"

        return samples

    def _extract_ascii_lines(self, sample):
        grid = sample.get("grid", [])
        if isinstance(grid, list) and len(grid) > 0:
            lines = []
            for row in grid:
                if isinstance(row, list):
                    lines.append("".join(str(cell) for cell in row))
                else:
                    lines.append(str(row))
            return lines
        return []
    
    def _render_images(self, dataset, out_dir):
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
            from render_utils import ASCIIImageRenderer
            images_dir = os.path.join(out_dir, "images")
            os.makedirs(images_dir, exist_ok=True)
            renderer = ASCIIImageRenderer()
            for i, sample in enumerate(dataset):
                img = renderer.render_lines(self._extract_ascii_lines(sample))
                img.save(os.path.join(images_dir, f"{sample['id']}.png"))
                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")
            print(f"✓ All images saved to: {images_dir}")
        except Exception as e:
            print(f"Warning: Failed to render images: {e}")
    
    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None):
        if not out_dir:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            out_dir = os.path.join(base_dir, "data", "ascii_ray_tracing")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "ascii_ray_tracing_dataset.json"), 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(dataset)} samples.")
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)

if __name__ == "__main__":
    gen = AsciiRayTracingGenerator()
    ds = gen.generate_dataset(300)
    gen.save_dataset(ds)
