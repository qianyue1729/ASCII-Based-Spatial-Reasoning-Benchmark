#!/usr/bin/env python3
"""
ASCII Balance Data Generator (Refactored)

Scenario 7: ASCII Balance (physical intuition & stability analysis)

Features:
- Dynamic tower generation using physics-based stacking logic.
- Feature-based sampling for structural diversity.
- Weighted difficulty scoring.
- Clearer ASCII representation.
- Balanced dataset distribution (Stability vs Critical Block).

"""

import json
import os
import sys
import random
import copy
from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Optional, Set

# Add path to utils
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))
try:
    from scenarios.utils import Sampler
except ImportError:
    # Fallback if running from specific directory
    sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))
    from scenarios.utils import Sampler

@dataclass
class BalanceConfig:
    max_width: int = 20
    max_height: int = 8
    block_names: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

class Block:
    """Represents a block in the tower."""
    
    def __init__(self, name: str, start_col: int, width: int, level: int):
        self.name = name
        self.start_col = start_col
        self.width = width
        self.level = level
        self.end_col = start_col + width - 1
        self.center = start_col + (width - 1) / 2.0  # Logical center
    
    def overlaps_with(self, other: 'Block') -> bool:
        """Check if this block overlaps with another block horizontally."""
        return not (self.end_col < other.start_col or other.end_col < self.start_col)
    
    def is_supported_by(self, other: 'Block') -> bool:
        """Check if this block is supported by another block (must be level below)."""
        if other.level != self.level - 1:
            return False
        return self.overlaps_with(other)

    def __repr__(self):
        return f"Block({self.name}, x={self.start_col}, w={self.width}, y={self.level})"

class Tower:
    """Represents a tower of blocks."""
    
    def __init__(self, cfg: BalanceConfig):
        self.cfg = cfg
        self.blocks: List[Block] = []
    
    def add_block(self, name: str, start_col: int, width: int, level: int):
        """Add a block to the tower."""
        block = Block(name, start_col, width, level)
        self.blocks.append(block)
        return block
    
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

    def settle(self):
        """
        Simulate physics: blocks fall if unsupported until they hit something or ground.
        Iteratively apply gravity.
        """
        changed = True
        # Limit iterations to avoid infinite loops
        for _ in range(self.cfg.max_height + 5):
            if not changed: break
            changed = False
            
            for block in self.blocks:
                if block.level == 1:
                    continue
                
                # Check support at level-1
                supporters = [s for s in self.blocks if s.level == block.level - 1 and block.overlaps_with(s)]
                
                if not supporters:
                    # Fall one step
                    block.level -= 1
                    changed = True

    def calculate_stability(self) -> str:
        """
        Calculate overall tower stability.
        Returns: 'stable', 'tips_left', 'tips_right', 'unstable'
        """
        if not self.blocks:
            return "stable"

        # Check basic local support first
        for block in self.blocks:
            if block.level > 1:
                supporters = self.get_supporting_blocks(block)
                if not supporters:
                    return "unstable"

        max_level = max(b.level for b in self.blocks)
        
        # Check interfaces from top down
        for lvl in range(max_level, 1, -1):
            upper_blocks = [b for b in self.blocks if b.level >= lvl]
            if not upper_blocks: continue
            
            base_blocks = [b for b in self.blocks if b.level == lvl - 1]
            if not base_blocks: return "unstable" 
            
            layer_above_blocks = [b for b in upper_blocks if b.level == lvl]
            
            valid_base_blocks = []
            for base in base_blocks:
                if any(base.overlaps_with(upper) for upper in layer_above_blocks):
                    valid_base_blocks.append(base)
            
            if not valid_base_blocks:
                return "unstable"
                
            total_mass = 0
            weighted_center = 0
            for b in upper_blocks:
                mass = b.width
                total_mass += mass
                weighted_center += mass * b.center
            
            if total_mass == 0: continue
            com_x = weighted_center / total_mass
            
            support_min = min(b.start_col for b in valid_base_blocks)
            support_max = max(b.end_col for b in valid_base_blocks)
            
            epsilon = 0.1
            if com_x < support_min - epsilon:
                return "tips_left"
            elif com_x > support_max + epsilon:
                return "tips_right"
                
        return "stable"

    def find_critical_blocks(self) -> List[Dict]:
        """
        Find critical blocks and the reason they are critical.
        Returns: List of {"name": str, "reason": "support"|"balance"}
        """
        critical = []
        original_state = self.calculate_stability()
        if original_state != "stable":
            return []
            
        for block in self.blocks:
            remaining_blocks = [b for b in self.blocks if b.name != block.name]
            
            temp_tower = Tower(self.cfg)
            for rb in remaining_blocks:
                temp_tower.add_block(rb.name, rb.start_col, rb.width, rb.level)
            
            temp_tower.settle()
            
            reason = None
            new_state = temp_tower.calculate_stability()
            
            if new_state != "stable":
                reason = "balance"
                critical.append({"name": block.name, "reason": reason})
                
        return critical

    def to_ascii(self) -> List[str]:
        """Convert tower to ASCII representation."""
        if not self.blocks:
            return ["(Empty Tower)"]
        
        max_level = max(b.level for b in self.blocks)
        max_col = max(b.end_col for b in self.blocks) + 2
        min_col = min(b.start_col for b in self.blocks) - 2
        
        offset = -min_col if min_col < 0 else 0
        canvas_width = max_col + offset + 2
        
        lines = []
        
        for level in range(max_level, 0, -1):
            level_blocks = self.get_blocks_at_level(level)
            line_chars = [' '] * canvas_width
            
            for block in level_blocks:
                start_idx = block.start_col + offset
                end_idx = block.end_col + offset
                char_to_use = block.name[0]
                for k in range(start_idx, end_idx + 1):
                    if 0 <= k < canvas_width:
                        line_chars[k] = char_to_use
            
            lines.append(f"Level {level}: " + "".join(line_chars).rstrip())
            
        lines.append("Ground: " + "-" * canvas_width)
        return lines

class ASCIIBalanceGenerator:
    def __init__(self):
        self.cfg = BalanceConfig()
        self.sampler = Sampler()
        
        # Difficulty Thresholds (heuristic scores)
        self.diff_thresholds = {
            1: (0, 10),
            2: (11, 20),
            3: (21, 999)
        }

    def _create_random_tower(self, target_diff: int, bias: str = "normal") -> Optional[Tower]:
        """
        Try to create a tower that matches the target difficulty.
        bias: "normal" (random) or "precarious" (favor overhangs/imbalance)
        """
        tower = Tower(self.cfg)
        
        # Random parameters based on difficulty intent
        if target_diff == 1:
            num_levels = random.randint(2, 3)
            target_blocks = random.randint(2, 3)
        elif target_diff == 2:
            num_levels = random.randint(2, 4)
            target_blocks = random.randint(4, 6)
        else:
            num_levels = random.randint(3, 5)
            target_blocks = random.randint(5, 8)
            
        # 1. Base Layer
        num_base = random.choice([1, 1, 2])
        current_col = 2
        names = list(self.cfg.block_names)
        name_idx = 0
        
        for _ in range(num_base):
            width = random.randint(4, 8)
            tower.add_block(names[name_idx], current_col, width, 1)
            name_idx += 1
            current_col += width + random.randint(1, 3) # Gap
            
        # 2. Build Up
        current_level = 2
        failures = 0
        
        while len(tower.blocks) < target_blocks and current_level <= num_levels:
            lower_blocks = tower.get_blocks_at_level(current_level - 1)
            if not lower_blocks: break
                
            supporter = random.choice(lower_blocks)
            width = random.randint(3, min(6, supporter.width + 2))
            
            if bias == "precarious":
                align_options = ['overhang_left', 'overhang_right', 'overhang_left', 'overhang_right', 'center']
            else:
                align_options = ['left', 'right', 'center', 'overhang_left', 'overhang_right']
                
            align_mode = random.choice(align_options)
            
            if align_mode == 'left':
                start = supporter.start_col
            elif align_mode == 'right':
                start = supporter.end_col - width + 1
            elif align_mode == 'center':
                start = int(supporter.center - width / 2)
            elif align_mode == 'overhang_left':
                start = supporter.start_col - random.randint(1, width // 2 + 1)
            else: # overhang_right
                start = supporter.end_col - width + 1 + random.randint(1, width // 2 + 1)
                
            new_block = Block(names[name_idx], start, width, current_level)
            collision = False
            for b in tower.get_blocks_at_level(current_level):
                if new_block.overlaps_with(b):
                    collision = True
                    break
            
            if not collision:
                tower.add_block(names[name_idx], start, width, current_level)
                name_idx += 1
                if random.random() < 0.3:
                    continue
                else:
                    current_level += 1
            else:
                failures += 1
                if failures > 10: break
                    
        return tower

    def _calculate_difficulty(self, tower: Tower, result: str, critical_blocks: List[Dict]) -> int:
        score = 0
        score += len(tower.blocks) * 1
        score += max(b.level for b in tower.blocks) * 2
        
        if critical_blocks:
            score += 2
            if any(c['reason'] == 'balance' for c in critical_blocks):
                score += 4
            crit_names = [c['name'] for c in critical_blocks]
            crit_levels = [b.level for b in tower.blocks if b.name in crit_names]
            if any(l > 1 for l in crit_levels):
                score += 2
            
        if score <= 8: return 1
        if score <= 14: return 2
        return 3

    def _generate_sample(self, target_diff: int, task_target: str) -> Optional[Dict]:
        """
        Generate a single sample matching target difficulty and task.
        
        Args:
            target_diff: Desired difficulty level.
            task_target: 'stability', 'critical_real', 'critical_none'
        """
        
        # Bias logic
        require_critical = (task_target == 'critical_real')
        bias = "precarious" if require_critical else "normal"
        max_attempts = 500 if require_critical else 50
        
        for _ in range(max_attempts):
            tower = self._create_random_tower(target_diff, bias=bias)
            if not tower or not tower.blocks:
                continue
                
            stability = tower.calculate_stability()
            critical_data = tower.find_critical_blocks()
            
            # Calculate actual difficulty
            real_diff = self._calculate_difficulty(tower, stability, critical_data)
            if real_diff != target_diff:
                continue
            
            # --- Strict Task Filtering ---
            if task_target == 'critical_real':
                # Must be stable AND have critical blocks
                if stability != "stable" or not critical_data:
                    continue
            elif task_target == 'critical_none':
                # Must be stable but NO critical blocks (robust)
                if stability != "stable" or critical_data:
                    continue
            elif task_target == 'stability':
                # Just needs to be a valid tower. 
                # Optionally ensure a mix of stable/unstable?
                pass

            # --- Question Generation (ONE question per sample) ---
            questions = []
            
            if 'critical' in task_target:
                # Generate Critical Block Question
                critical_names = [c['name'] for c in critical_data]
                target_crit = None
                
                if critical_data:
                    # Preference: Balance > Support
                    balance_crits = [c['name'] for c in critical_data if c['reason'] == 'balance']
                    support_crits_high = []
                    for c in critical_data:
                        if c['reason'] == 'support':
                            block_obj = next((b for b in tower.blocks if b.name == c['name']), None)
                            if block_obj and block_obj.level > 1:
                                support_crits_high.append(c['name'])
                    
                    if balance_crits:
                        target_crit = random.choice(balance_crits)
                    elif support_crits_high:
                        target_crit = random.choice(support_crits_high)
                    elif critical_names:
                        target_crit = random.choice(critical_names)
                
                answer = target_crit if target_crit else "None"
                
                block_list = ", ".join(sorted([b.name for b in tower.blocks]))
                q_crit = {
                    "type": "critical_block",
                    "question": f"Which block is most critical for the tower's stability? If you remove this block, other blocks would fall. Answer with the block letter ({block_list}) or 'None' if no block is critical.",
                    "answer": answer,
                    "meta": {"all_critical": critical_names}
                }
                questions.append(q_crit)
                
            else:
                # Generate Stability Question
                q_stable = {
                    "type": "stability_prediction",
                    "question": "Looking at this tower of blocks, will it remain stable, tip to the left, or tip to the right? Answer with 'stable', 'tips left', or 'tips right'.",
                    "answer": stability.replace('_', ' '),
                    "meta": {"result": stability}
                }
                questions.append(q_stable)
            
            # Features for Sampler
            # Structure signature
            level_feats = []
            for l in range(1, max(b.level for b in tower.blocks)+1):
                blocks = tower.get_blocks_at_level(l)
                count = len(blocks)
                pos_hash = sum(b.start_col for b in blocks) % 5
                level_feats.append(f"L{l}n{count}p{pos_hash}")
            struct_sig = "-".join(level_feats)
            
            features = {
                "difficulty": real_diff,
                "task": task_target, # Important: distinguish samples by task intent
                "result": stability,
                "struct": struct_sig
            }
            
            return {
                "id": "temp",
                "difficulty": real_diff,
                "tower_ascii": tower.to_ascii(),
                "questions": questions,
                "features": features,
                "meta": {
                    "blocks": [(b.name, b.start_col, b.width, b.level) for b in tower.blocks],
                    "features": features
                }
            }
            
        return None

    def generate_dataset(self, count_per_diff: int = 100):
        dataset = []
        
        def feature_extractor(sample):
            return sample.get('features', {})

        for d in [1, 2, 3]:
            print(f"Generating difficulty {d}...")
            
            # --- Define quotas for uniformity ---
            if d == 1:
                # Diff 1: 50 Stability, 50 Critical (None)
                # (Diff 1 is almost always stable and robust, so finding real criticals is hard/impossible)
                tasks = [('stability', 50), ('critical_none', 50)]
            else:
                # Diff 2/3: 50 Stability, 50 Critical (REAL)
                tasks = [('stability', 50), ('critical_real', 50)]
            
            for task_name, target_count in tasks:
                print(f"  - Generating {target_count} samples for task '{task_name}'...")
                
                def gen_func(idx): 
                    return self._generate_sample(d, task_target=task_name)
                
                batch = self.sampler.generate_batch(
                    generator_func=gen_func,
                    feature_extractor=feature_extractor,
                    target_count=target_count,
                    max_attempts_factor=50, 
                    max_per_feature=5
                )
                
                # Assign IDs and cleanup
                for item in batch:
                    dataset.append(item)
            
        # Re-sort dataset by ID for cleanliness? Or just assign sequential IDs at end
        # Let's assign sequential IDs at the end to handle any batch ordering issues
        for i, item in enumerate(dataset):
            item["id"] = f"ascii_balance_{i+1:03d}"
            # Clean up internal keys used for sampling
            if "features" in item:
                del item["features"]
            if "meta" in item and "features" in item["meta"]:
                del item["meta"]["features"]
                
        return dataset

    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None):
        if out_dir is None:
             out_dir = "/home/ICML/ASCII-copy/data-enhanced/ascii_balance"

        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_balance_dataset.json")
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)
        
        print(f"Saved {len(dataset)} samples to {path}")

if __name__ == "__main__":
    gen = ASCIIBalanceGenerator()
    ds = gen.generate_dataset(100) # 100 per diff
    gen.save_dataset(ds)
