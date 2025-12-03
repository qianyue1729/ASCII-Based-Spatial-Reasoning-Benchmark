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

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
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
        "I": [[(0, 0), (0, 1), (0, 2), (0, 3)]],  # Line piece
        "O": [[(0, 0), (0, 1), (1, 0), (1, 1)]],  # Square piece
        "T": [[(0, 1), (1, 0), (1, 1), (1, 2)]],  # T piece
        "L": [[(0, 0), (1, 0), (2, 0), (2, 1)]],  # L piece
        "J": [[(0, 1), (1, 1), (2, 0), (2, 1)]],  # J piece
        "S": [[(0, 1), (0, 2), (1, 0), (1, 1)]],  # S piece
        "Z": [[(0, 0), (0, 1), (1, 1), (1, 2)]],  # Z piece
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
        self.grid = [
            [False for _ in range(cfg.well_width)] for _ in range(cfg.well_height)
        ]

    def set_cell(self, row: int, col: int, occupied: bool = True):
        """Set a cell as occupied or empty."""
        if 0 <= row < self.cfg.well_height and 0 <= col < self.cfg.well_width:
            self.grid[row][col] = occupied

    def is_occupied(self, row: int, col: int) -> bool:
        """Check if a cell is occupied."""
        if (
            row < 0
            or row >= self.cfg.well_height
            or col < 0
            or col >= self.cfg.well_width
        ):
            return True  # Out of bounds counts as occupied
        return self.grid[row][col]

    def can_place_piece(
        self, piece_coords: List[Coord], offset_row: int, offset_col: int
    ) -> bool:
        """Check if piece can be placed at given offset."""
        for dr, dc in piece_coords:
            r, c = offset_row + dr, offset_col + dc
            if self.is_occupied(r, c):
                return False
        return True

    def drop_piece(self, piece_coords: List[Coord], start_col: int) -> int:
        """Drop piece from top, return final row position (top-indexed).
        The piece's top-left corner starts at (0, start_col).
        Returns the row index (top-indexed) where the piece's top row will be placed.
        """
        # Find the maximum row offset in the piece (how many rows the piece spans)
        max_dr = max(dr for dr, dc in piece_coords) if piece_coords else 0

        # Try placing from top to bottom
        # Start from row 0 (top) and go down
        for top_row in range(self.cfg.well_height):
            # Check if piece can be placed with top row at top_row
            if not self.can_place_piece(piece_coords, top_row, start_col):
                # Can't place here, so the piece stops at the previous row
                if top_row == 0:
                    # Can't even place at top - this shouldn't happen for valid inputs
                    # But return 0 as a fallback
                    return 0
                return top_row - 1

        # If we can place all the way down without collision,
        # the piece's top row will be at the bottom-most valid position
        # The bottom row of the piece would be at (well_height - 1)
        # So the top row is at (well_height - 1 - max_dr)
        return self.cfg.well_height - 1 - max_dr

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
        """Convert well to ASCII representation with row/col labels. Row labels inverted (0 is bottom)."""
        lines = []
        for r, row in enumerate(self.grid):
            # Invert row label: height-1-r
            # If height=12, row 0 -> label 11, row 11 -> label 0
            label = self.cfg.well_height - 1 - r
            line = f"{label:2d} |"
            for cell in row:
                line += " # " if cell else " . "
            line += "|"
            lines.append(line)
        # Bottom border
        lines.append("   +" + "-" * (self.cfg.well_width * 3) + "+")
        # Column labels
        col_label = "    "
        for c in range(self.cfg.well_width):
            col_label += f"{c:^3}"
        lines.append(col_label)
        return lines

    def copy(self) -> "TetrisWell":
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
            "difficulty": sample["difficulty"],
            "piece_type": sample.get("piece_type"),
        }

        q = sample["questions"][0]
        meta = q.get("meta", {})

        # Calculate well features from ASCII
        # Count # in well_ascii to get fill level
        well_lines = sample.get("well_ascii", [])
        filled_blocks = sum(line.count("#") for line in well_lines)
        features["fill_level"] = filled_blocks // 5  # Bucketize

        if sample["difficulty"] == 1:
            features["start_col"] = sample.get("start_col")
            features["drop_dist"] = meta.get("final_row", 0) // 2

        elif sample["difficulty"] == 2:
            features["lowest_row"] = meta.get("lowest_row")
            # Relative position of best col (left/center/right)
            best_col = meta.get("best_col", 0)
            if best_col < self.cfg.well_width // 3:
                pos = "left"
            elif best_col > 2 * self.cfg.well_width // 3:
                pos = "right"
            else:
                pos = "center"
            features["best_pos"] = pos

        elif sample["difficulty"] == 3:
            features["best_rot"] = meta.get("best_rotation")
            features["lowest_row"] = meta.get("lowest_row")

        return features

    def _generate_random_well(self, fill_ratio: float = 0.3) -> TetrisWell:
        """Generate a well with some random blocks."""
        well = TetrisWell(self.cfg)

        # Fill bottom rows more densely
        for row in range(self.cfg.well_height - 6, self.cfg.well_height):
            for col in range(self.cfg.well_width):
                if random.random() < fill_ratio * (
                    1.5 if row >= self.cfg.well_height - 3 else 1.0
                ):
                    well.set_cell(row, col, True)

        return well

    def _generate_almost_complete_lines(self) -> TetrisWell:
        """Generate a well with lines that are almost complete."""
        well = TetrisWell(self.cfg)

        # Create 2-3 lines that are missing 1-2 blocks
        num_lines = random.randint(2, 3)
        target_rows = random.sample(
            range(self.cfg.well_height - 4, self.cfg.well_height), num_lines
        )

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

        # Choose random simple piece (O or I)
        piece_type = random.choice(["O", "I"])
        block = TetrisBlock(piece_type)
        piece_coords = block.get_rotation(0)  # No rotation for difficulty 1

        # Calculate max column offset in the piece
        max_dc = max(c for r, c in piece_coords) if piece_coords else 0
        # Ensure the piece fits: start_col + max_dc < well_width
        max_start_col = self.cfg.well_width - 1 - max_dc
        start_col = random.randint(0, max_start_col)
        final_row = well.drop_piece(piece_coords, start_col)

        # Create ASCII representation
        well_ascii = well.to_ascii()

        # Show the piece separately
        piece_ascii = self._piece_to_ascii(piece_coords)

        question = (
            f"A {piece_type}-shaped block is dropped from the top with its top-left corner at column {start_col} "
            f"(0-indexed from left). At which row (0-indexed from bottom) will the lowest part of the block finally rest? "
            f"Answer with the row number."
        )

        # Calculate the lowest row that the piece occupies (top-indexed)
        max_dr = max(dr for dr, dc in piece_coords) if piece_coords else 0
        lowest_row_top_idx = final_row + max_dr

        # Convert to bottom-indexed (0 is bottom)
        lowest_row_bot_idx = self.cfg.well_height - 1 - lowest_row_top_idx

        return {
            "id": f"tetris_logic_{sample_id:03d}",
            "difficulty": 1,
            "piece_type": piece_type,
            "piece_ascii": piece_ascii,
            "well_ascii": well_ascii,
            "start_col": start_col,
            "questions": [
                {
                    "type": "drop_prediction",
                    "question": question,
                    "answer": lowest_row_bot_idx,
                    "meta": {
                        "piece_coords": piece_coords,
                        "start_col": start_col,
                        "final_row_top_idx": final_row,
                        "lowest_row_top_idx": lowest_row_top_idx,
                        "lowest_row_bot_idx": lowest_row_bot_idx,
                    },
                }
            ],
        }

    # ---------- Difficulty 2: Best Position (Lowest Drop) ----------

    def _generate_best_drop_position(self, sample_id: int) -> Optional[Dict]:
        """Generate optimal horizontal placement for lowest drop."""

        # Retry loop to ensure non-trivial solution
        for _ in range(20):
            well = self._generate_almost_complete_lines()

            # Complex pieces for difficulty 2 (No I or O)
            piece_type = random.choice(["L", "J", "S", "Z", "T"])
            block = TetrisBlock(piece_type)
            piece_coords = block.get_rotation(0)  # No rotation allowed

            # Test all possible positions
            # We want the LOWEST drop (smallest row number from bottom, i.e., 0 is bottom)
            best_col = 0
            min_bot_row = (
                self.cfg.well_height
            )  # Start with a high value (we want minimum)

            valid_cols = []
            col_to_bot_row = {}  # Store bottom-indexed row for each column

            max_dr = max(dr for dr, dc in piece_coords) if piece_coords else 0

            for col in range(self.cfg.well_width):
                # Check if piece fits horizontally
                max_dc = max(c for r, c in piece_coords) if piece_coords else 0
                if col + max_dc >= self.cfg.well_width:
                    continue  # Piece would overflow

                if well.can_place_piece(piece_coords, 0, col):
                    valid_cols.append(col)
                    final_row_top = well.drop_piece(piece_coords, col)

                    # Calculate lowest row that piece occupies (top-indexed)
                    lowest_row_top = final_row_top + max_dr
                    # Convert to bottom-indexed (0 is bottom)
                    lowest_row_bot = self.cfg.well_height - 1 - lowest_row_top

                    col_to_bot_row[col] = lowest_row_bot

                    # We want the smallest bottom-indexed row (closest to 0)
                    if lowest_row_bot < min_bot_row:
                        min_bot_row = lowest_row_bot
                        best_col = col

            if not valid_cols:
                continue

            # Verify uniqueness of best solution
            best_cols = [
                col for col in valid_cols if col_to_bot_row[col] == min_bot_row
            ]

            if len(best_cols) > 1:
                continue

            best_col = best_cols[0]

            well_ascii = well.to_ascii()
            piece_ascii = self._piece_to_ascii(piece_coords)

            question = (
                f"You can move this {piece_type}-shaped block left or right (no rotation) with its top-left corner at any column. "
                f"What is the lowest possible row (0-indexed from bottom) that the block can drop to? "
                f"Answer with the row number."
            )

            # Calculate the lowest row that the piece occupies
            final_row_top = well.drop_piece(piece_coords, best_col)
            lowest_row_top_idx = final_row_top + max_dr
            lowest_row_bot_idx = min_bot_row

            return {
                "id": f"tetris_logic_{sample_id:03d}",
                "difficulty": 2,
                "piece_type": piece_type,
                "piece_ascii": piece_ascii,
                "well_ascii": well_ascii,
                "questions": [
                    {
                        "type": "best_drop_position",
                        "question": question,
                        "answer": lowest_row_bot_idx,
                        "meta": {
                            "piece_coords": piece_coords,
                            "best_col": best_col,
                            "final_row_top_idx": final_row_top,
                            "lowest_row_top_idx": lowest_row_top_idx,
                            "lowest_row_bot_idx": lowest_row_bot_idx,
                        },
                    }
                ],
            }
        return None

    # ---------- Difficulty 3: Best Rotation & Position (Lowest Drop) ----------

    def _generate_best_rotation_drop(self, sample_id: int) -> Optional[Dict]:
        """Generate optimal rotation and position for lowest drop."""

        for _ in range(20):
            well = self._generate_random_well(fill_ratio=0.4)

            # All pieces allowed, especially those that fit into gaps when rotated
            piece_type = random.choice(["I", "L", "J", "T", "S", "Z"])
            block = TetrisBlock(piece_type)

            best_rotation = 0
            max_row = -1

            # Store all valid (rot, col) -> final_row
            results = []

            for rotation in range(4):
                piece_coords = block.get_rotation(rotation)
                max_c = max(c for r, c in piece_coords) if piece_coords else 0

                for col in range(self.cfg.well_width - max_c):
                    if well.can_place_piece(piece_coords, 0, col):
                        final_row = well.drop_piece(piece_coords, col)
                        results.append({"rot": rotation, "col": col, "row": final_row})

                        if final_row > max_row:
                            max_row = final_row

            if not results:
                continue

            # Find all solutions that reach max_row
            best_solutions = [r for r in results if r["row"] == max_row]

            unique_rotations = set(r["rot"] for r in best_solutions)

            if len(unique_rotations) > 1:
                continue  # Ambiguous rotation

            best_rotation = list(unique_rotations)[0]

            # Find the best_col for this rotation (pick the first one that gives max_row)
            best_solution = next(r for r in best_solutions if r["rot"] == best_rotation)
            best_col = best_solution["col"]

            # Check if rotation actually helped
            all_depths = set(r["row"] for r in results)
            if len(all_depths) == 1:
                continue

            well_ascii = well.to_ascii()
            original_piece = self._piece_to_ascii(block.get_rotation(0))
            rotated_piece = self._piece_to_ascii(block.get_rotation(best_rotation))

            question = (
                f"This {piece_type}-shaped block can be rotated (0-3 times, 90° clockwise each) and moved horizontally with its top-left corner at any column. "
                f"What is the lowest possible point (smallest row number, 0-indexed from bottom) that the block can drop to? "
                f"Answer with the row number."
            )

            # Calculate the lowest row for the best rotation
            best_piece_coords = block.get_rotation(best_rotation)
            max_dr = max(dr for dr, dc in best_piece_coords) if best_piece_coords else 0
            lowest_row_top_idx = max_row + max_dr
            lowest_row_bot_idx = self.cfg.well_height - 1 - lowest_row_top_idx

            return {
                "id": f"tetris_logic_{sample_id:03d}",
                "difficulty": 3,
                "piece_type": piece_type,
                "piece_ascii": original_piece,
                "rotated_piece_ascii": rotated_piece,
                "well_ascii": well_ascii,
                "questions": [
                    {
                        "type": "best_rotation_drop",
                        "question": question,
                        "answer": lowest_row_bot_idx,
                        "meta": {
                            "best_rotation": best_rotation,
                            "best_col": best_col,
                            "final_row_top_idx": max_row,
                            "lowest_row_top_idx": lowest_row_top_idx,
                            "lowest_row_bot_idx": lowest_row_bot_idx,
                        },
                    }
                ],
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
                    line += "#"
                else:
                    line += " "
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
                max_per_feature=5,
            )

        # Difficulty 1
        samples.extend(generate_batch(1, self._generate_basic_drop))

        # Difficulty 2
        samples.extend(generate_batch(2, self._generate_best_drop_position))

        # Difficulty 3
        samples.extend(generate_batch(3, self._generate_best_rotation_drop))

        # Re-assign sequential IDs
        for i, sample in enumerate(samples):
            sample["id"] = f"tetris_logic_{i+1:03d}"

        return samples

    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None) -> str:
        if out_dir is None:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            out_dir = os.path.join(base_dir, "data", "tetris_logic")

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

        # Generate images
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)

        return path

    def _render_images(self, dataset: List[Dict], out_dir: str):
        """Render ASCII art images for the dataset"""
        try:
            sys.path.insert(
                0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            from render_utils import ASCIIImageRenderer

            images_dir = os.path.join(out_dir, "images")
            os.makedirs(images_dir, exist_ok=True)

            # Create renderer once for all images
            renderer = ASCIIImageRenderer()

            for i, sample in enumerate(dataset):
                # Extract ASCII lines for tetris
                lines = []

                # Add piece
                piece = sample.get("piece_ascii", [])
                if isinstance(piece, list):
                    lines.extend(piece)

                # Add rotated piece if exists
                if "rotated_piece_ascii" in sample and sample["rotated_piece_ascii"]:
                    lines.append("")
                    lines.append("(Rotated)")
                    lines.extend(sample["rotated_piece_ascii"])

                lines.append("")

                # Add well
                well = sample.get("well_ascii", [])
                if isinstance(well, list):
                    lines.extend(well)

                # Render and save image
                img = renderer.render_lines(lines)
                img_path = os.path.join(images_dir, f"{sample['id']}.png")
                img.save(img_path)

                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")

            print(f"✓ All images saved to: {images_dir}")

        except Exception as e:
            print(f"Warning: Failed to render images: {e}")
            print("  (Images can be generated later using render_ascii_only.py)")


if __name__ == "__main__":
    gen = TetrisLogicGenerator()

    # Preview samples
    for d in [1, 2, 3]:
        sample = None
        while sample is None:
            if d == 1:
                sample = gen._generate_basic_drop(d)
            elif d == 2:
                sample = gen._generate_best_drop_position(d)
            else:
                sample = gen._generate_best_rotation_drop(d)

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
