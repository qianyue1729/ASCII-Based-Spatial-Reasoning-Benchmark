#!/usr/bin/env python3
"""
3D Folding Data Generator

Unified scenario combining mental origami, incomplete cubes, and tetrahedral folding.

Difficulties:
  1. complete_polyhedra    - standard cube and tetrahedron folding
  2. incomplete_polyhedra  - cubes with missing faces
  3. complex_reasoning     - advanced spatial transformations and rotations

Polyhedra types:
  - cube (6 faces)
  - tetrahedron (4 faces)  
  - incomplete_cube (4-5 faces, missing 1-2 non-bottom faces)

Generates 300 samples: 100 per difficulty.
"""

import json
import os
import random
import hashlib
from enum import Enum
from typing import Dict, List, Tuple, Optional, Set


class FacePosition(Enum):
    # Cube faces
    FRONT = "front"
    BACK = "back"
    LEFT = "left"
    RIGHT = "right"
    TOP = "top"
    BOTTOM = "bottom"
    
    # Tetrahedron faces
    A = "A"
    B = "B"
    C = "C"
    D = "D"


class PolyhedronTopology:
    """Unified topology for different polyhedra."""
    
    def __init__(self):
        # Cube opposite relationships
        self.cube_opposites = {
            FacePosition.FRONT: FacePosition.BACK,
            FacePosition.BACK: FacePosition.FRONT,
            FacePosition.LEFT: FacePosition.RIGHT,
            FacePosition.RIGHT: FacePosition.LEFT,
            FacePosition.TOP: FacePosition.BOTTOM,
            FacePosition.BOTTOM: FacePosition.TOP,
        }
        
        # Cube rotation relationships
        self.cube_rotations = {
            (FacePosition.FRONT, FacePosition.TOP): FacePosition.RIGHT,
            (FacePosition.FRONT, FacePosition.BOTTOM): FacePosition.LEFT,
            (FacePosition.FRONT, FacePosition.LEFT): FacePosition.TOP,
            (FacePosition.FRONT, FacePosition.RIGHT): FacePosition.BOTTOM,
            
            (FacePosition.BACK, FacePosition.TOP): FacePosition.LEFT,
            (FacePosition.BACK, FacePosition.BOTTOM): FacePosition.RIGHT,
            (FacePosition.BACK, FacePosition.LEFT): FacePosition.BOTTOM,
            (FacePosition.BACK, FacePosition.RIGHT): FacePosition.TOP,
            
            (FacePosition.LEFT, FacePosition.TOP): FacePosition.FRONT,
            (FacePosition.LEFT, FacePosition.BOTTOM): FacePosition.BACK,
            (FacePosition.LEFT, FacePosition.FRONT): FacePosition.BOTTOM,
            (FacePosition.LEFT, FacePosition.BACK): FacePosition.TOP,
            
            (FacePosition.RIGHT, FacePosition.TOP): FacePosition.BACK,
            (FacePosition.RIGHT, FacePosition.BOTTOM): FacePosition.FRONT,
            (FacePosition.RIGHT, FacePosition.FRONT): FacePosition.TOP,
            (FacePosition.RIGHT, FacePosition.BACK): FacePosition.BOTTOM,
            
            (FacePosition.TOP, FacePosition.FRONT): FacePosition.RIGHT,
            (FacePosition.TOP, FacePosition.BACK): FacePosition.LEFT,
            (FacePosition.TOP, FacePosition.LEFT): FacePosition.FRONT,
            (FacePosition.TOP, FacePosition.RIGHT): FacePosition.BACK,
            
            (FacePosition.BOTTOM, FacePosition.FRONT): FacePosition.LEFT,
            (FacePosition.BOTTOM, FacePosition.BACK): FacePosition.RIGHT,
            (FacePosition.BOTTOM, FacePosition.LEFT): FacePosition.BACK,
            (FacePosition.BOTTOM, FacePosition.RIGHT): FacePosition.FRONT,
        }
        
        # Tetrahedron adjacencies (fan net: A center, B/C/D around)
        self.tetra_adjacencies = {
            FacePosition.A: [FacePosition.B, FacePosition.C, FacePosition.D],
            FacePosition.B: [FacePosition.A],
            FacePosition.C: [FacePosition.A],
            FacePosition.D: [FacePosition.A],
        }


class NetRenderer:
    """Renders polyhedron nets as ASCII art with closed cells."""
    
    def layout_to_ascii(self, layout: List[List[str]]) -> str:
        """Convert layout to ASCII art with properly closed cells."""
        if not layout:
            return ""
        
        max_cols = max(len(row) for row in layout)
        
        # Normalize row lengths
        norm_layout: List[List[str]] = []
        for row in layout:
            norm_row = row + [""] * (max_cols - len(row))
            norm_layout.append(norm_row)
        
        lines: List[str] = []
        
        for row in norm_layout:
            if not any(row):
                continue
            
            # Top border
            top = ""
            for col_idx, cell in enumerate(row):
                if cell:
                    top += "+---"
                else:
                    if any(row[i] for i in range(col_idx + 1, len(row))):
                        top += "    "
            if top:
                top += "+"
                lines.append(top)
            
            # Content line
            content = ""
            for col_idx, cell in enumerate(row):
                if cell:
                    content += f"| {cell} "
                else:
                    if any(row[i] for i in range(col_idx + 1, len(row))):
                        content += "    "
            if content:
                content += "|"
                lines.append(content)
            
            # Bottom border
            bottom = ""
            for col_idx, cell in enumerate(row):
                if cell:
                    bottom += "+---"
                else:
                    if any(row[i] for i in range(col_idx + 1, len(row))):
                        bottom += "    "
            if bottom:
                bottom += "+"
                lines.append(bottom)
        
        return "\n".join(lines)


class ThreeDFoldingGenerator:
    """Unified generator for 3D folding scenarios."""
    
    def __init__(self):
        self.topology = PolyhedronTopology()
        self.renderer = NetRenderer()
        self.symbol_pool = ['*', '@', '#', '$', '%', '&', '!', '?', '+', '-', '=', '~', '^', '|']
        self.generated_samples: Set[str] = set()  # For deduplication
    
    def _get_sample_hash(self, sample: Dict) -> str:
        """Generate a hash for a sample based on its key characteristics."""
        # Create a canonical representation for hashing
        key_data = {
            'polyhedron_type': sample.get('polyhedron_type'),
            'face_symbols': sample.get('face_symbols'),
            'missing_faces': sample.get('missing_faces', []),
            'ascii_net': sample.get('ascii_net'),
            'questions': [
                {
                    'type': q.get('type'),
                    'question': q.get('question'),
                    'answer': q.get('answer')
                } for q in sample.get('questions', [])
            ]
        }
        
        # Convert to string and hash
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _generate_symbols(self, count: int) -> List[str]:
        """Generate unique symbols."""
        return random.sample(self.symbol_pool, count)
    
    # ---------- Cube Nets ----------
    
    def _generate_cube_net(self, face_symbols: Dict[FacePosition, str], net_type: str = None) -> List[List[str]]:
        """Generate cube net layout."""
        if net_type is None:
            net_type = random.choice(['cross', 't_shape', 'z_shape', 'l_shape'])
        
        if net_type == 'cross':
            return [
                ['', face_symbols[FacePosition.TOP], ''],
                [face_symbols[FacePosition.LEFT], face_symbols[FacePosition.FRONT], 
                 face_symbols[FacePosition.RIGHT], face_symbols[FacePosition.BACK]],
                ['', face_symbols[FacePosition.BOTTOM], '']
            ]
        elif net_type == 't_shape':
            return [
                [face_symbols[FacePosition.TOP], face_symbols[FacePosition.FRONT], 
                 face_symbols[FacePosition.BOTTOM]],
                ['', face_symbols[FacePosition.LEFT], ''],
                ['', face_symbols[FacePosition.RIGHT], ''],
                ['', face_symbols[FacePosition.BACK], '']
            ]
        elif net_type == 'z_shape':
            return [
                [face_symbols[FacePosition.TOP], face_symbols[FacePosition.FRONT], ''],
                ['', face_symbols[FacePosition.LEFT], face_symbols[FacePosition.RIGHT]],
                ['', '', face_symbols[FacePosition.BOTTOM], face_symbols[FacePosition.BACK]]
            ]
        else:  # l_shape
            return [
                [face_symbols[FacePosition.TOP], '', ''],
                [face_symbols[FacePosition.FRONT], face_symbols[FacePosition.RIGHT], face_symbols[FacePosition.BACK]],
                [face_symbols[FacePosition.BOTTOM], '', ''],
                [face_symbols[FacePosition.LEFT], '', '']
            ]
    
    def _generate_incomplete_cube_net(self, face_symbols: Dict[FacePosition, str], missing_faces: List[FacePosition]) -> List[List[str]]:
        """Generate incomplete cube net with missing faces."""
        # Use cross layout as base
        layout = [
            ['', face_symbols.get(FacePosition.TOP, ''), ''],
            [face_symbols.get(FacePosition.LEFT, ''), face_symbols.get(FacePosition.FRONT, ''), 
             face_symbols.get(FacePosition.RIGHT, ''), face_symbols.get(FacePosition.BACK, '')],
            ['', face_symbols.get(FacePosition.BOTTOM, ''), '']
        ]
        
        # Remove missing faces
        for face in missing_faces:
            if face == FacePosition.TOP:
                layout[0][1] = ''
            elif face == FacePosition.LEFT:
                layout[1][0] = ''
            elif face == FacePosition.FRONT:
                layout[1][1] = ''
            elif face == FacePosition.RIGHT:
                layout[1][2] = ''
            elif face == FacePosition.BACK:
                layout[1][3] = ''
            elif face == FacePosition.BOTTOM:
                layout[2][1] = ''
        
        return layout
    
    # ---------- Tetrahedron Nets ----------
    
    def _generate_tetra_net(self, face_symbols: Dict[FacePosition, str]) -> List[List[str]]:
        """Generate tetrahedron net (fan layout with closed cells)."""
        return [
            ['', face_symbols[FacePosition.B], ''],
            [face_symbols[FacePosition.C], face_symbols[FacePosition.A], face_symbols[FacePosition.D]]
        ]
    
    # ---------- Question Generation ----------
    
    def _generate_cube_questions(self, face_symbols: Dict[FacePosition, str], missing_faces: List[FacePosition] = None) -> List[Dict]:
        """Generate questions for cube folding."""
        questions = []
        missing_set = set(missing_faces or [])
        
        # Opposite face questions
        for face, symbol in face_symbols.items():
            if face in missing_set:
                continue
            
            opposite_face = self.topology.cube_opposites[face]
            if opposite_face in missing_set:
                answer = "no opposite face"
            else:
                answer = face_symbols[opposite_face]
            
            question = (
                f"If you fold this net into a cube, which symbol is opposite to '{symbol}'? "
                f"If there is no opposite face, answer 'no opposite face'."
            )
            
            questions.append({
                'type': 'opposite_face',
                'question': question,
                'answer': answer,
                'meta': {
                    'face': face.value,
                    'symbol': symbol,
                    'opposite_face': opposite_face.value,
                    'opposite_missing': opposite_face in missing_set
                }
            })
        
        # Rotation questions (only for complete cubes)
        if not missing_faces:
            rotation_samples = random.sample(list(self.topology.cube_rotations.keys()), 2)
            for front_pos, top_pos in rotation_samples:
                right_pos = self.topology.cube_rotations[(front_pos, top_pos)]
                
                question = (
                    f"After folding, if '{face_symbols[front_pos]}' is on the front face and "
                    f"'{face_symbols[top_pos]}' is on the top face, which symbol is on the right face?"
                )
                
                questions.append({
                    'type': 'rotation_reasoning',
                    'question': question,
                    'answer': face_symbols[right_pos],
                    'meta': {
                        'front_face': front_pos.value,
                        'top_face': top_pos.value,
                        'right_face': right_pos.value
                    }
                })
        
        return questions
    
    def _generate_tetra_questions(self, face_symbols: Dict[FacePosition, str]) -> List[Dict]:
        """Generate questions for tetrahedron folding."""
        questions = []
        
        # Adjacency questions
        for face, symbol in face_symbols.items():
            neighbors = self.topology.tetra_adjacencies[face]
            neighbor_syms = [face_symbols[n] for n in neighbors]
            
            question = (
                f"In this tetrahedron net, which symbols are directly adjacent to '{symbol}' "
                f"(sharing an edge with it in the net)? List all of them separated by commas."
            )
            
            questions.append({
                'type': 'tetra_adjacency',
                'question': question,
                'answer': ', '.join(neighbor_syms),
                'meta': {
                    'face': face.value,
                    'symbol': symbol,
                    'adjacent_symbols': neighbor_syms
                }
            })
        
        # Orientation completion
        faces = list(face_symbols.keys())
        front, top = random.sample(faces, 2)
        remaining = [f for f in faces if f not in (front, top)]
        
        question = (
            f"After folding this net into a tetrahedron, suppose the face with symbol "
            f"'{face_symbols[front]}' is at the front and the face with symbol "
            f"'{face_symbols[top]}' is on the top. Which symbols are on the remaining "
            f"two faces? List both symbols separated by a comma."
        )
        
        questions.append({
            'type': 'tetra_orientation',
            'question': question,
            'answer': ', '.join(face_symbols[f] for f in remaining),
            'meta': {
                'front_face': front.value,
                'top_face': top.value,
                'remaining_symbols': [face_symbols[f] for f in remaining]
            }
        })
        
        return questions
    
    # ---------- Difficulty Levels ----------
    
    def _generate_difficulty_1(self, sample_id: int) -> Dict:
        """Difficulty 1: Complete polyhedra (cubes and tetrahedra)."""
        polyhedron_type = random.choice(['cube', 'tetrahedron'])
        
        if polyhedron_type == 'cube':
            symbols = self._generate_symbols(6)
            cube_faces = [FacePosition.FRONT, FacePosition.BACK, FacePosition.LEFT, 
                         FacePosition.RIGHT, FacePosition.TOP, FacePosition.BOTTOM]
            face_symbols = dict(zip(cube_faces, symbols))
            
            layout = self._generate_cube_net(face_symbols)
            questions = self._generate_cube_questions(face_symbols)
            
        else:  # tetrahedron
            symbols = self._generate_symbols(4)
            tetra_faces = [FacePosition.A, FacePosition.B, FacePosition.C, FacePosition.D]
            face_symbols = dict(zip(tetra_faces, symbols))
            
            layout = self._generate_tetra_net(face_symbols)
            questions = self._generate_tetra_questions(face_symbols)
        
        ascii_net = self.renderer.layout_to_ascii(layout)
        
        return {
            'id': f'3d_folding_{sample_id:03d}',
            'difficulty': 1,
            'polyhedron_type': polyhedron_type,
            'ascii_net': ascii_net,
            'face_symbols': {f.value: s for f, s in face_symbols.items()},
            'questions': questions[:3]  # Limit to 3 questions
        }
    
    def _generate_difficulty_2(self, sample_id: int) -> Dict:
        """Difficulty 2: Incomplete cubes with missing faces."""
        symbols = self._generate_symbols(6)
        cube_faces = [FacePosition.FRONT, FacePosition.BACK, FacePosition.LEFT, 
                     FacePosition.RIGHT, FacePosition.TOP, FacePosition.BOTTOM]
        face_symbols = dict(zip(cube_faces, symbols))
        
        # Choose 1-2 faces to remove (never bottom)
        removable_faces = [FacePosition.FRONT, FacePosition.BACK, FacePosition.LEFT, 
                          FacePosition.RIGHT, FacePosition.TOP]
        num_missing = random.randint(1, 2)
        missing_faces = random.sample(removable_faces, num_missing)
        
        # Remove missing faces from symbols
        for face in missing_faces:
            del face_symbols[face]
        
        layout = self._generate_incomplete_cube_net(
            {f: s for f, s in face_symbols.items()}, missing_faces
        )
        questions = self._generate_cube_questions(face_symbols, missing_faces)
        
        ascii_net = self.renderer.layout_to_ascii(layout)
        
        return {
            'id': f'3d_folding_{sample_id:03d}',
            'difficulty': 2,
            'polyhedron_type': 'incomplete_cube',
            'ascii_net': ascii_net,
            'face_symbols': {f.value: s for f, s in face_symbols.items()},
            'missing_faces': [f.value for f in missing_faces],
            'questions': questions[:3]  # Limit to 3 questions
        }
    
    def _generate_difficulty_3(self, sample_id: int) -> Dict:
        """Difficulty 3: Complex reasoning with rotations and transformations."""
        polyhedron_type = random.choice(['cube', 'tetrahedron'])
        
        if polyhedron_type == 'cube':
            symbols = self._generate_symbols(6)
            cube_faces = [FacePosition.FRONT, FacePosition.BACK, FacePosition.LEFT, 
                         FacePosition.RIGHT, FacePosition.TOP, FacePosition.BOTTOM]
            face_symbols = dict(zip(cube_faces, symbols))
            
            # Use more complex net layout
            net_type = random.choice(['z_shape', 'l_shape'])
            layout = self._generate_cube_net(face_symbols, net_type)
            questions = self._generate_cube_questions(face_symbols)
            
        else:  # tetrahedron
            symbols = self._generate_symbols(4)
            tetra_faces = [FacePosition.A, FacePosition.B, FacePosition.C, FacePosition.D]
            face_symbols = dict(zip(tetra_faces, symbols))
            
            layout = self._generate_tetra_net(face_symbols)
            questions = self._generate_tetra_questions(face_symbols)
        
        ascii_net = self.renderer.layout_to_ascii(layout)
        
        return {
            'id': f'3d_folding_{sample_id:03d}',
            'difficulty': 3,
            'polyhedron_type': polyhedron_type,
            'ascii_net': ascii_net,
            'face_symbols': {f.value: s for f, s in face_symbols.items()},
            'questions': questions  # Include all questions for difficulty 3
        }
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        sample_id = 1
        max_attempts = per_difficulty * 10  # Allow more attempts to find unique samples
        
        # Difficulty 1: Complete polyhedra
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_difficulty_1(sample_id)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sample_id += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 1")
        
        # Difficulty 2: Incomplete cubes
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_difficulty_2(sample_id)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sample_id += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 2")
        
        # Difficulty 3: Complex reasoning
        attempts = 0
        generated_count = 0
        while generated_count < per_difficulty and attempts < max_attempts:
            sample = self._generate_difficulty_3(sample_id)
            sample_hash = self._get_sample_hash(sample)
            
            if sample_hash not in self.generated_samples:
                self.generated_samples.add(sample_hash)
                samples.append(sample)
                generated_count += 1
                sample_id += 1
            attempts += 1
        
        if generated_count < per_difficulty:
            print(f"Warning: Only generated {generated_count}/{per_difficulty} unique samples for difficulty 3")
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/3d_folding") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "3d_folding_dataset.json")
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)
        
        print(f"Dataset saved to {path}")
        print(f"Total samples: {len(dataset)}")
        
        # Statistics
        diff_counts = {}
        poly_counts = {}
        qtype_counts = {}
        
        for sample in dataset:
            d = sample["difficulty"]
            diff_counts[d] = diff_counts.get(d, 0) + 1
            
            p = sample["polyhedron_type"]
            poly_counts[p] = poly_counts.get(p, 0) + 1
            
            for q in sample["questions"]:
                t = q["type"]
                qtype_counts[t] = qtype_counts.get(t, 0) + 1
        
        print("\n=== Difficulty distribution ===")
        for d, c in sorted(diff_counts.items()):
            print(f"  {d}: {c}")
        
        print("=== Polyhedron type distribution ===")
        for p, c in poly_counts.items():
            print(f"  {p}: {c}")
        
        print("=== Question type distribution ===")
        for t, c in qtype_counts.items():
            print(f"  {t}: {c}")
        
        return path


if __name__ == "__main__":
    gen = ThreeDFoldingGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        if d == 1:
            sample = gen._generate_difficulty_1(d)
        elif d == 2:
            sample = gen._generate_difficulty_2(d)
        else:
            sample = gen._generate_difficulty_3(d)
        
        print(f"=== Difficulty {d} sample ({sample['polyhedron_type']}) ===")
        print("Net:")
        print(sample['ascii_net'])
        print("Questions:")
        for q in sample['questions'][:2]:
            print(f"Q: {q['question']}")
            print(f"A: {q['answer']}")
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
