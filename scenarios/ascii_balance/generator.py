#!/usr/bin/env python3
"""
ASCII Balance Tower Generator
Generates balance/stability problems with blocks stacked vertically
"""
import random
import json
import os
import sys
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
from utils import Sampler

@dataclass
class BalanceConfig:
    max_height: int = 4
    max_blocks_per_level: int = 3
    min_block_width: int = 3
    max_block_width: int = 8

class Block:
    def __init__(self, name: str, start_col: int, width: int, level: int):
        self.name = name
        self.start_col = start_col
        self.width = width
        self.level = level
        self.end_col = start_col + width - 1
        self.center = (start_col + self.end_col) / 2.0
    
    def overlaps_with(self, other: 'Block') -> bool:
        """Check if this block horizontally overlaps with another block"""
        return not (self.end_col < other.start_col or self.start_col > other.end_col)
    
    def __repr__(self):
        return f"Block({self.name}, col={self.start_col}-{self.end_col}, lvl={self.level})"

class Tower:
    def __init__(self, cfg: BalanceConfig):
        self.cfg = cfg
        self.blocks: List[Block] = []
    
    def add_block(self, name: str, start_col: int, width: int, level: int) -> bool:
        """
        Add a block to the tower
        Returns False if block would overlap with another block at same level
        """
        new_block = Block(name, start_col, width, level)
        
        # Check if this block overlaps with any existing block at the same level
        for existing in self.blocks:
            if existing.level == level and new_block.overlaps_with(existing):
                return False  # Overlap detected, don't add
        
        self.blocks.append(new_block)
        return True
    
    def get_blocks_at_level(self, level: int) -> List[Block]:
        """Get all blocks at a specific level"""
        return [b for b in self.blocks if b.level == level]
    
    def get_supporting_blocks(self, block: Block) -> List[Block]:
        """Get blocks that support this block (at level-1)"""
        if block.level == 1:
            return []  # Ground level has no supporters
        return [b for b in self.blocks if b.level == block.level - 1 and block.overlaps_with(b)]
    
    def settle(self):
        """Let blocks fall down if they have no support"""
        max_iterations = self.cfg.max_height + 5
        for _ in range(max_iterations):
            changed = False
            
            for block in self.blocks:
                if block.level == 1:
                    continue
                
                # Check if block has support
                supporters = self.get_supporting_blocks(block)
                
                if not supporters:
                    # Fall one level
                    block.level -= 1
                    changed = True
                    # Update end_col and center after falling
                    block.end_col = block.start_col + block.width - 1
                    block.center = (block.start_col + block.end_col) / 2.0
            
            if not changed:
                break
    
    def is_stable(self) -> bool:
        """
        Check if tower is stable by checking EACH INDIVIDUAL BLOCK
        Each block is independent and must be stable on its own support
        Returns True if stable, False if unstable
        """
        if not self.blocks:
            return True
        
        # Check each block individually
        for block in self.blocks:
            if block.level == 1:
                # Ground level blocks are always stable
                continue
            
            # Get blocks that support this block
            supporters = self.get_supporting_blocks(block)
            
            if not supporters:
                # No support at all
                return False
            
            # Calculate this block's center of mass (just its own center)
            block_com = block.center
            
            # Find the support range for this specific block
            support_min = min(s.start_col for s in supporters)
            support_max = max(s.end_col for s in supporters)
            
            # Check if block's COM is within its support range
            epsilon = 0.5
            if block_com < support_min - epsilon or block_com > support_max + epsilon:
                # This block would tip over
                return False
        
        return True
    
    def find_critical_blocks(self) -> List[str]:
        """
        Find critical blocks: blocks whose removal would make the tower unstable.
        Returns list of critical block names.
        """
        if not self.is_stable():
            # If tower is already unstable, no blocks are "critical"
            return []
        
        critical = []
        
        for block in self.blocks:
            # Create a copy without this block
            temp_tower = Tower(self.cfg)
            for b in self.blocks:
                if b.name != block.name:
                    temp_tower.add_block(b.name, b.start_col, b.width, b.level)
            
            # Let blocks settle after removal
            temp_tower.settle()
            
            # Check if resulting tower is unstable
            if not temp_tower.is_stable():
                critical.append(block.name)
        
        return critical
    
    def to_ascii(self) -> List[str]:
        """Convert tower to ASCII representation"""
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
                char = block.name[0]
                for k in range(start_idx, end_idx + 1):
                    if 0 <= k < canvas_width:
                        line_chars[k] = char
            
            lines.append(f"Level {level}: " + "".join(line_chars).rstrip())
        
        lines.append("Ground: " + "-" * canvas_width)
        return lines

class ASCIIBalanceGenerator:
    def __init__(self):
        self.cfg = BalanceConfig()
        self.sampler = Sampler()
    
    def _generate_random_tower(self) -> Tower:
        """Generate a random tower"""
        tower = Tower(self.cfg)
        
        # Decide number of levels (2-4)
        num_levels = random.randint(2, self.cfg.max_height)
        
        # Generate blocks level by level
        names = list("ABCDEFGHIJ")
        name_idx = 0
        
        for level in range(1, num_levels + 1):
            # Number of blocks at this level
            num_blocks = random.randint(1, self.cfg.max_blocks_per_level)
            
            added_at_level = 0
            attempts = 0
            max_attempts = 20
            
            while added_at_level < num_blocks and attempts < max_attempts:
                attempts += 1
                
                if name_idx >= len(names):
                    break
                
                width = random.randint(self.cfg.min_block_width, self.cfg.max_block_width)
                
                # Position: random but try to overlap with blocks below
                if level == 1:
                    # Ground level: anywhere, but avoid overlap
                    # Try multiple positions
                    for _ in range(10):
                        start_col = random.randint(-5, 10)
                        if tower.add_block(names[name_idx], start_col, width, level):
                            name_idx += 1
                            added_at_level += 1
                            break
                else:
                    # Upper levels: try to position near blocks below
                    blocks_below = tower.get_blocks_at_level(level - 1)
                    if blocks_below:
                        base = random.choice(blocks_below)
                        # Position relative to base
                        for _ in range(10):
                            offset = random.randint(-width, base.width)
                            start_col = base.start_col + offset
                            if tower.add_block(names[name_idx], start_col, width, level):
                                name_idx += 1
                                added_at_level += 1
                                break
                    else:
                        start_col = random.randint(-5, 10)
                        if tower.add_block(names[name_idx], start_col, width, level):
                            name_idx += 1
                            added_at_level += 1
        
        # Settle the tower
        tower.settle()
        
        return tower
    
    def _generate_stable_tower(self, max_attempts: int = 100) -> Optional[Tower]:
        """Generate a stable tower"""
        for _ in range(max_attempts):
            tower = self._generate_random_tower()
            if tower.is_stable():
                return tower
        return None
    
    def _generate_unstable_tower(self, max_attempts: int = 100) -> Optional[Tower]:
        """Generate an unstable tower"""
        for _ in range(max_attempts):
            tower = self._generate_random_tower()
            if not tower.is_stable():
                return tower
        return None
    
    def _generate_tower_with_critical(self, max_attempts: int = 100) -> Optional[Tower]:
        """Generate a stable tower that has at least one critical block"""
        for _ in range(max_attempts):
            tower = self._generate_random_tower()
            if tower.is_stable():
                critical = tower.find_critical_blocks()
                if len(critical) > 0:
                    return tower
        return None
    
    def _calculate_difficulty(self, tower: Tower, question_type: str) -> int:
        """
        Calculate difficulty score based on:
        - Number of blocks
        - Number of levels
        - How "close" blocks are to being unstable (margin)
        """
        score = 0
        
        # Number of blocks (more blocks = harder)
        num_blocks = len(tower.blocks)
        score += num_blocks * 3
        
        # Number of levels (more levels = harder)
        max_level = max(b.level for b in tower.blocks) if tower.blocks else 0
        score += max_level * 5
        
        # Check stability margins (how close to tipping)
        min_margin = float('inf')
        unstable_count = 0
        
        for block in tower.blocks:
            if block.level == 1:
                continue
            
            supporters = tower.get_supporting_blocks(block)
            if not supporters:
                unstable_count += 1
                continue
            
            support_min = min(s.start_col for s in supporters)
            support_max = max(s.end_col for s in supporters)
            
            # Calculate margin (how far center is from edge)
            left_margin = block.center - support_min
            right_margin = support_max - block.center
            margin = min(left_margin, right_margin)
            
            if margin < 0:
                unstable_count += 1
            else:
                min_margin = min(min_margin, margin)
        
        # Smaller margin = harder to judge
        if min_margin != float('inf'):
            if min_margin < 0.5:
                score += 8
            elif min_margin < 1.0:
                score += 6
            elif min_margin < 2.0:
                score += 3
        
        # Unstable blocks add complexity
        score += unstable_count * 4
        
        # For critical block questions, add difficulty
        if question_type == "critical":
            critical = tower.find_critical_blocks()
            num_critical = len(critical)
            if num_critical >= 3:
                score += 10
            elif num_critical == 2:
                score += 6
            elif num_critical == 1:
                score += 3
        
        # Map to difficulty 1-3 with better thresholds
        if score <= 18:
            return 1
        elif score <= 30:
            return 2
        else:
            return 3
    
    def _generate_sample(self, target_difficulty: int, question_type: str) -> Optional[Dict]:
        """
        Generate a single sample
        question_type: 'stability' or 'critical'
        """
        max_attempts = 50
        
        for attempt in range(max_attempts):
            if question_type == 'stability':
                # Generate either stable or unstable tower
                if random.random() < 0.5:
                    tower = self._generate_stable_tower()
                    if tower:
                        stability = True
                else:
                    tower = self._generate_unstable_tower()
                    if tower:
                        stability = False
                
                if not tower:
                    continue
                
                diff = self._calculate_difficulty(tower, question_type)
                
                # Accept if difficulty matches (with some tolerance)
                if abs(diff - target_difficulty) <= 1:
                    ascii_art = tower.to_ascii()
                    
                    return {
                        "id": "temp",
                        "difficulty": target_difficulty,
                        "tower_ascii": ascii_art,
                        "questions": [{
                            "type": "stability_prediction",
                            "question": "Is this tower of blocks stable or unstable? Answer with 'stable' or 'unstable'.",
                            "answer": "stable" if stability else "unstable",
                            "meta": {
                                "is_stable": stability
                            }
                        }],
                        "meta": {
                            "num_blocks": len(tower.blocks),
                            "max_level": max(b.level for b in tower.blocks) if tower.blocks else 0
                        }
                    }
            
            elif question_type == 'critical':
                # Generate stable tower (may or may not have critical blocks)
                tower = self._generate_stable_tower()
                
                if not tower or len(tower.blocks) == 0:
                    continue
                
                diff = self._calculate_difficulty(tower, question_type)
                
                if abs(diff - target_difficulty) <= 1:
                    critical_blocks = tower.find_critical_blocks()
                    ascii_art = tower.to_ascii()
                    
                    # Pick a random block to ask about
                    asked_block = random.choice(tower.blocks)
                    
                    # Check if this block is critical
                    is_critical = asked_block.name in critical_blocks
                    
                    return {
                        "id": "temp",
                        "difficulty": target_difficulty,
                        "tower_ascii": ascii_art,
                        "questions": [{
                            "type": "critical_block",
                            "question": f"Is block {asked_block.name} a critical block? A critical block is one that, if removed (and all blocks fall down), makes the tower unstable. Answer with 'true' or 'false'.",
                            "answer": "true" if is_critical else "false",
                            "meta": {
                                "asked_block": asked_block.name,
                                "all_critical_blocks": critical_blocks,
                                "is_critical": is_critical
                            }
                        }],
                        "meta": {
                            "num_blocks": len(tower.blocks),
                            "max_level": max(b.level for b in tower.blocks) if tower.blocks else 0
                        }
                    }
        
        return None
    
    def generate_dataset(self, samples_per_difficulty: int = 100) -> List[Dict]:
        """Generate full dataset"""
        dataset = []
        
        for difficulty in [1, 2, 3]:
            print(f"Generating difficulty {difficulty}...")
            
            # 50% stability questions, 50% critical block questions
            tasks = [
                ('stability', samples_per_difficulty // 2),
                ('critical', samples_per_difficulty // 2)
            ]
            
            for question_type, count in tasks:
                print(f"  - Generating {count} samples for '{question_type}' questions...")
                
                def gen_func(idx):
                    return self._generate_sample(difficulty, question_type)
                
                def feature_extractor(sample):
                    if sample is None:
                        return None
                    return (
                        sample['difficulty'],
                        sample['questions'][0]['type'],
                        sample['meta']['num_blocks'],
                        sample['meta']['max_level']
                    )
                
                batch = self.sampler.generate_batch(
                    generator_func=gen_func,
                    feature_extractor=feature_extractor,
                    target_count=count,
                    max_per_feature=10
                )
                
                dataset.extend(batch)
        
        # Assign proper IDs
        for i, sample in enumerate(dataset, 1):
            sample['id'] = f"ascii_balance_{i:03d}"
        
        return dataset
    
    def _extract_ascii_lines(self, sample: Dict) -> List[str]:
        """Extract ASCII lines for rendering"""
        return sample.get("tower_ascii", [])
    
    def _render_images(self, dataset: List[Dict], out_dir: str):
        """Render ASCII art images for the dataset"""
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
            from render_utils import ASCIIImageRenderer
            
            images_dir = os.path.join(out_dir, "images")
            os.makedirs(images_dir, exist_ok=True)
            
            renderer = ASCIIImageRenderer()
            
            for i, sample in enumerate(dataset):
                lines = self._extract_ascii_lines(sample)
                img = renderer.render_lines(lines)
                img_path = os.path.join(images_dir, f"{sample['id']}.png")
                img.save(img_path)
                
                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")
            
            print(f"✓ All images saved to: {images_dir}")
        except Exception as e:
            print(f"Warning: Failed to render images: {e}")
    
    def save_dataset(self, dataset: List[Dict], output_dir: str = None):
        """Save dataset to JSON file"""
        if output_dir is None:
            output_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                "data", "ascii_balance"
            )
        
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "ascii_balance_dataset.json")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(dataset)} samples to {output_path}")
        
        # Render images
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, output_dir)

if __name__ == "__main__":
    gen = ASCIIBalanceGenerator()
    ds = gen.generate_dataset(100)  # 100 per difficulty = 300 total
    gen.save_dataset(ds)
