#!/usr/bin/env python3
"""
ASCII Jigsaw Generator
Scenario: Identify the source image/character from a cropped ASCII fragment.
"""

import json
import os
import random
import sys
import hashlib
from typing import List, Dict, Any, Tuple, Optional

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
from utils import Sampler

try:
    from scenarios.ascii_jigsaw.manual_templates import TEMPLATES
except ImportError:
    # Fallback if running from different cwd
    sys.path.append(os.path.join(os.path.dirname(__file__)))
    from manual_templates import TEMPLATES

# Configuration: Characters to generate samples for.
# If empty, selects randomly from all available templates.
# Example: ['A', 'B', '1', '@']
TARGET_CHARS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',  '@', '#', '$', '%', '&', '*', '+', '=', '~', 'γ']

class AsciiJigsawGenerator:
    def __init__(self):
        self.sampler = Sampler()
        self.templates = TEMPLATES
        self.parsed_templates = self._parse_templates()

    def _get_char_from_id(self, tmpl_id: str) -> str:
        parts = tmpl_id.split('_')
        if len(parts) < 2: return "?"
        
        # Determine value based on ID structure
        if parts[0] in ["Letter", "Digit", "Symbol"]:
            # Format: Type_Value or Type_Value_Style
            val = parts[1]
        else:
            # Format: Style_Value (e.g. Colossal_A)
            val = parts[1]
            
        symbol_map = {
            'Exclamation': '!', 'Question': '?', 'At': '@', 'Hash': '#',
            'Dollar': '$', 'Percent': '%', 'Ampersand': '&', 'Asterisk': '*',
            'Plus': '+', 'Minus': '-', 'Equal': '=', 'Slash': '/',
            'Backslash': '\\', 'Pipe': '|', 'LParen': '(', 'RParen': ')',
            'LBracket': '[', 'RBracket': ']', 'LBrace': '{', 'RBrace': '}',
            'Less': '<', 'Greater': '>', 'Caret': '^', 'Tilde': '~',
            'Period': '.', 'Comma': ',', 'Colon': ':', 'Semicolon': ';',
            'Quote': "'", 'DoubleQuote': '"',
            'Gamma': 'γ', 'Omega': 'Ω', 'Theta': 'θ'
        }
        
        if val.isdigit():
             return val # Keep as string '1'
        
        return symbol_map.get(val, val)

    def _parse_templates(self) -> Dict[str, Dict]:
        """Parses raw ASCII strings into 2D grids."""
        parsed = {}
        for t in self.templates:
            raw = t['art'].strip('\n') # Keep internal newlines, strip ends
            lines = raw.split('\n')
            # Normalize width
            max_w = max(len(line) for line in lines) if lines else 0
            grid = []
            for line in lines:
                padded = line.ljust(max_w, ' ')
                grid.append(list(padded))
            
            # Identify if it's a character template
            # Exclude known texture IDs
            known_textures = ["geometric_waves", "brick_wall", "noise_pattern", "circuit_texture"]
            is_texture = t['id'] in known_textures or t['id'].startswith("Texture_")
            is_char = not is_texture

            parsed[t['id']] = {
                'grid': grid,
                'raw': raw,
                'rows': len(grid),
                'cols': max_w,
                'type': 'char' if is_char else 'texture',
                'char_val': self._get_char_from_id(t['id']) if is_char else None
            }
        return parsed

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        q = sample['questions'][0]
        return {
            'difficulty': sample['difficulty'],
            'source_id': sample['source_id'],
            'crop_pos': f"{sample['crop_r']},{sample['crop_c']}",
            'ans': q['answer']
        }

    def _calculate_score(self, r: int, c: int, size: int, rows: int, cols: int) -> float:
        """
        Calculates difficulty score based on:
        1. Size Ratio: (crop_area / total_area) -> Larger is harder (for identification)
        2. Center Proximity: (1 - dist_to_center/max_dist) -> Center is harder
        Range approx 0.0 to 2.0
        """
        # 1. Size Ratio
        area_ratio = (size * size) / (rows * cols)
        
        # 2. Center Proximity
        center_y, center_x = rows / 2.0, cols / 2.0
        crop_cy, crop_cx = r + size / 2.0, c + size / 2.0
        
        dist = ((crop_cy - center_y)**2 + (crop_cx - center_x)**2) ** 0.5
        max_dist = (center_y**2 + center_x**2) ** 0.5
        
        # Avoid div by zero for 1x1 grid
        if max_dist == 0: max_dist = 1 
        
        proximity = 1.0 - (dist / max_dist)
        
        return area_ratio + proximity

    def _get_smart_crop(self, tmpl_id: str, min_s: int, max_s: int, difficulty: int) -> Tuple[List[str], int, int, int]:
        """Gets a crop optimized for difficulty score."""
        data = self.parsed_templates[tmpl_id]
        grid = data['grid']
        rows = data['rows']
        cols = data['cols']
        
        # Define target score ranges
        # Diff 1 (Easy): Low score (Edge + Small) -> Target < 0.8
        # Diff 2 (Med): Mid score -> Target 0.6 - 1.4
        # Diff 3 (Hard): High score (Center + Large) -> Target > 1.2
        
        best_crop = None
        best_diff = float('inf') # Difference from ideal score
        
        # Target ideal scores per difficulty
        if difficulty == 1: ideal_score = 0.4
        elif difficulty == 2: ideal_score = 1.0
        else: ideal_score = 1.6
        
        for _ in range(50): # Try 50 candidates
            # Pick random size in range
            size = random.randint(min_s, max_s)
            
            if rows < size or cols < size: continue
            
            r = random.randint(0, rows - size)
            c = random.randint(0, cols - size)
            
            # Check content
            has_content = False
            crop_attempt = []
            for i in range(size):
                row_str = "".join(grid[r+i][c:c+size])
                crop_attempt.append(row_str)
                if row_str.strip(): has_content = True
            
            if not has_content: continue
            
            # Calculate Score
            score = self._calculate_score(r, c, size, rows, cols)
            
            # Calculate closeness to ideal
            diff = abs(score - ideal_score)
            
            if diff < best_diff:
                best_diff = diff
                best_crop = (crop_attempt, r, c, size)
                
            # Early exit if "good enough"
            if diff < 0.2:
                return best_crop
                
        # Return best found, or None if nothing valid found
        if best_crop:
            return best_crop
            
        return None, -1, -1, -1

    def _add_border(self, grid: List[str]) -> List[str]:
        if not grid: return []
        width = len(grid[0])
        border_line = "+" + "-" * width + "+"
        new_grid = [border_line]
        for row in grid:
            new_grid.append(f"|{row}|")
        new_grid.append(border_line)
        return new_grid

    def _format_options_grid(self, options: List[List[str]], columns: int = 2) -> str:
        # Convert grids to list of lines
        max_h = 0
        padded_options = []
        
        # First pass: find max height across all options to align rows
        for opt in options:
            max_h = max(max_h, len(opt))
            
        # Second pass: pad height and calculate max width per option
        for opt in options:
            w = max(len(line) for line in opt) if opt else 0
            # Pad height
            padded = opt + [" " * w] * (max_h - len(opt))
            # Pad width
            padded = [line.ljust(w) for line in padded]
            padded_options.append(padded)
            
        # Determine layout
        total_options = len(options)
        rows = (total_options + columns - 1) // columns
        
        # Build string
        output = ""
        gap = "    " # Gap between columns
        
        for r in range(rows):
            # Indices for this row of options
            start_idx = r * columns
            end_idx = min(start_idx + columns, total_options)
            row_indices = range(start_idx, end_idx)
            
            # Header line: (A)   (B)
            header = ""
            for i in row_indices:
                letter = chr(ord('A') + i)
                # Width of this option
                opt_width = len(padded_options[i][0]) if padded_options[i] else 0
                label = f"({letter})"
                header += label.ljust(opt_width) + gap
            output += header.rstrip() + "\n"
            
            # Content lines
            for line_idx in range(max_h):
                line_str = ""
                for i in row_indices:
                    content = padded_options[i][line_idx]
                    line_str += content + gap
                output += line_str.rstrip() + "\n"
            
            output += "\n" # Gap between rows of options
            
        return output.rstrip()

    def _generate_jigsaw_puzzle(self, sid: int, difficulty: int = 1) -> Dict:
        """Difficulty 1: Identify missing fragment (Jigsaw)"""
        # 1. Select a random character template
        char_templates = [k for k, v in self.parsed_templates.items() if v['type'] == 'char']
        
        if TARGET_CHARS:
            filtered = []
            for tid in char_templates:
                cval = self.parsed_templates[tid]['char_val']
                if cval in TARGET_CHARS:
                    filtered.append(tid)
            if filtered:
                char_templates = filtered

        target_id = random.choice(char_templates)
        target_data = self.parsed_templates[target_id]
        correct_char = target_data['char_val']
        
        # 2. Determine Crop Size Range based on difficulty and image size
        grid = target_data['grid']
        rows = len(grid)
        cols = len(grid[0])
        min_dim = min(rows, cols)
        
        if min_dim < 3: return None # Too small
        
        if difficulty == 1:
            # Easy: Small relative hole (25-40%), minimum 2-3
            low_r, high_r = 0.25, 0.40
            base_min, base_max = 2, 3
        elif difficulty == 2:
            # Medium: Medium relative hole (35-55%), minimum 2-4
            low_r, high_r = 0.35, 0.55
            base_min, base_max = 2, 4
        else: # difficulty == 3
            # Hard: Large relative hole (45-70%), minimum 3-5
            low_r, high_r = 0.45, 0.70
            base_min, base_max = 3, 5
            
        calc_min = int(min_dim * low_r)
        calc_max = int(min_dim * high_r)
        
        min_s = max(base_min, calc_min)
        max_s = max(base_max, calc_max)
        
        # Cap at min_dim - 1 (leave at least 1 row/col context if possible, or allow full width if small)
        # If min_dim is small (e.g. 3), max_s could be 2.
        limit = max(2, min_dim - 1)
        min_s = min(min_s, limit)
        max_s = min(max_s, limit)
        
        if min_s > max_s: min_s = max_s
        
        crop_size = random.randint(min_s, max_s)
        
        # 3. Create Masked Grid and Extract Answer
        # Use _get_smart_crop instead of _get_crop
        # Note: _get_smart_crop returns size as well
        crop_grid, crop_r, crop_c, final_crop_size = self._get_smart_crop(target_id, min_s, max_s, difficulty)
        
        if not crop_grid:
             return None
             
        # Create masked version
        # Deep copy grid
        masked_grid_rows = [row[:] for row in grid]
        for r in range(crop_r, crop_r + final_crop_size):
            for c in range(crop_c, crop_c + final_crop_size):
                # Use a placeholder. '?' or ' ' or '█'
                masked_grid_rows[r][c] = '*'
        
        masked_raw_lines = ["".join(row) for row in masked_grid_rows]
        
        # Add border to the main image
        masked_raw_bordered = self._add_border(masked_raw_lines)
        masked_raw_display = "\n".join(masked_raw_bordered)
        
        # 4. Get Distractors (from other templates)
        # Ideally from same type/style to match visual density
        target_type_prefix = target_id.split('_')[0] + "_" 
        candidates = [k for k in char_templates if k.startswith(target_type_prefix) and k != target_id]
        # Fallback if not enough candidates
        if len(candidates) < 10: 
            candidates = [k for k in char_templates if k != target_id]
        
        distractor_crops = []
        # Track seen grids to ensure uniqueness among options (including the correct answer)
        seen_grids = [crop_grid]
        
        attempts = 0
        # Try to find 3 unique distractors
        while len(distractor_crops) < 3 and attempts < 50:
            attempts += 1
            did = random.choice(candidates)
            
            # Try to get a crop of same size (final_crop_size)
            dcrop, _, _, _ = self._get_smart_crop(did, final_crop_size, final_crop_size, 2)
            
            if dcrop and dcrop not in seen_grids:
                distractor_crops.append(dcrop)
                seen_grids.append(dcrop)
        
        # Fallback fill if we couldn't find enough unique ones (rare)
        while len(distractor_crops) < 3:
             # Create a distinctive dummy pattern
             dummy = ["?"*final_crop_size]*final_crop_size
             # If even dummy is in seen_grids (unlikely unless target was ? block), modify it
             if dummy in seen_grids:
                 dummy = ["X"*final_crop_size]*final_crop_size
                 
             distractor_crops.append(dummy)
             seen_grids.append(dummy)
        
        # 5. Format Question
        options_grid = [crop_grid] + distractor_crops
        
        # Shuffle options
        indices = list(range(4))
        random.shuffle(indices)
        
        final_options = [options_grid[i] for i in indices]
        correct_option_idx = indices.index(0)
        correct_letter = chr(ord('A') + correct_option_idx)
        
        # Use grid formatting
        # Try 4 columns first, check if it fits (assuming 80 chars width)
        # Crop size is small (3-5), usually fits 4 columns easily.
        final_options_bordered = [self._add_border(opt) for opt in final_options]
        options_display = self._format_options_grid(final_options_bordered, columns=4)
            
        # Formulate Question Text based on difficulty
        if difficulty == 1:
            char_hint = f"This is the character '{correct_char}'."
        else:
            char_hint = "Identify the correct missing fragment."

        q_text = (f"The following ASCII art character has a missing piece (marked with '*').\n"
                  f"{char_hint}\n\n"
                  f"{masked_raw_display}\n\n"
                  f"Options:\n{options_display}")
        
        return {
            "id": f"ascii_jigsaw_{sid:03d}",
            "difficulty": difficulty,
            "source_id": target_id,
            "crop_r": crop_r,
            "crop_c": crop_c,
            "crop_size": final_crop_size,
            "full_art": target_data['raw'], 
            "questions": [{
                "type": "jigsaw_fill",
                "question": q_text,
                "answer": correct_letter,
                "meta": {
                    "correct_value": correct_char,
                    "crop_content": crop_grid
                }
            }]
        }

    def generate_dataset(self, count: int = 300) -> List[Dict]:
        samples = []
        
        # Split count roughly equally among difficulties
        c1 = count // 3
        c2 = count // 3
        c3 = count - c1 - c2
        
        print(f"Generating {count} samples: D1={c1}, D2={c2}, D3={c3}")
        
        current_sid = 0
        
        # Difficulty 1
        batch1 = self.sampler.generate_batch(
            lambda sid: self._generate_jigsaw_puzzle(sid, difficulty=1), 
            self._extract_features, c1, 200, 10
        )
        # Fix SIDs
        for s in batch1:
            current_sid += 1
            s['id'] = f"ascii_jigsaw_{current_sid:03d}"
        samples.extend(batch1)
        
        # Difficulty 2
        batch2 = self.sampler.generate_batch(
            lambda sid: self._generate_jigsaw_puzzle(sid, difficulty=2), 
            self._extract_features, c2, 200, 10
        )
        for s in batch2:
            current_sid += 1
            s['id'] = f"ascii_jigsaw_{current_sid:03d}"
        samples.extend(batch2)
        
        # Difficulty 3
        batch3 = self.sampler.generate_batch(
            lambda sid: self._generate_jigsaw_puzzle(sid, difficulty=3), 
            self._extract_features, c3, 200, 10
        )
        for s in batch3:
            current_sid += 1
            s['id'] = f"ascii_jigsaw_{current_sid:03d}"
        samples.extend(batch3)
            
        return samples

    def _extract_ascii_lines(self, sample):
        lines = []
        if "questions" in sample and sample["questions"]:
            question_text = sample["questions"][0].get("question", "")
            all_lines = question_text.split("\n")
            in_ascii = False
            for line in all_lines:
                if line.strip().startswith("+-") or line.strip().startswith("|"):
                    in_ascii = True
                if in_ascii:
                    lines.append(line)
        return lines
    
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
            out_dir = os.path.join(base_dir, "data", "ascii_jigsaw")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "ascii_jigsaw_dataset.json"), 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(dataset)} samples.")
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)

if __name__ == "__main__":
    gen = AsciiJigsawGenerator()
    ds = gen.generate_dataset(300)
    gen.save_dataset(ds)
