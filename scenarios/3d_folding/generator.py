import json
import os
import random
import sys
from enum import Enum
from typing import Dict, List, Tuple, Optional, Set, Any

# Add utils to path
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "utils",
    ),
)
from utils import Sampler

# Import manual templates
try:
    from tetrahedron_templates import TETRAHEDRON_TEMPLATES
    from prism_templates import PRISM_TEMPLATES
except ImportError:
    # Fallback or relative import if running from different directory
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from tetrahedron_templates import TETRAHEDRON_TEMPLATES
    from prism_templates import PRISM_TEMPLATES

TEMPLATES = {}
TEMPLATES.update(TETRAHEDRON_TEMPLATES)
TEMPLATES.update(PRISM_TEMPLATES)


class PolyhedronType(Enum):
    CUBE = "cube"
    TETRAHEDRON = "tetrahedron"
    PRISM = "triangular_prism"


class TaskType(Enum):
    VALIDITY = "validity"  # Weight 5
    REASONING = "reasoning"  # Weight 10 (Includes Opposite, Adjacency, Orientation)


class PolyhedronTopology:
    """Defines topology for various polyhedra."""

    def __init__(self):
        # Define faces for each shape
        self.faces = {
            PolyhedronType.CUBE: [
                "F",
                "B",
                "L",
                "R",
                "U",
                "D",
            ],  # Front, Back, Left, Right, Up, Down
            PolyhedronType.TETRAHEDRON: ["1", "2", "3", "4"],  # 4 Triangular faces
            PolyhedronType.PRISM: [
                "1",
                "2",
                "3",
                "4",
                "5",
            ],  # 1=Top, 5=Bottom, 2,3,4=Sides
        }

        # Adjacency map: face -> list of adjacent faces
        self.adjacency = {
            PolyhedronType.CUBE: {
                "F": ["U", "D", "L", "R"],
                "B": ["U", "D", "L", "R"],
                "L": ["U", "D", "F", "B"],
                "R": ["U", "D", "F", "B"],
                "U": ["F", "B", "L", "R"],
                "D": ["F", "B", "L", "R"],
            },
            PolyhedronType.TETRAHEDRON: {
                "1": ["2", "3", "4"],
                "2": ["1", "3", "4"],
                "3": ["1", "2", "4"],
                "4": ["1", "2", "3"],
            },
            PolyhedronType.PRISM: {
                # 1=Top, 5=Bottom. 2,3,4=Sides
                "1": ["2", "3", "4"],
                "5": ["2", "3", "4"],
                "2": ["1", "5", "3", "4"],
                "3": ["1", "5", "2", "4"],
                "4": ["1", "5", "2", "3"],
            },
        }

        # Opposite map: face -> opposite face (if exists)
        self.opposites = {
            PolyhedronType.CUBE: {
                "F": "B",
                "B": "F",
                "L": "R",
                "R": "L",
                "U": "D",
                "D": "U",
            },
            PolyhedronType.TETRAHEDRON: {},  # No true face-to-face opposites
            PolyhedronType.PRISM: {"1": "5", "5": "1"},  # Top and Bottom are opposites
        }


class NetRenderer:
    """Renders polyhedron nets as ASCII art with closed cells."""

    def render(
        self,
        ptype: PolyhedronType,
        face_symbols: Dict[str, str],
        net_variant: int = 0,
        is_valid: bool = True,
    ) -> Tuple[str, Dict[str, Any]]:
        """Render net based on type and variant. Returns (ascii, transform_meta)."""

        # Dispatch for Invalid Rendering
        if not is_valid:
            if ptype == PolyhedronType.CUBE:
                return self._render_invalid_cube(face_symbols)
            # Tetra and Prism handle invalid via templates marked as "error"
            elif ptype == PolyhedronType.TETRAHEDRON:
                return self._render_from_template_selection(
                    ptype, face_symbols, valid_requested=False
                )
            elif ptype == PolyhedronType.PRISM:
                return self._render_from_template_selection(
                    ptype, face_symbols, valid_requested=False
                )

        layout = []

        if ptype == PolyhedronType.CUBE:
            # All 11 nets for Cube - Keep existing procedural logic for Cube
            f = face_symbols
            v = net_variant % 11

            if v == 0:  # Cross 1-4-1
                layout = [
                    ["", f["U"], "", ""],
                    [f["L"], f["F"], f["R"], f["B"]],
                    ["", f["D"], "", ""],
                ]
            elif v == 1:  # T-shape 1-4-1
                layout = [
                    [f["U"], f["F"], f["D"], ""],
                    ["", f["L"], "", ""],
                    ["", f["R"], "", ""],
                    ["", f["B"], "", ""],
                ]
            elif v == 2:  # Z-shape (3-3)
                layout = [
                    [f["U"], f["F"], ""],
                    ["", f["L"], f["R"]],
                    ["", "", f["B"]],
                    ["", "", f["D"]],
                ]
            elif v == 3:  # L-shape (4-2)
                layout = [
                    [f["L"], f["F"], f["R"], f["B"]],
                    [f["U"], "", "", ""],
                    [f["D"], "", "", ""],
                ]
            elif v == 4:  # 1-4-1 shift
                layout = [
                    ["", f["U"], "", ""],
                    [f["L"], f["F"], f["R"], f["B"]],
                    ["", "", f["D"], ""],
                ]
            else:
                layout = [
                    ["", f["U"], ""],
                    [f["L"], f["F"], f["R"], f["B"]],
                    ["", f["D"], "", ""],
                ]

            return self._layout_to_ascii_canvas(layout)

        elif ptype == PolyhedronType.TETRAHEDRON or ptype == PolyhedronType.PRISM:
            return self._render_from_template_selection(
                ptype, face_symbols, valid_requested=True
            )

        return "", {}

    def _render_from_template_selection(
        self, ptype: PolyhedronType, face_symbols: Dict[str, str], valid_requested: bool
    ) -> Tuple[str, Dict[str, Any]]:
        # Filter templates by type and validity
        type_str = ptype.value

        # Map enum value to template type string if different
        if ptype == PolyhedronType.PRISM:
            type_str = "prism"

        target_type = type_str if valid_requested else f"{type_str}-error"

        opts = [k for k, v in TEMPLATES.items() if v["type"] == target_type]

        if not opts:
            # Fallback: if no error templates found, use valid one but mark meta?
            # Or return a generic error message
            return f"Error: No template found for {target_type}", {}

        choice = random.choice(opts)
        return self._render_from_template(TEMPLATES[choice]["template"], face_symbols)

    def _render_from_template(
        self, template_str: str, face_symbols: Dict[str, str]
    ) -> Tuple[str, Dict[str, Any]]:
        """Render using a format string template."""
        # Map faces to a, b, c... format

        fmt_args = {}
        mapping = ["a", "b", "c", "d", "e", "f", "g", "h"]

        # Sort keys to ensure deterministic mapping 1->a, 2->b etc.
        sorted_keys = sorted(face_symbols.keys())

        # Create a direct map from face ID to variable letter
        # Prism: 1,2,3,4,5 -> a,b,c,d,e
        # Tetra: 1,2,3,4 -> a,b,c,d

        for idx, key in enumerate(sorted_keys):
            if idx < len(mapping):
                var_name = mapping[idx]
                fmt_args[var_name] = face_symbols[key]
            else:
                fmt_args[f"f{key}"] = face_symbols[key]

        try:
            res = template_str.format(**fmt_args)
            # Only strip leading/trailing newlines, preserve horizontal indentation
            return res.strip("\n"), {
                "rotations": 0,
                "flipped": False,
                "template_based": True,
            }
        except KeyError as e:
            return f"Error rendering template: missing key {e}.", {}

    def _render_invalid_cube(self, f: Dict[str, str]) -> Tuple[str, Dict[str, Any]]:
        vals = list(f.values())
        while len(vals) < 6:
            vals.append("?")
        layout = [[vals[0], vals[1], vals[2]], [vals[3], vals[4], vals[5]]]
        return self._layout_to_ascii_canvas(layout)

    def _layout_to_ascii_canvas(
        self, layout: List[List[str]]
    ) -> Tuple[str, Dict[str, Any]]:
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
        canvas = [[" " for _ in range(canvas_w)] for _ in range(canvas_h)]

        for r in range(rows):
            for c in range(cols):
                symbol = grid[r][c]
                if not symbol:
                    continue

                # Calculate canvas coordinates
                y = r * cell_h
                x = c * cell_w

                # Draw corners
                canvas[y][x] = "+"
                canvas[y][x + cell_w] = "+"
                canvas[y + cell_h][x] = "+"
                canvas[y + cell_h][x + cell_w] = "+"

                # Draw horizontal edges
                for k in range(1, cell_w):
                    if canvas[y][x + k] == " ":
                        canvas[y][x + k] = "-"
                    if canvas[y + cell_h][x + k] == " ":
                        canvas[y + cell_h][x + k] = "-"

                # Draw vertical edges
                for k in range(1, cell_h):
                    if canvas[y + k][x] == " ":
                        canvas[y + k][x] = "|"
                    if canvas[y + k][x + cell_w] == " ":
                        canvas[y + k][x + cell_w] = "|"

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
        self.symbol_pool = [
            "*",
            "@",
            "#",
            "$",
            "%",
            "&",
            "!",
            "?",
            "=",
            "~",
            "^",
            "A",
            "B",
            "X",
            "Y",
            "C",
            "D",
            "E",
            "G",
            "H",
            "K",
            "M",
            "N",
            "P",
            "Q",
            "R",
            "W",
            "Z",
        ]

        # Weights configuration (User Specified)
        self.shape_weights = {
            PolyhedronType.CUBE: 10,
            PolyhedronType.TETRAHEDRON: 14,
            PolyhedronType.PRISM: 16,
        }

        self.task_weights = {TaskType.VALIDITY: 5, TaskType.REASONING: 10}

    def _get_difficulty_level(self, ptype: PolyhedronType, ttype: TaskType) -> int:
        # Additive score
        score = self.shape_weights[ptype] + self.task_weights[ttype]

        # Level 1 (Easy): < 20
        # Cube(10)+Val(5)=15, Tetra(14)+Val(5)=19
        if score < 20:
            return 1

        # Level 2 (Medium): 20 <= score < 26
        # Cube(10)+Reason(10)=20
        # Prism(16)+Val(5)=21
        # Tetra(14)+Reason(10)=24
        if score < 26:
            return 2

        # Level 3 (Hard): >= 26
        # Prism(16)+Reason(10)=26
        return 3

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        return {
            "ptype": sample["polyhedron_type"],
            "task": sample["task_type"],
            "difficulty": sample["difficulty"],
            "is_valid": sample.get("questions", [{}])[0]
            .get("meta", {})
            .get("is_valid", True),
        }

    def _generate_sample(self, sample_id: int, target_diff: int) -> Optional[Dict]:
        # Define valid combinations for each level to avoid infinite random guessing
        # Level 1 (< 20): Cube+Val(15), Tetra+Val(19)
        # Level 2 (20-25): Prism+Val(21), Cube+Reason(20), Tetra+Reason(24)
        # Level 3 (>= 26): Prism+Reason(26)

        valid_combos = []
        if target_diff == 1:
            valid_combos = [
                (PolyhedronType.CUBE, TaskType.VALIDITY),
                (PolyhedronType.TETRAHEDRON, TaskType.VALIDITY),
            ]
        elif target_diff == 2:
            valid_combos = [
                (PolyhedronType.PRISM, TaskType.VALIDITY),
                (PolyhedronType.CUBE, TaskType.REASONING),
                (PolyhedronType.TETRAHEDRON, TaskType.REASONING),
            ]
        elif target_diff == 3:
            valid_combos = [(PolyhedronType.PRISM, TaskType.REASONING)]

        if not valid_combos:
            return None

        for _ in range(10):  # Try a few times in case of internal generation errors
            ptype, ttype = random.choice(valid_combos)
            level = self._get_difficulty_level(
                ptype, ttype
            )  # Should match, but good to keep consistent

            sample = self._create_sample_data(sample_id, ptype, ttype, level)
            if sample and sample.get("questions", [{}])[0].get("type") != "error":
                return sample

        return None

    def _create_sample_data(
        self, uid: int, ptype: PolyhedronType, ttype: TaskType, level: int
    ) -> Dict:
        # 1. Generate Symbols
        faces = self.topo.faces[ptype]
        symbols = random.sample(self.symbol_pool, len(faces))
        face_map = dict(zip(faces, symbols))

        # 2. Determine Validity
        # Default to Valid
        is_valid = True

        # If task is VALIDITY, flip a coin
        if ttype == TaskType.VALIDITY:
            is_valid = random.choice([True, False])
        else:
            # For reasoning tasks, we usually want a valid net so the question makes sense
            is_valid = True

        # 3. Generate Question
        q_data = self._generate_question(ptype, ttype, face_map, is_valid)

        if q_data.get("type") == "error":
            return {"questions": [{"type": "error"}]}

        # 4. Render
        # Pass is_valid to renderer to select appropriate template (valid vs error)
        ascii_net, meta = self.renderer.render(ptype, face_map, is_valid=is_valid)

        if ascii_net.startswith("Error"):
            return {"questions": [{"type": "error"}]}

        # CLEANED UP OUTPUT FORMAT
        # Only essential fields as requested

        # Extract Q&A
        question_text = q_data["question"]
        answer_text = q_data["answer"]

        return {
            "id": f"3d_folding_{uid:03d}",
            "difficulty": level,
            "polyhedron_type": ptype.value,
            "task_type": ttype.value,
            "ascii_net": ascii_net,
            # Standardized single question format
            "questions": [
                {
                    "type": q_data["type"],
                    "question": question_text,
                    "answer": answer_text,
                    # Minimal meta if needed for validation, can be removed if strictly "just these"
                    "meta": q_data.get("meta", {}),
                }
            ],
        }

    def _generate_question(
        self,
        ptype: PolyhedronType,
        ttype: TaskType,
        face_map: Dict[str, str],
        is_valid: bool,
    ) -> Dict:
        if ttype == TaskType.VALIDITY:
            return {
                "type": "validity_check",
                "question": "Can this net be folded into a closed 3D shape without overlapping faces? Answer Yes or No.",
                "answer": "Yes" if is_valid else "No",
                "meta": {"is_valid": is_valid},
            }

        # Reasoning Tasks (Weight 10)
        # Logic specific to each shape to avoid trivial or impossible questions

        faces = self.topo.faces[ptype]
        possible_subtasks = []

        if ptype == PolyhedronType.CUBE:
            # Cube: Opposite, Adjacency, Orientation (Right Face)
            possible_subtasks = ["opposite", "adjacency", "orientation_right"]

        elif ptype == PolyhedronType.TETRAHEDRON:
            # Tetra: Orientation (Base -> Sides), NO Adjacency (trivial)
            # Since Tetra has no opposites, we only do base->sides
            possible_subtasks = ["orientation_sides"]

        elif ptype == PolyhedronType.PRISM:
            # Prism: Opposite (Top/Bottom), Adjacency (Side neighbors), Orientation (Base -> Sides)
            possible_subtasks = ["opposite", "adjacency", "orientation_sides"]

        sub_task = random.choice(possible_subtasks)

        # --- Implementation of Sub-tasks ---

        if sub_task == "opposite":
            # Only for Cube and Prism
            valid_targets = [f for f in faces if f in self.topo.opposites[ptype]]
            target = random.choice(valid_targets)
            opp = self.topo.opposites[ptype][target]
            return {
                "type": "reasoning_opposite",
                "question": f"If the face with symbol '{face_map[target]}' is the Bottom, which symbol is on the Top?",
                "answer": face_map[opp],
                "meta": {"target": target, "opposite": opp},
            }

        elif sub_task == "orientation_right":
            # Cube only: Given Front and Top, find Right
            # We need a lookup table for standard orientation
            # Standard dice layout logic:
            # If F, T known -> R is fixed.
            # Let's define a few standard triplets (Front, Top, Right)
            # F=Front, B=Back, L=Left, R=Right, U=Up/Top, D=Down/Bottom
            # Valid Triplets (Front, Top, Right):
            # (F, U, R), (R, U, B), (B, U, L), (L, U, F)
            # (F, D, L), (L, D, B), (B, D, R), (R, D, F)
            # ... and rotations around other axes.

            # Simplest: just use (F, U, R) and its rotations
            triplets = [
                ("F", "U", "R"),
                ("F", "R", "D"),
                ("F", "D", "L"),
                ("F", "L", "U"),
                ("B", "U", "L"),
                ("B", "L", "D"),
                ("B", "D", "R"),
                ("B", "R", "U"),
                ("U", "B", "R"),
                ("U", "R", "F"),
                ("U", "F", "L"),
                ("U", "L", "B"),
                ("D", "F", "R"),
                ("D", "R", "B"),
                ("D", "B", "L"),
                ("D", "L", "F"),
                ("L", "U", "F"),
                ("L", "F", "D"),
                ("L", "D", "B"),
                ("L", "B", "U"),
                ("R", "U", "B"),
                ("R", "B", "D"),
                ("R", "D", "F"),
                ("R", "F", "U"),
            ]
            front, top, right = random.choice(triplets)
            return {
                "type": "reasoning_orientation_right",
                "question": f"If symbol '{face_map[front]}' is Front and '{face_map[top]}' is Top, which symbol is on the Right?",
                "answer": face_map[right],
                "meta": {"front": front, "top": top, "right": right},
            }

        elif sub_task == "orientation_sides":
            # For Tetra and Prism
            # Given a base, list all side faces
            target = random.choice(faces)  # Base

            # For Tetra: All other 3 are sides
            # For Prism: If Base is Side (2,3,4), Sides are Top(1), Bottom(5), and other Side?
            # Usually "Base" implies Top/Bottom for Prism, but let's be general:
            # "Sides" are all adjacent faces.

            neighbors = self.topo.adjacency[ptype][target]
            neighbor_syms = sorted([face_map[n] for n in neighbors])

            q_str = f"If symbol '{face_map[target]}' is the Base, what are the symbols on the other faces (the sides)?"

            return {
                "type": "reasoning_side_identification",
                "question": q_str,
                "answer": ", ".join(neighbor_syms),
                "meta": {"base": target, "sides": neighbors},
            }

        elif sub_task == "adjacency":
            # For Cube and Prism
            target = random.choice(faces)
            neighbors = self.topo.adjacency[ptype][target]
            neighbor_syms = sorted([face_map[n] for n in neighbors])

            return {
                "type": "reasoning_adjacency",
                "question": f"Which symbols are directly adjacent to '{face_map[target]}' in the folded shape?",
                "answer": ", ".join(neighbor_syms),
                "meta": {"target": target},
            }

        return {"type": "error"}

    def generate_dataset(self, count_per_level: int = 100) -> List[Dict]:
        samples = []

        for diff in [1, 2, 3]:
            print(f"Generating Difficulty {diff} ({count_per_level} samples)...")

            count = 0
            while count < count_per_level:
                # Simple sequential ID for now, will re-ID later
                s = self._generate_sample(len(samples) + 1, diff)
                if s:
                    samples.append(s)
                    count += 1

        # Re-ID
        for i, s in enumerate(samples):
            s["id"] = f"3d_folding_{i+1:03d}"

        return samples

    def _extract_ascii_lines(self, sample: Dict) -> List[str]:
        """Extract ASCII lines for rendering"""
        net = sample.get("ascii_net", [])
        if isinstance(net, str):
            return net.split("\n")
        return net

    def _render_images(self, dataset: List[Dict], out_dir: str):
        """Render ASCII art images"""
        try:
            sys.path.insert(
                0,
                os.path.join(
                    os.path.dirname(
                        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    ),
                    "utils",
                ),
            )
            from render_utils import ASCIIImageRenderer

            images_dir = os.path.join(out_dir, "images")
            os.makedirs(images_dir, exist_ok=True)
            renderer = ASCIIImageRenderer()

            for i, sample in enumerate(dataset):
                lines = self._extract_ascii_lines(sample)
                img = renderer.render_lines(lines)
                img.save(os.path.join(images_dir, f"{sample['id']}.png"))
                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")
            print(f"✓ All images saved to: {images_dir}")
        except Exception as e:
            print(f"Warning: Failed to render images: {e}")

    def save_dataset(self, dataset: List[Dict], out_dir: str = None):
        if out_dir is None:
            # Save to data/3d_folding
            base_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            out_dir = os.path.join(base_dir, "data", "3d_folding")

        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "3d_folding_dataset.json")

        with open(out_path, "w") as f:
            json.dump(dataset, f, indent=2)
        print(f"Saved {len(dataset)} samples to {out_path}")

        # Render images
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)


if __name__ == "__main__":
    gen = ThreeDFoldingGenerator()
    ds = gen.generate_dataset(100)  # 100 per level -> 300 total
    gen.save_dataset(ds)
