#!/usr/bin/env python3
"""
ASCII Balance Data Generator

Scenario 7: ASCII Balance (physical intuition & stability analysis)

Difficulties:
  1. simple_balance    - basic left/right balance with clear cases
  2. critical_support  - identify key supporting blocks
  3. complex_stacking  - multi-level stability with edge cases

Focuses on physical intuition rather than numerical calculation.
Tests LLM's understanding of gravity, support, and balance.

Generates 300 samples: 100 per difficulty.
"""

import json
import os
import random
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional


Coord = Tuple[int, int]  # (row, col)


@dataclass
class BalanceConfig:
    max_width: int = 20
    max_height: int = 8


class Block:
    """Represents a block in the tower."""
    
    def __init__(self, name: str, start_col: int, width: int, level: int):
        self.name = name
        self.start_col = start_col
        self.width = width
        self.level = level
        self.end_col = start_col + width - 1
        self.center = start_col + width / 2
    
    def overlaps_with(self, other: 'Block') -> bool:
        """Check if this block overlaps with another block horizontally."""
        return not (self.end_col < other.start_col or other.end_col < self.start_col)
    
    def is_supported_by(self, other: 'Block') -> bool:
        """Check if this block is supported by another block."""
        if other.level != self.level - 1:
            return False
        return self.overlaps_with(other)


class Tower:
    """Represents a tower of blocks."""
    
    def __init__(self, cfg: BalanceConfig):
        self.cfg = cfg
        self.blocks: List[Block] = []
        self.ground_level = 0
    
    def add_block(self, name: str, start_col: int, width: int, level: int):
        """Add a block to the tower."""
        block = Block(name, start_col, width, level)
        self.blocks.append(block)
    
    def get_blocks_at_level(self, level: int) -> List[Block]:
        """Get all blocks at a specific level."""
        return [b for b in self.blocks if b.level == level]
    
    def get_supporting_blocks(self, block: Block) -> List[Block]:
        """Get all blocks that support the given block."""
        supporters = []
        for other in self.blocks:
            if block.is_supported_by(other):
                supporters.append(other)
        return supporters
    
    def is_block_stable(self, block: Block) -> bool:
        """Check if a block is stable (has adequate support)."""
        if block.level == 1:  # On ground
            return True
        
        supporters = self.get_supporting_blocks(block)
        if not supporters:
            return False
        
        # Simple heuristic: block is stable if more than half is supported
        total_support = sum(
            min(block.end_col, sup.end_col) - max(block.start_col, sup.start_col) + 1
            for sup in supporters
        )
        return total_support >= block.width / 2
    
    def calculate_tower_balance(self) -> str:
        """Calculate overall tower balance using simple heuristics."""
        if not self.blocks:
            return "stable"
        
        # Calculate center of mass for each level
        total_mass = 0
        weighted_center = 0
        
        for block in self.blocks:
            mass = block.width  # Simple: mass proportional to width
            total_mass += mass
            weighted_center += mass * block.center
        
        if total_mass == 0:
            return "stable"
        
        overall_center = weighted_center / total_mass
        
        # Find the base support range
        ground_blocks = self.get_blocks_at_level(1)
        if not ground_blocks:
            return "unstable"
        
        base_start = min(b.start_col for b in ground_blocks)
        base_end = max(b.end_col for b in ground_blocks)
        base_center = (base_start + base_end) / 2
        
        # Simple balance check
        tolerance = 1.0  # Allow some tolerance for "stable"
        
        if overall_center < base_center - tolerance:
            return "tips_left"
        elif overall_center > base_center + tolerance:
            return "tips_right"
        else:
            return "stable"
    
    def find_critical_block(self) -> Optional[str]:
        """Find the block whose removal would cause instability."""
        original_stability = {}
        for block in self.blocks:
            original_stability[block.name] = self.is_block_stable(block)
        
        for test_block in self.blocks:
            # Temporarily remove the block
            remaining_blocks = [b for b in self.blocks if b.name != test_block.name]
            
            # Check if any remaining block becomes unstable
            for block in remaining_blocks:
                temp_tower = Tower(self.cfg)
                temp_tower.blocks = remaining_blocks
                
                if not temp_tower.is_block_stable(block) and original_stability[block.name]:
                    return test_block.name
        
        return None
    
    def to_ascii(self) -> List[str]:
        """Convert tower to ASCII representation."""
        if not self.blocks:
            return ["Ground: " + "-" * 20]
        
        max_level = max(b.level for b in self.blocks)
        max_col = max(b.end_col for b in self.blocks)
        
        lines = []
        
        # Draw from top to bottom
        for level in range(max_level, 0, -1):
            level_blocks = self.get_blocks_at_level(level)
            
            if level_blocks:
                line = f"Level {level}: "
                
                # Create a character array for this level
                level_chars = [' '] * (max_col + 5)
                
                for block in level_blocks:
                    # Fill the block area
                    for col in range(block.start_col, block.end_col + 1):
                        if col < len(level_chars):
                            level_chars[col] = block.name
                
                # Convert to string and clean up
                level_str = ''.join(level_chars).rstrip()
                lines.append(line + level_str)
        
        # Add ground
        lines.append("Ground: " + "-" * (max_col + 2))
        
        return lines


class ASCIIBalanceGenerator:
    """Generates ASCII balance puzzles."""
    
    def __init__(self, cfg: BalanceConfig = BalanceConfig()):
        self.cfg = cfg
    
    # ---------- Difficulty 1: Simple Balance ----------
    
    def _generate_simple_balance(self, sample_id: int) -> Dict:
        """Generate simple balance task with clear stable/unstable cases."""
        tower = Tower(self.cfg)
        
        # Create a simple 2-level tower
        base_width = random.randint(4, 8)
        base_start = random.randint(2, 6)
        tower.add_block('A', base_start, base_width, 1)
        
        # Add a top block that may or may not be balanced
        top_width = random.randint(2, 4)
        
        # Randomly choose balanced or unbalanced
        if random.random() < 0.5:
            # Balanced case
            max_offset = max(1, base_width - top_width - 1)
            if max_offset > 0:
                top_start = base_start + random.randint(0, max_offset)
            else:
                top_start = base_start
        else:
            # Unbalanced case
            if random.random() < 0.5:
                # Overhang left
                top_start = base_start - random.randint(1, 2)
            else:
                # Overhang right
                top_start = base_start + base_width - random.randint(0, 1)
        
        tower.add_block('B', top_start, top_width, 2)
        
        balance_result = tower.calculate_tower_balance()
        
        # Map to simple answers
        if balance_result == "stable":
            answer = "stable"
        elif balance_result == "tips_left":
            answer = "tips left"
        elif balance_result == "tips_right":
            answer = "tips right"
        else:
            answer = "unstable"
        
        question = (
            "Looking at this tower of blocks, will it remain stable, tip to the left, "
            "or tip to the right? Answer with 'stable', 'tips left', or 'tips right'."
        )
        
        return {
            "id": f"ascii_balance_{sample_id:03d}",
            "difficulty": 1,
            "tower_ascii": tower.to_ascii(),
            "questions": [{
                "type": "stability_prediction",
                "question": question,
                "answer": answer,
                "meta": {
                    "balance_result": balance_result,
                    "blocks": [(b.name, b.start_col, b.width, b.level) for b in tower.blocks]
                }
            }]
        }
    
    # ---------- Difficulty 2: Critical Support ----------
    
    def _generate_critical_support(self, sample_id: int) -> Dict:
        """Generate critical block identification task."""
        tower = Tower(self.cfg)
        
        # Create a 3-level tower with interdependencies
        # Base layer: two separate blocks
        tower.add_block('A', 2, 3, 1)
        tower.add_block('B', 7, 3, 1)
        
        # Middle layer: bridge block
        bridge_start = 4
        bridge_width = 4
        tower.add_block('C', bridge_start, bridge_width, 2)
        
        # Top layer: block on the bridge
        top_start = bridge_start + 1
        top_width = 2
        tower.add_block('D', top_start, top_width, 3)
        
        # Find critical block
        critical = tower.find_critical_block()
        if critical is None:
            critical = 'C'  # Default to bridge block
        
        question = (
            "Which block is most critical for the tower's stability? "
            "If you remove this block, other blocks would fall. "
            "Answer with the block letter (A, B, C, or D)."
        )
        
        return {
            "id": f"ascii_balance_{sample_id:03d}",
            "difficulty": 2,
            "tower_ascii": tower.to_ascii(),
            "questions": [{
                "type": "critical_block",
                "question": question,
                "answer": critical,
                "meta": {
                    "critical_block": critical,
                    "blocks": [(b.name, b.start_col, b.width, b.level) for b in tower.blocks]
                }
            }]
        }
    
    # ---------- Difficulty 3: Complex Stacking ----------
    
    def _generate_complex_stacking(self, sample_id: int) -> Dict:
        """Generate complex multi-level stability analysis."""
        tower = Tower(self.cfg)
        
        # Create a more complex tower with multiple levels
        # Base
        tower.add_block('A', 3, 6, 1)
        
        # Level 2: two blocks
        tower.add_block('B', 2, 3, 2)
        tower.add_block('C', 6, 3, 2)
        
        # Level 3: spanning block
        span_start = random.choice([1, 4])  # Either balanced or unbalanced
        tower.add_block('D', span_start, 4, 3)
        
        # Level 4: small top block
        if random.random() < 0.5:
            tower.add_block('E', span_start + 1, 2, 4)
        
        balance_result = tower.calculate_tower_balance()
        
        # Generate both stability and critical block questions
        questions = []
        
        # Stability question
        if balance_result == "stable":
            stability_answer = "stable"
        elif balance_result == "tips_left":
            stability_answer = "tips left"
        elif balance_result == "tips_right":
            stability_answer = "tips right"
        else:
            stability_answer = "unstable"
        
        questions.append({
            "type": "stability_prediction",
            "question": "Will this complex tower remain stable or tip over? Answer with 'stable', 'tips left', 'tips right', or 'unstable'.",
            "answer": stability_answer,
            "meta": {"balance_result": balance_result}
        })
        
        # Critical block question
        critical = tower.find_critical_block()
        if critical:
            questions.append({
                "type": "critical_block",
                "question": f"Which block is most critical for maintaining the tower's current structure? Answer with the block letter.",
                "answer": critical,
                "meta": {"critical_block": critical}
            })
        
        return {
            "id": f"ascii_balance_{sample_id:03d}",
            "difficulty": 3,
            "tower_ascii": tower.to_ascii(),
            "questions": questions,
            "meta": {
                "blocks": [(b.name, b.start_col, b.width, b.level) for b in tower.blocks]
            }
        }
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        sample_id = 1
        
        # Difficulty 1: Simple balance
        for _ in range(per_difficulty):
            samples.append(self._generate_simple_balance(sample_id))
            sample_id += 1
        
        # Difficulty 2: Critical support
        for _ in range(per_difficulty):
            samples.append(self._generate_critical_support(sample_id))
            sample_id += 1
        
        # Difficulty 3: Complex stacking
        for _ in range(per_difficulty):
            samples.append(self._generate_complex_stacking(sample_id))
            sample_id += 1
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/ascii_balance") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_balance_dataset.json")
        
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
    gen = ASCIIBalanceGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        if d == 1:
            sample = gen._generate_simple_balance(d)
        elif d == 2:
            sample = gen._generate_critical_support(d)
        else:
            sample = gen._generate_complex_stacking(d)
        
        print(f"=== Difficulty {d} sample ===")
        print("Tower:")
        for line in sample["tower_ascii"]:
            print(line)
        print("Questions:")
        for q in sample["questions"]:
            print(f"Q: {q['question']}")
            print(f"A: {q['answer']}")
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
