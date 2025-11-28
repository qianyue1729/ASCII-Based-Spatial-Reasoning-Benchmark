#!/usr/bin/env python3
"""
Tetris Logic Data Generator

Scenario 4: Tetris Logic (gravity + collision detection + rotation)

Difficulties:
  1. basic_drop      - simple gravity, predict landing row
  2. line_clear      - optimal placement for line clearing
  3. rotation_fit    - rotation + fitting into gaps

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
class TetrisConfig:
    well_width: int = 10
    well_height: int = 12


class TetrisBlock:
    """Represents a Tetris piece with rotation states."""
    
    # Standard Tetris pieces as relative coordinates
    PIECES = {
        'I': [[(0,0), (0,1), (0,2), (0,3)]],  # Line piece
        'O': [[(0,0), (0,1), (1,0), (1,1)]],  # Square piece
        'T': [[(0,1), (1,0), (1,1), (1,2)]],  # T piece
        'L': [[(0,0), (1,0), (2,0), (2,1)]],  # L piece
        'J': [[(0,1), (1,1), (2,0), (2,1)]],  # J piece
        'S': [[(0,1), (0,2), (1,0), (1,1)]],  # S piece
        'Z': [[(0,0), (0,1), (1,1), (1,2)]],  # Z piece
    }
    
    def __init__(self, piece_type: str):
        self.piece_type = piece_type
        self.rotations = self._generate_rotations()
    
    def _generate_rotations(self) -> List[List[Coord]]:
        """Generate all 4 rotation states for the piece."""
        base_shape = self.PIECES[self.piece_type][0]
        rotations = [base_shape]
        
        current = base_shape
        for _ in range(3):
            # Rotate 90 degrees clockwise: (r,c) -> (c, -r)
            rotated = [(c, -r) for r, c in current]
            # Normalize to start from (0,0)
            min_r = min(r for r, c in rotated)
            min_c = min(c for r, c in rotated)
            normalized = [(r - min_r, c - min_c) for r, c in rotated]
            rotations.append(normalized)
            current = normalized
        
        return rotations
    
    def get_rotation(self, rotation_state: int) -> List[Coord]:
        """Get piece shape for given rotation state (0-3)."""
        return self.rotations[rotation_state % 4]


class TetrisWell:
    """Represents the Tetris playing field."""
    
    def __init__(self, cfg: TetrisConfig):
        self.cfg = cfg
        # Grid: True = occupied, False = empty
        self.grid = [[False for _ in range(cfg.well_width)] for _ in range(cfg.well_height)]
    
    def set_cell(self, row: int, col: int, occupied: bool = True):
        """Set a cell as occupied or empty."""
        if 0 <= row < self.cfg.well_height and 0 <= col < self.cfg.well_width:
            self.grid[row][col] = occupied
    
    def is_occupied(self, row: int, col: int) -> bool:
        """Check if a cell is occupied."""
        if row < 0 or row >= self.cfg.well_height or col < 0 or col >= self.cfg.well_width:
            return True  # Out of bounds counts as occupied
        return self.grid[row][col]
    
    def can_place_piece(self, piece_coords: List[Coord], offset_row: int, offset_col: int) -> bool:
        """Check if piece can be placed at given offset."""
        for dr, dc in piece_coords:
            r, c = offset_row + dr, offset_col + dc
            if self.is_occupied(r, c):
                return False
        return True
    
    def drop_piece(self, piece_coords: List[Coord], start_col: int) -> int:
        """Drop piece from top, return final row position."""
        for row in range(self.cfg.well_height):
            if not self.can_place_piece(piece_coords, row, start_col):
                return row - 1
        return self.cfg.well_height - 1
    
    def place_piece(self, piece_coords: List[Coord], offset_row: int, offset_col: int):
        """Place piece permanently in the well."""
        for dr, dc in piece_coords:
            r, c = offset_row + dr, offset_col + dc
            if 0 <= r < self.cfg.well_height and 0 <= c < self.cfg.well_width:
                self.set_cell(r, c, True)
    
    def find_complete_lines(self) -> List[int]:
        """Find rows that are completely filled."""
        complete = []
        for row in range(self.cfg.well_height):
            if all(self.grid[row]):
                complete.append(row)
        return complete
    
    def clear_lines(self, lines: List[int]):
        """Clear specified lines and drop everything above."""
        for line in sorted(lines, reverse=True):
            # Remove the line
            del self.grid[line]
            # Add empty line at top
            self.grid.insert(0, [False] * self.cfg.well_width)
    
    def to_ascii(self) -> List[str]:
        """Convert well to ASCII representation."""
        lines = []
        for row in self.grid:
            line = "|"
            for cell in row:
                line += " # " if cell else " . "
            line += "|"
            lines.append(line)
        # Bottom border
        lines.append("+" + "-" * (self.cfg.well_width * 3) + "+")
        return lines
    
    def copy(self) -> 'TetrisWell':
        """Create a deep copy of the well."""
        new_well = TetrisWell(self.cfg)
        new_well.grid = [row[:] for row in self.grid]
        return new_well


class TetrisLogicGenerator:
    """Generates Tetris logic puzzles."""
    
    def __init__(self, cfg: TetrisConfig = TetrisConfig()):
        self.cfg = cfg
        self.sampler = Sampler()

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        """Extract features for structural deduplication."""
        features = {
            'difficulty': sample['difficulty'],
            'piece_type': sample.get('piece_type'),
        }
        
        q = sample['questions'][0]
        meta = q.get('meta', {})
        
        # Calculate well features from ASCII
        # Count # in well_ascii to get fill level
        well_lines = sample.get('well_ascii', [])
        filled_blocks = sum(line.count('#') for line in well_lines)
        features['fill_level'] = filled_blocks // 5  # Bucketize
        
        if sample['difficulty'] == 1:
            features['start_col'] = sample.get('start_col')
            features['drop_dist'] = meta.get('final_row', 0) // 2
            
        elif sample['difficulty'] == 2:
            features['max_cleared'] = meta.get('max_lines_cleared')
            # Relative position of best col (left/center/right)
            best_col = meta.get('best_col', 0)
            if best_col < self.cfg.well_width // 3:
                pos = 'left'
            elif best_col > 2 * self.cfg.well_width // 3:
                pos = 'right'
            else:
                pos = 'center'
            features['best_pos'] = pos
            
        elif sample['difficulty'] == 3:
            features['best_rot'] = meta.get('best_rotation')
            features['score_bucket'] = meta.get('best_score', 0) // 10
            
        return features

    def _generate_random_well(self, fill_ratio: float = 0.3) -> TetrisWell:
        """Generate a well with some random blocks."""
        well = TetrisWell(self.cfg)
        
        # Fill bottom rows more densely
        for row in range(self.cfg.well_height - 6, self.cfg.well_height):
            for col in range(self.cfg.well_width):
                if random.random() < fill_ratio * (1.5 if row >= self.cfg.well_height - 3 else 1.0):
                    well.set_cell(row, col, True)
        
        return well
    
    def _generate_almost_complete_lines(self) -> TetrisWell:
        """Generate a well with lines that are almost complete."""
        well = TetrisWell(self.cfg)
        
        # Create 2-3 lines that are missing 1-2 blocks
        num_lines = random.randint(2, 3)
        target_rows = random.sample(range(self.cfg.well_height - 4, self.cfg.well_height), num_lines)
        
        for row in target_rows:
            # Fill most of the row, leave 1-2 gaps
            gaps = random.randint(1, 2)
            gap_positions = random.sample(range(self.cfg.well_width), gaps)
            
            for col in range(self.cfg.well_width):
                if col not in gap_positions:
                    well.set_cell(row, col, True)
        
        # Add some random blocks in other rows
        for row in range(self.cfg.well_height - 6, self.cfg.well_height):
            if row not in target_rows:
                for col in range(self.cfg.well_width):
                    if random.random() < 0.2:
                        well.set_cell(row, col, True)
        
        return well
    
    # ---------- Difficulty 1: Basic Drop ----------
    
    def _generate_basic_drop(self, sample_id: int) -> Dict:
        """Generate basic drop prediction task."""
        well = self._generate_random_well(fill_ratio=0.25)
        
        # Choose random piece and position
        piece_type = random.choice(list(TetrisBlock.PIECES.keys()))
        block = TetrisBlock(piece_type)
        piece_coords = block.get_rotation(0)  # No rotation for difficulty 1
        
        start_col = random.randint(0, self.cfg.well_width - max(c for r, c in piece_coords) - 1)
        final_row = well.drop_piece(piece_coords, start_col)
        
        # Create ASCII representation
        well_ascii = well.to_ascii()
        
        # Show the piece separately
        piece_ascii = self._piece_to_ascii(piece_coords)
        
        question = (
            f"A {piece_type}-shaped block is dropped from the top at column {start_col} "
            f"(0-indexed from left). At which row will it finally rest? "
            f"Answer with the row number (0-indexed from top)."
        )
        
        return {
            "id": f"tetris_logic_{sample_id:03d}",
            "difficulty": 1,
            "piece_type": piece_type,
            "piece_ascii": piece_ascii,
            "well_ascii": well_ascii,
            "start_col": start_col,
            "questions": [{
                "type": "drop_prediction",
                "question": question,
                "answer": final_row,
                "meta": {
                    "piece_coords": piece_coords,
                    "start_col": start_col,
                    "final_row": final_row
                }
            }]
        }
    
    # ---------- Difficulty 2: Line Clear ----------
    
    def _generate_line_clear(self, sample_id: int) -> Optional[Dict]:
        """Generate optimal placement for line clearing."""
        
        # Retry loop to ensure we get a scenario where line clearing is possible
        for _ in range(20):
            well = self._generate_almost_complete_lines()
            
            piece_type = random.choice(['I', 'T', 'L', 'J'])  # Pieces good for line clearing
            block = TetrisBlock(piece_type)
            piece_coords = block.get_rotation(0)
            
            # Test all possible positions
            best_col = 0
            max_lines_cleared = 0
            possible_cols = []
            
            for col in range(self.cfg.well_width):
                if well.can_place_piece(piece_coords, 0, col):
                    possible_cols.append(col)
                    test_well = well.copy()
                    final_row = test_well.drop_piece(piece_coords, col)
                    test_well.place_piece(piece_coords, final_row, col)
                    
                    complete_lines = test_well.find_complete_lines()
                    if len(complete_lines) > max_lines_cleared:
                        max_lines_cleared = len(complete_lines)
                        best_col = col
            
            # Requirement: Must be able to clear at least one line
            if max_lines_cleared == 0:
                continue
                
            well_ascii = well.to_ascii()
            piece_ascii = self._piece_to_ascii(piece_coords)
            
            question = (
                f"You can move this {piece_type}-shaped block left or right before dropping it. "
                f"Which column position (0-indexed from left) would allow you to clear the most lines? "
                f"Answer with the column number."
            )
            
            return {
                "id": f"tetris_logic_{sample_id:03d}",
                "difficulty": 2,
                "piece_type": piece_type,
                "piece_ascii": piece_ascii,
                "well_ascii": well_ascii,
                "questions": [{
                    "type": "optimal_placement",
                    "question": question,
                    "answer": best_col,
                    "meta": {
                        "piece_coords": piece_coords,
                        "best_col": best_col,
                        "max_lines_cleared": max_lines_cleared
                    }
                }]
            }
        return None
    
    # ---------- Difficulty 3: Rotation Fit ----------
    
    def _generate_rotation_fit(self, sample_id: int) -> Optional[Dict]:
        """Generate rotation and fitting task."""
        
        # Retry loop to ensure rotation actually matters
        for _ in range(20):
            well = self._generate_random_well(fill_ratio=0.4)
            
            piece_type = random.choice(['T', 'L', 'J', 'S', 'Z'])  # Pieces that benefit from rotation
            block = TetrisBlock(piece_type)
            
            # Try different rotations and positions
            best_rotation = 0
            best_col = 0
            best_score = -1
            scores = []
            
            for rotation in range(4):
                piece_coords = block.get_rotation(rotation)
                max_c = max(c for r, c in piece_coords) if piece_coords else 0
                
                local_best_score = -1
                
                for col in range(self.cfg.well_width - max_c):
                    if well.can_place_piece(piece_coords, 0, col):
                        test_well = well.copy()
                        final_row = test_well.drop_piece(piece_coords, col)
                        
                        # Score based on how low it goes + lines cleared
                        score = final_row
                        test_well.place_piece(piece_coords, final_row, col)
                        complete_lines = test_well.find_complete_lines()
                        score += len(complete_lines) * 10
                        
                        if score > local_best_score:
                            local_best_score = score
                            
                        if score > best_score:
                            best_score = score
                            best_rotation = rotation
                            best_col = col
                            
                scores.append(local_best_score)
            
            # Requirement: Rotation must make a difference (scores shouldn't be all same or all -1)
            valid_scores = [s for s in scores if s != -1]
            if not valid_scores:
                continue
            if max(valid_scores) == min(valid_scores):
                continue
            
            well_ascii = well.to_ascii()
            original_piece = self._piece_to_ascii(block.get_rotation(0))
            rotated_piece = self._piece_to_ascii(block.get_rotation(best_rotation))
            
            question = (
                f"This {piece_type}-shaped block can be rotated (0-3 times, 90° clockwise each) and moved horizontally. "
                f"What is the optimal number of 90° clockwise rotations to maximize the score "
                f"(lower placement + line clears)? Answer with the number of rotations (0-3)."
            )
            
            return {
                "id": f"tetris_logic_{sample_id:03d}",
                "difficulty": 3,
                "piece_type": piece_type,
                "piece_ascii": original_piece,
                "rotated_piece_ascii": rotated_piece,
                "well_ascii": well_ascii,
                "questions": [{
                    "type": "rotation_optimization",
                    "question": question,
                    "answer": best_rotation,
                    "meta": {
                        "best_rotation": best_rotation,
                        "best_col": best_col,
                        "best_score": best_score
                    }
                }]
            }
        return None
    
    def _piece_to_ascii(self, piece_coords: List[Coord]) -> List[str]:
        """Convert piece coordinates to ASCII representation."""
        if not piece_coords:
            return [""]
        
        max_r = max(r for r, c in piece_coords)
        max_c = max(c for r, c in piece_coords)
        
        lines = []
        for r in range(max_r + 1):
            line = ""
            for c in range(max_c + 1):
                if (r, c) in piece_coords:
                    line += "##"
                else:
                    line += "  "
            lines.append(line)
        
        return lines
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        
        def generate_batch(diff, gen_func):
            print(f"Generating difficulty {diff}...")
            return self.sampler.generate_batch(
                generator_func=gen_func,
                feature_extractor=self._extract_features,
                target_count=per_difficulty,
                max_attempts_factor=20,
                max_per_feature=5
            )

        # Difficulty 1
        samples.extend(generate_batch(1, self._generate_basic_drop))
        
        # Difficulty 2
        samples.extend(generate_batch(2, self._generate_line_clear))
        
        # Difficulty 3
        samples.extend(generate_batch(3, self._generate_rotation_fit))

        # Re-assign sequential IDs
        for i, sample in enumerate(samples):
            sample['id'] = f"tetris_logic_{i+1:03d}"
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None) -> str:
        if out_dir is None:
             out_dir = "/home/ICML/ASCII-copy/data-enhanced/tetris_logic"
        
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "tetris_logic_dataset.json")
        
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
    gen = TetrisLogicGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        sample = None
        while sample is None:
            if d == 1:
                sample = gen._generate_basic_drop(d)
            elif d == 2:
                sample = gen._generate_line_clear(d)
            else:
                sample = gen._generate_rotation_fit(d)
        
        print(f"=== Difficulty {d} sample ===")
        print("Piece:")
        for line in sample["piece_ascii"]:
            print(line)
        print("\nWell:")
        for line in sample["well_ascii"]:
            print(line)
        print("Q:", sample["questions"][0]["question"])
        print("A:", sample["questions"][0]["answer"])
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
