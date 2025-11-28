#!/usr/bin/env python3
"""
3D Folding Data Generator (Refactored)

Unified scenario for mental origami.
Polyhedra: Cube, Tetrahedron.

Difficulty Calculation:
  Score = Shape_Weight + Task_Weight (Additive)
  
  Shape Weights:
    - Cube: 10
    - Tetrahedron: 12
    
  Task Weights:
    - Adjacency: 2
    - Opposite: 5
    - Validity: 6
    - Rotation: 8
    - Missing: 16

  Levels:
    - 1: Score < 17
    - 2: 17 <= Score < 26
    - 3: Score >= 26
"""

import json
import os
import random
import sys
from enum import Enum
from typing import Dict, List, Tuple, Optional, Set, Any

# Add parent directory to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import Sampler


class PolyhedronType(Enum):
    CUBE = "cube"
    TETRAHEDRON = "tetrahedron"


class TaskType(Enum):
    ADJACENCY = "adjacency"
    OPPOSITE = "opposite"
    VALIDITY = "validity"
    ROTATION = "rotation"
    MISSING = "missing"


class PolyhedronTopology:
    """Defines topology for various polyhedra."""
    
    def __init__(self):
        # Define faces for each shape
        self.faces = {
            PolyhedronType.CUBE: ['F', 'B', 'L', 'R', 'U', 'D'],  # Front, Back, Left, Right, Up, Down
            PolyhedronType.TETRAHEDRON: ['1', '2', '3', '4'],
        }
        
        # Adjacency map: face -> list of adjacent faces
        self.adjacency = {
            PolyhedronType.CUBE: {
                'F': ['U', 'D', 'L', 'R'],
                'B': ['U', 'D', 'L', 'R'],
                'L': ['U', 'D', 'F', 'B'],
                'R': ['U', 'D', 'F', 'B'],
                'U': ['F', 'B', 'L', 'R'],
                'D': ['F', 'B', 'L', 'R']
            },
            PolyhedronType.TETRAHEDRON: {
                '1': ['2', '3', '4'],
                '2': ['1', '3', '4'],
                '3': ['1', '2', '4'],
                '4': ['1', '2', '3']
            }
        }
        
        # Opposite map: face -> opposite face (if exists)
        self.opposites = {
            PolyhedronType.CUBE: {
                'F': 'B', 'B': 'F', 'L': 'R', 'R': 'L', 'U': 'D', 'D': 'U'
            },
            PolyhedronType.TETRAHEDRON: {}, # No true opposites
        }


class NetRenderer:
    """Renders polyhedron nets as ASCII art with closed cells."""
    
    def render(self, ptype: PolyhedronType, face_symbols: Dict[str, str], net_variant: int = 0, is_valid: bool = True) -> Tuple[str, Dict[str, Any]]:
        """Render net based on type and variant. Returns (ascii, transform_meta)."""
        
        # Dispatch for Invalid Rendering
        if not is_valid:
            if ptype == PolyhedronType.CUBE:
                return self._render_invalid_cube(face_symbols)
            elif ptype == PolyhedronType.TETRAHEDRON:
                return self._render_invalid_tetrahedron(face_symbols)
        
        layout = []
        
        if ptype == PolyhedronType.CUBE:
            # All 11 nets for Cube
            f = face_symbols
            # Net variant 0-10. Default to 0 (cross)
            v = net_variant % 11
            
            if v == 0: # Cross 1-4-1
                layout = [['', f['U'], '', ''], [f['L'], f['F'], f['R'], f['B']], ['', f['D'], '', '']]
            elif v == 1: # T-shape 1-4-1
                layout = [[f['U'], f['F'], f['D'], ''], ['', f['L'], '', ''], ['', f['R'], '', ''], ['', f['B'], '', '']]
            elif v == 2: # Z-shape (3-3)
                layout = [[f['U'], f['F'], ''], ['', f['L'], f['R']], ['', '', f['B']], ['', '', f['D']]]
            # Variant 3: L-shape (4-2)
            elif v == 3:
                layout = [[f['L'], f['F'], f['R'], f['B']], [f['U'], '', '', ''], [f['D'], '', '', '']]
            # Variant 4: 1-4-1 shift
            elif v == 4:
                layout = [['', f['U'], '', ''], [f['L'], f['F'], f['R'], f['B']], ['', '', f['D'], '']]
                else:
                # Fallback to cross
                layout = [['', f['U'], ''], [f['L'], f['F'], f['R'], f['B']], ['', f['D'], '', '']]
                
        elif ptype == PolyhedronType.TETRAHEDRON:
            # Variant 0: Linear Strip (1-2-3-4)
            # Variant 1: Big Triangle (Center 1, Neighbors 2,3,4)
            # Other variants mapped to these two.
            v = net_variant % 2
            return self._render_tetrahedron(face_symbols, variant=v)

        return self._layout_to_ascii_canvas(layout)

    def _render_invalid_cube(self, f: Dict[str, str]) -> Tuple[str, Dict[str, Any]]:
        # Invalid Cube: 2x3 Block (Overlapping)
        vals = list(f.values())
        # Ensure we have enough values
        while len(vals) < 6: vals.append("?")
        
        layout = [
            [vals[0], vals[1], vals[2]],
            [vals[3], vals[4], vals[5]]
        ]
        return self._layout_to_ascii_canvas(layout)

    def _render_invalid_tetrahedron(self, f: Dict[str, str]) -> Tuple[str, Dict[str, Any]]:
        # Invalid Tetra: 4 in a row (Linear Strip is valid, so we need something invalid)
        # How about a square of 4 triangles? (2x2 grid, not possible with regular triangles in ASCII easily)
        # Or 3 triangles meeting at a vertex but disconnected?
        # Actually, a linear strip of 4 IS a valid net for Tetrahedron.
        # Wait, is it? Yes.
        # So for INVALID, we can use a "C" shape? 
        #      /\    /\
        #     / 1\  / 2\
        #    /____\/____\
        #          /\
        #         / 3\
        #        /____\
        #       /\
        #      / 4\
        #     /____\
        # This is also valid (L-shape).
        # What is INVALID for 4 triangles?
        # Overlapping faces? Or 6 triangles?
        # Let's use a cluster that forces overlap.
        # Central 1, surrounded by 3? That's the standard valid net.
        
        # Invalid: 3 in a loop?
        #      /\
        #     / 1\
        #    /____\
        #   /\    /\
        #  / 2\  / 3\
        # /____\/____\
        # (Missing 4th)
        
        vals = {f"f{k}": v for k, v in f.items()}
        # Only show 3 faces to be invalid (incomplete)
        template = """
      /\\
     / {f1}\\
    /____\\
   /\\    /\\
  / {f2}\\  / {f3}\\
 /____\\/____\\
"""
        res = template.format(**vals)
        return res.strip(), {"rotations": 0, "flipped": False}

    def _render_tetrahedron(self, f: Dict[str, str], variant: int = 0) -> Tuple[str, Dict[str, Any]]:
        # Map '1'->'f1'
        vals = {f"f{k}": v for k, v in f.items()}
        
        if variant == 0:
            # Linear Strip (Standard)
            #    /\    /\    /\    /\
            #   / 1\  / 2\  / 3\  / 4\
            #  /____\/____\/____\/____\
            template = """
      /\\    /\\    /\\    /\\
     / {f1}\\  / {f2}\\  / {f3}\\  / {f4}\\
    /____\\/____\\/____\\/____\\
"""
        else:
            # Big Triangle Layout
            # Center 1 (Inverted), Neighbors 2 (Top), 3 (Left), 4 (Right)
            # Structure:
            #       /\
            #      / 2\
            #     /____\
            #    /\ 1  /\
            #   / 3\  / 4\
            #  /____\/____\
            
            # To fit 1 in the center hole:
            # Top Triangle: / {f2} \
            # Bottom Row: / {f3} \  / {f4} \
            # In the gap between 3 and 4, below 2, is 1.
            # Gap shape: \/
            # We need to draw the symbol {f1} there.
            
            # Refined Template (8 chars width triangles):
            # Top:
            #          /\
            #         /  \
            #        / {f2} \
            #       /______\
            # Bottom:
            #      /\      /\
            #     /  \ {f1} /  \
            #    / {f3} \  / {f4} \
            #   /______/\/______\
            
            template = """
          /\\
         /  \\
        / {f2} \\
       /______\\
      /\\      /\\
     /  \\ {f1} /  \\
    / {f3} \\  / {f4} \\
   /______\\/______\\
"""
        
        res = template.format(**vals)
        return res.strip(), {"rotations": 0, "flipped": False}

    def _layout_to_ascii_canvas(self, layout: List[List[str]]) -> Tuple[str, Dict[str, Any]]:
        """Convert grid layout to string using a 2D canvas for proper edge sharing."""
        # 1. Transform (Rotate/Flip)
        grid = [row[:] for row in layout]
        rotations = random.choice([0, 1, 2, 3])
        
        # Normalize grid to rectangle
        max_cols = max(len(row) for row in grid) if grid else 0
        grid = [row + [""] * (max_cols - len(row)) for row in grid]
        
        for _ in range(rotations):
            grid = list(zip(*grid[::-1]))
            grid = [list(row) for row in grid]
            
        flipped = False
        if random.random() < 0.5:
            grid = [row[::-1] for row in grid]
            flipped = True
            
        # 2. Render to Canvas
        if not grid:
            return "", {}
            
        rows = len(grid)
        cols = len(grid[0])
        
        # Cell dimensions: 3 lines high, 5 chars wide (including borders)
        cell_h = 2  # visual height step
        cell_w = 4  # visual width step
        
        canvas_h = rows * cell_h + 1
        canvas_w = cols * cell_w + 1
        canvas = [[' ' for _ in range(canvas_w)] for _ in range(canvas_h)]
        
        for r in range(rows):
            for c in range(cols):
                symbol = grid[r][c]
                if not symbol:
                    continue
                
                # Calculate canvas coordinates
                y = r * cell_h
                x = c * cell_w
                
                # Draw corners
                canvas[y][x] = '+'
                canvas[y][x + cell_w] = '+'
                canvas[y + cell_h][x] = '+'
                canvas[y + cell_h][x + cell_w] = '+'
                
                # Draw horizontal edges
                for k in range(1, cell_w):
                    if canvas[y][x+k] == ' ': canvas[y][x+k] = '-'
                    if canvas[y+cell_h][x+k] == ' ': canvas[y+cell_h][x+k] = '-'
                    
                # Draw vertical edges
                for k in range(1, cell_h):
                    if canvas[y+k][x] == ' ': canvas[y+k][x] = '|'
                    if canvas[y+k][x+cell_w] == ' ': canvas[y+k][x+cell_w] = '|'
                
                # Draw content (centered)
                center_y = y + (cell_h // 2)
                center_x = x + (cell_w // 2)
                
                # Handle multi-char symbols if necessary
                s_len = len(symbol)
                start_x = center_x - (s_len // 2)
                for k, char in enumerate(symbol):
                    canvas[center_y][start_x + k] = char

        # 3. Convert canvas to string
        lines = ["".join(row).rstrip() for row in canvas]
        return "\n".join(lines), {"rotations": rotations, "flipped": flipped}


class ThreeDFoldingGenerator:
    def __init__(self):
        self.topo = PolyhedronTopology()
        self.renderer = NetRenderer()
        self.sampler = Sampler()
        self.symbol_pool = ['*', '@', '#', '$', '%', '&', '!', '?', '=', '~', '^', 'A', 'B', 'X', 'Y']
        
        # Weights configuration (Integer Additive Model)
        self.shape_weights = {
            PolyhedronType.CUBE: 10,
            PolyhedronType.TETRAHEDRON: 12
        }
        
        self.task_weights = {
            TaskType.ADJACENCY: 2,
            TaskType.OPPOSITE: 5,
            TaskType.VALIDITY: 6,
            TaskType.ROTATION: 8,
            TaskType.MISSING: 16
        }

    def _get_difficulty_level(self, ptype: PolyhedronType, ttype: TaskType) -> int:
        # Additive score
        score = self.shape_weights[ptype] + self.task_weights[ttype]
        
        # Level 1: < 17 (Basic shapes + Basic tasks)
        if score < 17: return 1
        # Level 2: 17-25 (Harder shapes + Basic tasks OR Basic shapes + Rotation)
        if score < 26: return 2
        # Level 3: >= 26 (Missing task for all shapes)
        return 3

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        return {
            'ptype': sample['polyhedron_type'],
            'task': sample['questions'][0]['type'],
            'difficulty': sample['difficulty'],
            'net_var': sample.get('net_variant', 0),
            'rot': sample.get('transform_meta', {}).get('rotations'),
            'flip': sample.get('transform_meta', {}).get('flipped')
        }

    def _generate_sample(self, sample_id: int, target_diff: int) -> Optional[Dict]:
        for _ in range(20):
            ptype = random.choice(list(PolyhedronType))
            ttype = random.choice(list(TaskType))
            
            # Tetrahedron doesn't support OPPOSITE
            if ptype == PolyhedronType.TETRAHEDRON and ttype == TaskType.OPPOSITE:
                continue
            
            # Tetrahedron doesn't support ADJACENCY (all adjacent)
            if ptype == PolyhedronType.TETRAHEDRON and ttype == TaskType.ADJACENCY:
                continue

            level = self._get_difficulty_level(ptype, ttype)
            
            if level == target_diff:
                sample = self._create_sample_data(sample_id, ptype, ttype, level)
                if sample.get('questions', [{}])[0].get('type') == 'error':
                    continue
                return sample
        
        return None

    def _create_sample_data(self, uid: int, ptype: PolyhedronType, ttype: TaskType, level: int) -> Dict:
        # 1. Generate Symbols
        faces = self.topo.faces[ptype]
        
        # Special logic for MISSING task: Enforce "Opposite faces have same symbol" for Cube
        if ttype == TaskType.MISSING and ptype == PolyhedronType.CUBE:
            opposites = self.topo.opposites[ptype]
            face_map = {}
            pool = list(self.symbol_pool)
            random.shuffle(pool)
            pairs = []
            processed = set()
            
            for f in faces:
                if f in processed: continue
                if f in opposites:
                    op = opposites[f]
                    pairs.append((f, op))
                    processed.add(f)
                    processed.add(op)
            
            for i, pair in enumerate(pairs):
                sym = pool[i % len(pool)]
                for f in pair:
                    face_map[f] = sym
        else:
            symbols = random.sample(self.symbol_pool, len(faces))
            face_map = dict(zip(faces, symbols))
        
        # 2. Determine Net Variant & Validity
        is_valid = True
        net_variant = random.randint(0, 4) 
        
        if ttype == TaskType.VALIDITY:
            if random.random() < 0.5:
                is_valid = False
                if ptype == PolyhedronType.CUBE:
                    pass 

        # 2. Generate Question
        q_data = self._generate_question(ptype, ttype, face_map, is_valid)
        
        if q_data.get('type') == 'error':
            return {"questions": [{"type": "error"}]}

        # 3. Handle Missing Face
        missing_faces = []
        if ttype == TaskType.MISSING:
            target_face = q_data['meta']['target_face']
            missing_faces = [target_face]
            face_map[target_face] = "" 
            
        # 4. Render
        if not is_valid and ptype == PolyhedronType.CUBE:
             ascii_net, meta = self.renderer.render(ptype, face_map, net_variant, is_valid=False)
        else:
            ascii_net, meta = self.renderer.render(ptype, face_map, net_variant, is_valid=is_valid)
        
        return {
            "id": f"3d_folding_{uid:03d}",
            "difficulty": level,
            "polyhedron_type": ptype.value,
            "task_type": ttype.value,
            "net_variant": net_variant if is_valid else "invalid",
            "ascii_net": ascii_net,
            "transform_meta": meta,
            "questions": [q_data],
            "missing_faces": missing_faces
        }

    def _generate_question(self, ptype: PolyhedronType, ttype: TaskType, face_map: Dict[str, str], is_valid: bool = True) -> Dict:
        if ttype == TaskType.VALIDITY:
            return {
                "type": "validity",
                "question": "Can this net be folded into a closed 3D shape without overlapping faces? Answer Yes or No.",
                "answer": "Yes" if is_valid else "No",
                "meta": {"is_valid": is_valid}
            }
            
        faces = self.topo.faces[ptype]
        
        if ttype == TaskType.ADJACENCY:
            target = random.choice(faces)
            neighbors = self.topo.adjacency[ptype][target]
            neighbor_syms = sorted([face_map[n] for n in neighbors])
            
            return {
                "type": "adjacency",
                "question": f"Which symbols are directly adjacent to '{face_map[target]}' in the 3D folded shape?",
                "answer": ", ".join(neighbor_syms),
                "meta": {"target_face": target}
            }
            
        elif ttype == TaskType.OPPOSITE:
            valid_targets = [f for f in faces if f in self.topo.opposites[ptype]]
            target = random.choice(valid_targets)
            opp = self.topo.opposites[ptype][target]
            
            return {
                "type": "opposite",
                "question": f"Which symbol is on the face opposite to '{face_map[target]}'?",
                "answer": face_map[opp],
                "meta": {"target_face": target, "opp_face": opp}
            }
            
        elif ttype == TaskType.ROTATION:
            if ptype == PolyhedronType.CUBE:
                front = 'F'
                top = 'U'
                right = 'R'
                return {
                    "type": "rotation",
                    "question": f"If you rotate the cube so '{face_map[front]}' is Front and '{face_map[top]}' is Top, which symbol is on the Right?",
                    "answer": face_map[right],
                    "meta": {"f": front, "t": top, "r": right}
                }
            elif ptype == PolyhedronType.TETRAHEDRON:
                # New Orientation Task for Tetrahedron
                # Logic: Pick Bottom and Front. Ask for Left or Right.
                
                # Define Cycles based on Net Variants?
                # No, we should standardise the 3D object.
                # Let's assume a consistent 3D labeling 1-2-3-4.
                # 1 touches 2,3,4.
                # Cycle around 1 (looking from outside): 2->3->4->2 (Counter-Clockwise) -> 2->4->3 (Clockwise)
                # Let's use the map from Linear Strip logic:
                # 2 (Base): 1 -> 4 -> 3 (Clockwise neighbors)
                # 3: 4 -> 1 -> 2
                # 4: 3 -> 2 -> 1
                # 1: 2 -> 3 -> 4
                
                cycles = {
                    '1': ['2', '3', '4'],
                    '2': ['1', '4', '3'],
                    '3': ['4', '1', '2'],
                    '4': ['3', '2', '1']
                }
                
                faces = ['1', '2', '3', '4']
                bottom = random.choice(faces)
                # Front must be neighbor (all are neighbors)
                front = random.choice([f for f in faces if f != bottom])
                
                # Find orientation
                cycle = cycles[bottom]
                try:
                    idx = cycle.index(front)
                except ValueError:
                    return {"type": "error"} # Should not happen
                
                right = cycle[(idx + 1) % 3]
                left = cycle[(idx - 1) % 3]
                
                direction = random.choice(["Left", "Right"])
                target = right if direction == "Right" else left
                
                return {
                    "type": "orientation",
                    "question": f"If face '{face_map[bottom]}' is on the Bottom and '{face_map[front]}' is Front, which symbol is on the {direction}?",
                    "answer": face_map[target],
                    "meta": {"bottom": bottom, "front": front, "target": target, "dir": direction}
                }
            else:
                return {
                    "type": "orientation",
                    "question": "Error",
                    "answer": "Error",
                    "meta": {}
                }

        elif ttype == TaskType.MISSING:
            valid_targets = [f for f in faces if f in self.topo.opposites[ptype]]
            if not valid_targets:
                return {"type": "error", "question": "Error", "answer": "Error"}
                
            target = random.choice(valid_targets)
            opp_face = self.topo.opposites[ptype][target]
            opp_sym = face_map[opp_face]
        
        return {
                "type": "missing_face_inference",
                "question": f"This net is missing one face. The rule for this shape is that opposite faces must have the same symbol. Based on the remaining faces, what symbol must be on the missing face?",
                "answer": opp_sym,
                "meta": {"target_face": target, "opposite_face": opp_face, "inferred_symbol": opp_sym}
            }
            
        return {"question": "Error", "answer": "Error"}
    
    def generate_dataset(self, count: int = 100) -> List[Dict]:
        samples = []
        # We want 100 per difficulty level
        for diff in [1, 2, 3]:
            print(f"Generating Difficulty {diff}...")
            
            def gen_wrapper(uid):
                return self._generate_sample(uid, diff)
                
            batch = self.sampler.generate_batch(
                generator_func=gen_wrapper,
                feature_extractor=self._extract_features,
                target_count=count,
                max_per_feature=5
            )
            samples.extend(batch)
            
        # Re-ID
        for i, s in enumerate(samples):
            s['id'] = f"3d_folding_{i+1:03d}"
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = None):
        if out_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            out_dir = os.path.join(base_dir, "data-enhanced", "3d_folding")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "3d_folding_dataset.json"), 'w') as f:
            json.dump(dataset, f, indent=2)
        print(f"Saved {len(dataset)} samples to {out_dir}")

if __name__ == "__main__":
    gen = ThreeDFoldingGenerator()
    ds = gen.generate_dataset(100)
    gen.save_dataset(ds)
