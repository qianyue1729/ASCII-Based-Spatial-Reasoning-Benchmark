#!/usr/bin/env python3
"""
ASCII Mechanism Data Generator (Procedural)

Scenario 8: ASCII Mechanism (mechanical transmission & causal chains)

Features:
- Procedural generation of gear systems.
- Sampler integration for diversity.
- Difficulties:
  1. simple_chain: Linear sequence of gears (Mesh/Belt).
  2. branched_system: Tree structure, one driver, multiple followers.
  3. complex_network: Graph with loops, potential for jamming.
"""

import json
import os
import sys
import random
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set, Any
from enum import Enum

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from scenarios.utils import Sampler
except ImportError:
    # Fallback if running from specific directory
    sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))
    from scenarios.utils import Sampler

class RotationDirection(Enum):
    CW = "clockwise"
    CCW = "counterclockwise"
    JAMMED = "jammed"
    NONE = "none"

class ConnectionType(Enum):
    MESH = "mesh"      # Reverses direction
    BELT = "belt"      # Preserves direction
    SHAFT = "shaft"    # Same direction

@dataclass
class MechanismConfig:
    width: int = 60
    height: int = 25

class Gear:
    def __init__(self, name: str, r: int, c: int):
        self.name = name
        self.r = r
        self.c = c
        self.connections: List[Tuple['Gear', ConnectionType]] = []

class MechanismSystem:
    def __init__(self, cfg: MechanismConfig):
        self.cfg = cfg
        self.gears: Dict[str, Gear] = {}
        self.grid = [[' ' for _ in range(cfg.width)] for _ in range(cfg.height)]
        
    def add_gear(self, name: str, r: int, c: int) -> bool:
        # Check bounds
        if not (0 <= r < self.cfg.height and 0 <= c < self.cfg.width - 2):
            return False
        # Check collision (simple distance)
        for g in self.gears.values():
            # Min distance: 2 rows, 4 cols
            if abs(g.r - r) < 3 and abs(g.c - c) < 6:
                return False
        
        self.gears[name] = Gear(name, r, c)
        return True

    def connect(self, name1: str, name2: str, type: ConnectionType):
        if name1 in self.gears and name2 in self.gears:
            g1 = self.gears[name1]
            g2 = self.gears[name2]
            # Check existing
            for neighbor, _ in g1.connections:
                if neighbor.name == name2: return
            
            g1.connections.append((g2, type))
            g2.connections.append((g1, type))

    def get_topology_sig(self) -> str:
        edges = []
        for name, gear in self.gears.items():
            for neighbor, type in gear.connections:
                # Undirected edge, sort names
                n1, n2 = sorted([name, neighbor.name])
                edges.append(f"{n1}-{type.value}-{n2}")
        edges.sort()
        # Unique edges only (since we add both ways)
        unique_edges = sorted(list(set(edges)))
        return ";".join(unique_edges)

    def propagate(self, drive_gear: str, drive_dir: RotationDirection) -> Dict[str, RotationDirection]:
        results = {name: RotationDirection.NONE for name in self.gears}
        if drive_gear not in self.gears: return results
        
        results[drive_gear] = drive_dir
        q = [drive_gear]
        
        jammed = False
        
        while q:
            curr_name = q.pop(0)
            curr_rot = results[curr_name]
            if curr_rot == RotationDirection.JAMMED: continue
            
            g = self.gears[curr_name]
            for neighbor, type in g.connections:
                expected = RotationDirection.NONE
                if type == ConnectionType.MESH:
                    expected = RotationDirection.CCW if curr_rot == RotationDirection.CW else RotationDirection.CW
                elif type == ConnectionType.BELT or type == ConnectionType.SHAFT:
                    expected = curr_rot
                
                if results[neighbor.name] == RotationDirection.NONE:
                    results[neighbor.name] = expected
                    q.append(neighbor.name)
                elif results[neighbor.name] != expected:
                    jammed = True
                    break
            if jammed: break
            
        if jammed:
            return {name: RotationDirection.JAMMED for name in self.gears}
            
        return results

    def render(self):
        # Draw connections first
        processed = set()
        for name, gear in self.gears.items():
            for neighbor, type in gear.connections:
                pair = tuple(sorted([name, neighbor.name]))
                if pair in processed: continue
                processed.add(pair)
                
                r1, c1 = gear.r, gear.c
                r2, c2 = neighbor.r, neighbor.c
                
                char = '-' if type == ConnectionType.BELT else '.'
                if type == ConnectionType.MESH: char = '='
                
                # Draw L-shape: H then V
                start_c, end_c = min(c1, c2), max(c1, c2)
                for c in range(start_c, end_c + 1):
                    if self.grid[r1][c] == ' ': self.grid[r1][c] = char
                
                start_r, end_r = min(r1, r2), max(r1, r2)
                for r in range(start_r, end_r + 1):
                    if self.grid[r][c2] == ' ': self.grid[r][c2] = '|' if char != '=' else ':'

        # Draw Gears
        for name, gear in self.gears.items():
            r, c = gear.r, gear.c
            label = f"({name})"
            for i, ch in enumerate(label):
                if 0 <= c - 1 + i < self.cfg.width:
                    self.grid[r][c - 1 + i] = ch

    def to_ascii(self) -> List[str]:
        lines = ["".join(row).rstrip() for row in self.grid]
        while lines and not lines[-1].strip():
            lines.pop()
        return lines

class ASCIIMechanismGenerator:
    def __init__(self):
        self.cfg = MechanismConfig()
        self.sampler = Sampler()

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        features = {'difficulty': sample['difficulty']}
        if 'topology_sig' in sample['meta']:
            features['sig'] = hash(sample['meta']['topology_sig'])
        else:
            features['hash'] = hash(tuple(sample['mechanism_ascii'])) % 10000
        
        features['ans'] = str(sample['questions'][0]['answer'])
        return features

    def _generate_procedural(self, sample_id: int, difficulty: int) -> Optional[Dict]:
        sys_mech = MechanismSystem(self.cfg)
        
        # 1. Generate Topology
        # Names A-Z
        gear_names = [chr(ord('A') + i) for i in range(26)]
        
        num_gears = 0
        if difficulty == 1: num_gears = random.randint(3, 5)
        elif difficulty == 2: num_gears = random.randint(5, 8)
        else: num_gears = random.randint(6, 10)
        
        # Placement: Random Walk / Growth
        placed_gears = []
        
        # Start
        curr_r, curr_c = random.randint(2, 10), random.randint(5, 15)
        if not sys_mech.add_gear(gear_names[0], curr_r, curr_c): return None
        placed_gears.append(gear_names[0])
        
        # Add subsequent gears
        attempts = 0
        while len(placed_gears) < num_gears and attempts < 100:
            attempts += 1
            # Pick a source to grow from
            src = random.choice(placed_gears)
            src_gear = sys_mech.gears[src]
            
            # Try direction
            dr = random.choice([-4, 0, 4])
            dc = random.choice([-8, 0, 8])
            if dr == 0 and dc == 0: continue
            
            nr, nc = src_gear.r + dr, src_gear.c + dc
            new_name = gear_names[len(placed_gears)]
            
            if sys_mech.add_gear(new_name, nr, nc):
                placed_gears.append(new_name)
                # Connect to source
                ctype = ConnectionType.MESH if random.random() < 0.7 else ConnectionType.BELT
                sys_mech.connect(src, new_name, ctype)
        
        if len(placed_gears) < 3: return None # Too small
        
        # Extra wiring for Diff 2/3 (Branch/Loop)
        if difficulty >= 2:
            # Add random connections between existing
            for _ in range(difficulty * 2):
                g1 = random.choice(placed_gears)
                g2 = random.choice(placed_gears)
                if g1 != g2:
                    # Distance check to avoid long messy lines? 
                    # Simple heuristic: Manhattan dist < 20
                    d = abs(sys_mech.gears[g1].r - sys_mech.gears[g2].r) + \
                        abs(sys_mech.gears[g1].c - sys_mech.gears[g2].c)
                    if d < 20:
                        ctype = ConnectionType.MESH if random.random() < 0.5 else ConnectionType.BELT
                        sys_mech.connect(g1, g2, ctype)

        sys_mech.render()
        
        # Physics & Question
        drive = placed_gears[0]
        drive_dir = random.choice([RotationDirection.CW, RotationDirection.CCW])
        results = sys_mech.propagate(drive, drive_dir)
        
        # Check Jam
        is_jammed = any(r == RotationDirection.JAMMED for r in results.values())
        
        if difficulty == 3 and is_jammed:
            # Jam question
            q = f"If gear {drive} turns {drive_dir.value}, does the system jam?"
            return {
                "id": "temp", "difficulty": 3, "mechanism_ascii": sys_mech.to_ascii(),
                "questions": [{"type": "jam", "question": q, "answer": "yes"}],
                "meta": {"topology_sig": sys_mech.get_topology_sig()}
            }
            
        if is_jammed: return None # Retry if jam unwanted
        
        # Valid rotation
        # Diff 1: Chain end
        # Diff 2: Compare two gears
        
        target = placed_gears[-1]
        if difficulty == 1:
            ans = results[target].value
            q = f"If gear {drive} turns {drive_dir.value}, which way does gear {target} turn?"
            return {
                "id": "temp", "difficulty": 1, "mechanism_ascii": sys_mech.to_ascii(),
                "questions": [{"type": "chain", "question": q, "answer": ans}],
                "meta": {"topology_sig": sys_mech.get_topology_sig()}
            }
        else:
            # Diff 2/3 (Working)
            # Compare 2 random gears
            g_a, g_b = random.sample(placed_gears, 2)
            rot_a = results[g_a]
            rot_b = results[g_b]
            
            ans = "same" if rot_a == rot_b else "opposite"
            q = f"If gear {drive} turns {drive_dir.value}, do gears {g_a} and {g_b} turn in the same or opposite directions?"
            return {
                "id": "temp", "difficulty": difficulty, "mechanism_ascii": sys_mech.to_ascii(),
                "questions": [{"type": "relation", "question": q, "answer": ans}],
                "meta": {"topology_sig": sys_mech.get_topology_sig()}
            }

    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        
        def gen_d1(sid): return self._generate_procedural(sid, 1)
        def gen_d2(sid): return self._generate_procedural(sid, 2)
        def gen_d3(sid): return self._generate_procedural(sid, 3)
        
        samples.extend(self.sampler.generate_batch(gen_d1, self._extract_features, per_difficulty, 50, 5))
        samples.extend(self.sampler.generate_batch(gen_d2, self._extract_features, per_difficulty, 50, 5))
        samples.extend(self.sampler.generate_batch(gen_d3, self._extract_features, per_difficulty, 50, 5))
        
        for i, s in enumerate(samples):
            s['id'] = f"ascii_mech_{i+1:03d}"
            if 'features' in s: del s['features']
            
        return samples

    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None):
        if not out_dir: out_dir = "/home/ICML/ASCII-copy/data-enhanced/ascii_mechanism"
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "ascii_mechanism_dataset.json"), 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(dataset)} samples.")

if __name__ == "__main__":
    gen = ASCIIMechanismGenerator()
    ds = gen.generate_dataset(100)
    gen.save_dataset(ds)
