#!/usr/bin/env python3
"""
Cellular Automata Data Generator

Scenario 6: Cellular Automata (Conway's Game of Life & variants)

Difficulties:
  1. next_step        - predict next state from current state
  2. reverse_engineer - infer possible previous states
  3. stability        - analyze long-term behavior and cycles

Generates 300 samples: 100 per difficulty.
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
class CAConfig:
    grid_size: int = 7  # NxN grid
    max_generations: int = 10


class CellularAutomaton:
    """Implements Conway's Game of Life and variants."""
    
    def __init__(self, size: int, rule: str = "B3/S23"):
        self.size = size
        self.rule = rule
        self.birth_conditions, self.survival_conditions = self._parse_rule(rule)
        self.grid = [[False for _ in range(size)] for _ in range(size)]
    
    def _parse_rule(self, rule: str) -> Tuple[Set[int], Set[int]]:
        """Parse rule string like 'B3/S23' into birth and survival conditions."""
        parts = rule.split('/')
        birth_str = parts[0][1:]  # Remove 'B'
        survival_str = parts[1][1:]  # Remove 'S'
        
        birth = set(int(c) for c in birth_str if c.isdigit())
        survival = set(int(c) for c in survival_str if c.isdigit())
        
        return birth, survival
    
    def set_cell(self, row: int, col: int, alive: bool):
        """Set a cell's state."""
        if 0 <= row < self.size and 0 <= col < self.size:
            self.grid[row][col] = alive
    
    def get_cell(self, row: int, col: int) -> bool:
        """Get a cell's state."""
        if 0 <= row < self.size and 0 <= col < self.size:
            return self.grid[row][col]
        return False
    
    def count_neighbors(self, row: int, col: int) -> int:
        """Count living neighbors of a cell."""
        count = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                if self.get_cell(row + dr, col + dc):
                    count += 1
        return count
    
    def step(self) -> 'CellularAutomaton':
        """Compute next generation."""
        new_ca = CellularAutomaton(self.size, self.rule)
        
        for row in range(self.size):
            for col in range(self.size):
                neighbors = self.count_neighbors(row, col)
                current_alive = self.get_cell(row, col)
                
                if current_alive:
                    # Survival rule
                    new_alive = neighbors in self.survival_conditions
                else:
                    # Birth rule
                    new_alive = neighbors in self.birth_conditions
                
                new_ca.set_cell(row, col, new_alive)
        
        return new_ca
    
    def to_ascii(self) -> List[str]:
        """Convert grid to ASCII representation."""
        lines = []
        for row in self.grid:
            line = ""
            for cell in row:
                line += "# " if cell else ". "
            lines.append(line.rstrip())
        return lines
    
    def from_ascii(self, lines: List[str]):
        """Load grid from ASCII representation."""
        for row, line in enumerate(lines):
            if row >= self.size:
                break
            chars = line.replace(' ', '')
            for col, char in enumerate(chars):
                if col >= self.size:
                    break
                self.set_cell(row, col, char == '#')
    
    def copy(self) -> 'CellularAutomaton':
        """Create a deep copy."""
        new_ca = CellularAutomaton(self.size, self.rule)
        new_ca.grid = [row[:] for row in self.grid]
        return new_ca
    
    def count_alive(self) -> int:
        """Count total living cells."""
        return sum(sum(row) for row in self.grid)
    
    def is_equal(self, other: 'CellularAutomaton') -> bool:
        """Check if two CAs have the same state."""
        return self.grid == other.grid
    
    def get_pattern_hash(self) -> str:
        """Get a hash string representing the pattern."""
        return ''.join(''.join('#' if cell else '.' for cell in row) for row in self.grid)


class CellularAutomataGenerator:
    """Generates cellular automata puzzles."""
    
    def __init__(self, cfg: CAConfig = CAConfig()):
        self.cfg = cfg
        self.sampler = Sampler()
        
        # Common patterns for seeding
        self.patterns = {
            'blinker': [(1, 1), (1, 2), (1, 3)],  # Oscillates
            'block': [(1, 1), (1, 2), (2, 1), (2, 2)],  # Still life
            'glider': [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],  # Moves
            'toad': [(1, 1), (1, 2), (1, 3), (2, 0), (2, 1), (2, 2)],  # Oscillates
        }
    
    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        """Extract features for structural deduplication."""
        features = {
            'difficulty': sample['difficulty'],
        }
        
        q = sample['questions'][0]
        meta = q['meta']
        
        if sample['difficulty'] == 1:
            # Next step: current alive vs next alive counts bucketized
            c_alive = meta.get('alive_count_current', 0)
            n_alive = meta.get('alive_count_next', 0)
            features['alive_delta'] = n_alive - c_alive
            features['alive_bucket'] = c_alive // 2
            
        elif sample['difficulty'] == 2:
            # Reverse engineer: steps, pattern type
            features['steps'] = meta.get('steps_evolved')
            features['pattern'] = meta.get('original_pattern')
            
        elif sample['difficulty'] == 3:
            # Stability: behavior type, cycle length
            features['behavior'] = meta.get('behavior')
            features['cycle_len'] = meta.get('cycle_length')
            # For dying patterns, maybe track how fast they die?
            if meta.get('behavior') == 'dies_out':
                features['gens'] = meta.get('generations_simulated', 0) // 2
        
        return features
    
    def _create_pattern(self, pattern_name: str, offset: Tuple[int, int] = (0, 0)) -> CellularAutomaton:
        """Create CA with a known pattern."""
        ca = CellularAutomaton(self.cfg.grid_size)
        if pattern_name in self.patterns:
            for dr, dc in self.patterns[pattern_name]:
                r, c = offset[0] + dr, offset[1] + dc
                ca.set_cell(r, c, True)
        return ca
    
    def _create_random_pattern(self, density: float = 0.3) -> CellularAutomaton:
        """Create CA with random pattern."""
        ca = CellularAutomaton(self.cfg.grid_size)
        for row in range(self.cfg.grid_size):
            for col in range(self.cfg.grid_size):
                if random.random() < density:
                    ca.set_cell(row, col, True)
        return ca
    
    # ---------- Difficulty 1: Next Step Prediction ----------
    
    def _generate_next_step(self, sample_id: int) -> Dict:
        """Generate next step prediction task."""
        # Choose between known patterns and random
        if random.random() < 0.6:
            pattern_name = random.choice(list(self.patterns.keys()))
            offset = (random.randint(0, 2), random.randint(0, 2))
            ca = self._create_pattern(pattern_name, offset)
        else:
            ca = self._create_random_pattern(density=0.25)
        
        # Compute next state
        next_ca = ca.step()
        
        # Create question
        current_ascii = ca.to_ascii()
        next_ascii = next_ca.to_ascii()
        
        question = (
            f"Given this cellular automaton grid following Conway's Game of Life rules "
            f"(B3/S23: birth with 3 neighbors, survival with 2-3 neighbors), "
            f"what will the grid look like in the next generation? "
            f"Represent the next state using '#' for alive cells and '.' for dead cells, "
            f"with each row on a separate line."
        )
        
        # Format answer as multiline string
        answer = "\n".join(next_ascii)
        
        return {
            "id": f"cellular_automata_{sample_id:03d}",
            "difficulty": 1,
            "rule": "B3/S23",
            "current_state": current_ascii,
            "questions": [{
                "type": "next_step_prediction",
                "question": question,
                "answer": answer,
                "meta": {
                    "current_grid": ca.get_pattern_hash(),
                    "next_grid": next_ca.get_pattern_hash(),
                    "alive_count_current": ca.count_alive(),
                    "alive_count_next": next_ca.count_alive()
                }
            }]
        }
    
    # ---------- Difficulty 2: Reverse Engineering ----------
    
    def _generate_reverse_engineer(self, sample_id: int) -> Dict:
        """Generate reverse engineering task."""
        # Start with a simple pattern and evolve it
        pattern_name = random.choice(['blinker', 'toad', 'block'])
        offset = (random.randint(1, 3), random.randint(1, 3))
        ca = self._create_pattern(pattern_name, offset)
        
        # Evolve forward 1-2 steps
        steps = random.randint(1, 2)
        evolved_ca = ca.copy()
        for _ in range(steps):
            evolved_ca = evolved_ca.step()
        
        # Show the evolved state, ask for possible previous state
        evolved_ascii = evolved_ca.to_ascii()
        original_ascii = ca.to_ascii()
        
        question = (
            f"This is the current state of a cellular automaton following Conway's Game of Life rules. "
            f"What could have been a possible previous state that would lead to this configuration? "
            f"Provide one valid previous state using '#' for alive cells and '.' for dead cells, "
            f"with each row on a separate line."
        )
        
        # For simplicity, we'll accept the known previous state as the answer
        answer = "\n".join(original_ascii)
        
        return {
            "id": f"cellular_automata_{sample_id:03d}",
            "difficulty": 2,
            "rule": "B3/S23",
            "current_state": evolved_ascii,
            "questions": [{
                "type": "reverse_engineering",
                "question": question,
                "answer": answer,
                "meta": {
                    "steps_evolved": steps,
                    "original_pattern": pattern_name,
                    "current_grid": evolved_ca.get_pattern_hash(),
                    "valid_previous": ca.get_pattern_hash()
                }
            }]
        }
    
    # ---------- Difficulty 3: Stability Analysis ----------
    
    def _generate_stability_analysis(self, sample_id: int) -> Dict:
        """Generate stability and cycle detection task."""
        # Create a pattern and analyze its long-term behavior
        if random.random() < 0.5:
            # Use oscillating pattern
            pattern_name = random.choice(['blinker', 'toad'])
            offset = (random.randint(1, 3), random.randint(1, 3))
            ca = self._create_pattern(pattern_name, offset)
        else:
            # Use stable pattern
            pattern_name = 'block'
            offset = (random.randint(1, 4), random.randint(1, 4))
            ca = self._create_pattern(pattern_name, offset)
        
        # Simulate several generations to find behavior
        states = [ca.copy()]
        current = ca.copy()
        
        cycle_length = 0
        is_stable = False
        
        for gen in range(1, self.cfg.max_generations):
            current = current.step()
            
            # Check if we've seen this state before
            for i, prev_state in enumerate(states):
                if current.is_equal(prev_state):
                    cycle_length = gen - i
                    break
            
            if cycle_length > 0:
                break
            
            states.append(current.copy())
        
        # Determine behavior type
        if cycle_length == 0:
            behavior = "dies_out"
        elif cycle_length == 1:
            behavior = "stable"
            is_stable = True
        else:
            behavior = f"oscillates_period_{cycle_length}"
        
        initial_ascii = ca.to_ascii()
        
        question = (
            f"Analyze the long-term behavior of this cellular automaton pattern. "
            f"After running Conway's Game of Life rules for several generations, "
            f"will this pattern: (A) become stable (no change), (B) oscillate with period 2, "
            f"(C) oscillate with period 3 or higher, or (D) die out completely? "
            f"Answer with the letter (A, B, C, or D)."
        )
        
        # Map behavior to answer choices
        if behavior == "stable":
            answer = "A"
        elif behavior == "oscillates_period_2":
            answer = "B"
        elif behavior.startswith("oscillates_period_") and cycle_length >= 3:
            answer = "C"
        else:
            answer = "D"
        
        return {
            "id": f"cellular_automata_{sample_id:03d}",
            "difficulty": 3,
            "rule": "B3/S23",
            "current_state": initial_ascii,
            "questions": [{
                "type": "stability_analysis",
                "question": question,
                "answer": answer,
                "meta": {
                    "behavior": behavior,
                    "cycle_length": cycle_length,
                    "is_stable": is_stable,
                    "generations_simulated": len(states)
                }
            }]
        }
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        
        def generate_batch(diff, gen_func):
            print(f"Generating difficulty {diff}...")
            return self.sampler.generate_batch(
                generator_func=gen_func,
                feature_extractor=self._extract_features,
                target_count=per_difficulty
            )

        # Difficulty 1
        samples.extend(generate_batch(1, self._generate_next_step))
        
        # Difficulty 2
        samples.extend(generate_batch(2, self._generate_reverse_engineer))
        
        # Difficulty 3
        samples.extend(generate_batch(3, self._generate_stability_analysis))

        # Re-assign sequential IDs
        for i, sample in enumerate(samples):
            sample['id'] = f"cellular_automata_{i+1:03d}"
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/cellular_automata") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "cellular_automata_dataset.json")
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)
        
        print(f"Dataset saved to {path}")
        print(f"Total samples: {len(dataset)}")
        
        # Statistics
        diff_counts = {}
        qtype_counts = {}
        
        for sample in dataset:
            d = sample["difficulty"]
            diff_counts[d] = diff_counts.get(d, 0) + 1
            
            for q in sample["questions"]:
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
    gen = CellularAutomataGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        if d == 1:
            sample = gen._generate_next_step(d)
        elif d == 2:
            sample = gen._generate_reverse_engineer(d)
        else:
            sample = gen._generate_stability_analysis(d)
        
        print(f"=== Difficulty {d} sample ===")
        print("Current state:")
        for line in sample["current_state"]:
            print(line)
        print("Q:", sample["questions"][0]["question"])
        print("A:", repr(sample["questions"][0]["answer"]))
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
