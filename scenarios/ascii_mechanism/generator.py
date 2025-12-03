#!/usr/bin/env python3
"""
ASCII Mechanism Data Generator (Template-Driven)

Scenario 8: ASCII Mechanism (mechanical transmission & causal chains)

Features:
- Template-driven generation for high-quality ASCII art.
- Logical simulation of gear systems (Direction, Jamming, Ratios).
- Sampler integration for diversity and uniformity.
"""

import json
import os
import sys
import random
import re
import textwrap
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set, Any
from enum import Enum

# Add utils to path
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "utils",
    ),
)
from utils import Sampler

# Import manual templates from same directory
import manual_templates


class RotationDirection(Enum):
    CW = "clockwise"
    CCW = "counterclockwise"
    JAMMED = "jammed"
    NONE = "none"


class ASCIIMechanismGenerator:
    def __init__(self):
        self.sampler = Sampler()
        # Initialize Grid Balancer
        # Dimensions: Difficulty, Template Type, Question Type
        self.sampler.init_grid_balancer(["difficulty", "tmpl_type", "q_type"])

        self.templates = manual_templates.TEMPLATES

        # Gear names pool (Single characters to preserve ASCII layout)
        self.gear_names_pool = [
            "A",
            "B",
            "C",
            "D",
            "E",
            "F",
            "G",
            "H",
            "M",
            "P",
            "X",
            "Y",
            "Z",
            "L",
            "R",
            "S",
            "T",
            "U",
            "V",
            "W",
            "J",
            "K",
        ]

    def _extract_features(self, sample: Dict) -> Dict[str, Any]:
        # Unique signature for deduplication
        # Combination of: Template Index, Gear Names Mapping, Drive Dir
        meta = sample["meta"]

        # Construct a unique hash string
        # "tmpl_idx|g1=A,g2=B|drive=CW|q=jam"
        # Sort var_map to ensure consistent string representation
        sorted_map = sorted(meta["var_map"].items())
        sig_parts = [
            f"tmpl_{meta['template_idx']}",
            f"map_{sorted_map}",
            f"drive_{meta['drive_gear']}_{meta['drive_dir']}",
            f"q_{sample['questions'][0]['type']}",
        ]
        sig = "|".join(sig_parts)

        return {
            "difficulty": sample["difficulty"],
            "tmpl_type": meta["template_type"],
            "q_type": sample["questions"][0]["type"],
            "sig": hash(sig),
        }

    def _simulate_system(
        self,
        gears: List[str],
        connections: List[Tuple],
        drive_gear: str,
        drive_dir: RotationDirection,
    ) -> Dict[str, RotationDirection]:

        results = {g: RotationDirection.NONE for g in gears}
        if drive_gear not in results:
            return results

        results[drive_gear] = drive_dir
        q = [drive_gear]
        jammed = False

        # Build adjacency list for faster lookup
        adj = {g: [] for g in gears}
        for n1, n2, ctype in connections:
            # Ensure n1 and n2 are in our gears list (template consistency)
            if n1 in adj:
                adj[n1].append((n2, ctype))
            if n2 in adj:
                adj[n2].append((n1, ctype))

        while q:
            curr = q.pop(0)
            curr_rot = results[curr]
            if curr_rot == RotationDirection.JAMMED:
                continue

            for neighbor, ctype in adj[curr]:
                expected = RotationDirection.NONE

                # Determine expected rotation based on connection type
                if ctype in ["mesh", "cross_belt", "worm"]:
                    # Reverses direction (Simplified Worm logic)
                    expected = (
                        RotationDirection.CCW
                        if curr_rot == RotationDirection.CW
                        else RotationDirection.CW
                    )
                elif ctype in ["belt", "shaft"]:
                    # Same direction
                    expected = curr_rot

                # Propagate or Check Conflict
                if results[neighbor] == RotationDirection.NONE:
                    results[neighbor] = expected
                    q.append(neighbor)
                elif results[neighbor] != expected:
                    # Conflict detected!
                    jammed = True
                    break
            if jammed:
                break

        if jammed:
            return {g: RotationDirection.JAMMED for g in gears}

        return results

    def _generate_from_template(self, template_idx: int, tmpl: Dict) -> Optional[Dict]:
        # 1. Assign Names to Variables
        # Current templates have Literal IDs (A, B, C) in the ASCII and 'gears' list as ['a', 'b'...]
        # We need to map 'a' -> 'A' (current literal) -> 'X' (new random name)

        var_keys = tmpl["gears"]  # ["a", "b"]
        if len(var_keys) > len(self.gear_names_pool):
            return None

        # Choose new names for this sample
        selected_names = random.sample(self.gear_names_pool, len(var_keys))
        var_map = dict(zip(var_keys, selected_names))  # {'a': 'X', 'b': 'Y'}

        # 2. Fill/Replace ASCII
        # The template is raw string with literals A, B, C... (assuming 'a' maps to 'A')
        ascii_art = tmpl["template"]

        # We need to perform substitution on the ASCII string.
        # Since literals are single chars A, B, C..., we must be careful not to swap A->B then B->A incorrectly.
        # And we must ensure we don't replace structural chars (though unlikely if we stick to A-Z).

        # Create a translation map
        # Current Literal in ASCII is implied to be key.upper()
        # e.g. key='a' -> literal='A'

        # However, if we simply use str.replace, order matters.
        # Better: Identify all gear positions? No, too hard.
        # Safe approach: Replace A->§0, B->§1, then §0->X, §1->Y

        # Map from Current Literal (e.g. 'A') to New Name (e.g. 'X')
        replacements = {}
        for k, new_name in var_map.items():
            current_literal = k.upper()
            replacements[current_literal] = new_name

        # Apply replacement safely
        # First pass: Literal -> Temp
        temp_ascii = ascii_art
        temp_map = {}
        for i, (literal, target) in enumerate(replacements.items()):
            token = f"§{i}§"
            temp_map[token] = target
            # Only replace if it looks like a gear label?
            # " * A * " -> " * §0§ * "
            # Since our layout is fixed " * X * ", we can replace " X " or just "X"
            # But be careful not to replace "A" in other text? There is no other text in ASCII art.
            temp_ascii = temp_ascii.replace(literal, token)

        # Second pass: Temp -> Target
        for token, target in temp_map.items():
            temp_ascii = temp_ascii.replace(token, target)

        # Use strip('\n') to preserve horizontal indentation of the first/last lines
        # textwrap.dedent is still useful if the docstring itself was indented in the python file
        ascii_art = textwrap.dedent(temp_ascii).strip("\n")

        # 3. Build Logic Graph
        # Map connection node names
        connections = []
        for n1, n2, ctype in tmpl["connections"]:
            connections.append((var_map[n1], var_map[n2], ctype))

        all_gears = list(var_map.values())

        # 4. Simulation Setup
        drive_gear = var_map[var_keys[0]]  # Default to first gear as driver
        drive_dir = random.choice([RotationDirection.CW, RotationDirection.CCW])

        results = self._simulate_system(all_gears, connections, drive_gear, drive_dir)

        is_jammed = any(r == RotationDirection.JAMMED for r in results.values())

        # 5. Generate Question
        questions = []

        # Strategy: Pick a question type based on what happened
        possible_q_types = []

        # If template is specifically "jam" type, prioritize jam question
        if tmpl.get("type") == "jam":
            possible_q_types.append("jam")
        elif is_jammed:
            possible_q_types.append("jam")
        else:
            # If not jammed, we can ask direction, relation, ratio
            possible_q_types.append("direction")
            if len(all_gears) >= 2:
                possible_q_types.append("relation")  # Same/Opposite
            if "ratios" in tmpl:
                possible_q_types.append("ratio")

        if not possible_q_types:
            return None

        q_type = random.choice(possible_q_types)

        if q_type == "jam":
            q_text = (
                f"If gear {drive_gear} rotates {drive_dir.value}, will the system jam?"
            )
            ans = "yes" if is_jammed else "no"
            questions.append({"type": "jam", "question": q_text, "answer": ans})

        elif q_type == "direction":
            # Pick a target gear (not driver)
            targets = [g for g in all_gears if g != drive_gear]
            if not targets:
                return None
            target = random.choice(targets)

            intro = "Legend: '><' and 'v/^' indicate meshed gears (reverses direction). '==' indicates belt connection (same direction).\n"
            q_text = f"{intro}If gear {drive_gear} rotates {drive_dir.value}, in which direction does gear {target} rotate?"
            ans = results[target].value
            questions.append({"type": "direction", "question": q_text, "answer": ans})

        elif q_type == "relation":
            g1, g2 = random.sample(all_gears, 2)
            intro = "Legend: '><' and 'v/^' indicate meshed gears (reverses direction). '==' indicates belt connection (same direction).\n"
            q_text = f"{intro}If gear {drive_gear} rotates {drive_dir.value}, do gears {g1} and {g2} rotate in the 'same' or 'opposite' direction?"

            r1 = results[g1]
            r2 = results[g2]
            ans = "same" if r1 == r2 else "opposite"
            questions.append({"type": "relation", "question": q_text, "answer": ans})

        elif q_type == "ratio":
            # Find two gears with ratios
            ratios = tmpl["ratios"]  # {"g1": 20, "g2": 10}

            # Pick two keys from ratios
            if len(ratios) < 2:
                return None
            k1, k2 = random.sample(list(ratios.keys()), 2)
            n1, n2 = var_map[k1], var_map[k2]
            t1, t2 = ratios[k1], ratios[k2]

            # Calculate: turns of n2 for 1 turn of n1
            # Ratio = t1 / t2
            ans_val = t1 / t2
            if ans_val.is_integer():
                ans_str = str(int(ans_val))
            else:
                ans_str = f"{ans_val:.1f}"

            q_text = f"Gear {n1} has {t1} teeth and gear {n2} has {t2} teeth. If {n1} makes 1 full rotation, how many rotations does {n2} make?"
            questions.append({"type": "ratio", "question": q_text, "answer": ans_str})

        return {
            "id": "temp",
            "difficulty": tmpl["difficulty"],
            "mechanism_ascii": ascii_art.split("\n"),
            "questions": questions,
            "meta": {
                "template_idx": template_idx,
                "template_type": tmpl["type"],
                "var_map": var_map,
                "drive_gear": drive_gear,
                "drive_dir": drive_dir.value,
                "is_jammed": is_jammed,
            },
        }

    def generate_dataset(self, count: int = 300) -> List[Dict]:
        samples = []

        # Group templates by difficulty
        tmpls_by_diff = {1: [], 2: [], 3: []}
        for i, t in enumerate(self.templates):
            tmpls_by_diff[t["difficulty"]].append((i, t))

        # Target distribution: 100 per difficulty
        targets = {1: count // 3, 2: count // 3, 3: count - 2 * (count // 3)}

        for diff, n_target in targets.items():
            available = tmpls_by_diff[diff]
            if not available:
                continue

            created = 0
            attempts = 0
            # We loop until we have enough, picking random templates
            # Sampler handles the distribution balance
            while created < n_target and attempts < n_target * 20:
                attempts += 1

                # Simple random choice
                idx, tmpl = random.choice(available)

                sample = self._generate_from_template(idx, tmpl)
                if not sample:
                    continue

                # Sampler register
                if self.sampler.register(sample, self._extract_features):
                    samples.append(sample)
                    created += 1

        # Post-process IDs
        for i, s in enumerate(samples):
            s["id"] = f"ascii_mech_{i+1:03d}"

        return samples

    def _extract_ascii_lines(self, sample):
        mech = sample.get("mechanism_ascii", [])
        if isinstance(mech, str):
            return mech.split("\n")
        return mech

    def _render_images(self, dataset, out_dir):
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
                img = renderer.render_lines(self._extract_ascii_lines(sample))
                img.save(os.path.join(images_dir, f"{sample['id']}.png"))
                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")
            print(f"✓ All images saved to: {images_dir}")
        except Exception as e:
            print(f"Warning: Failed to render images: {e}")

    def save_dataset(self, dataset: List[Dict], out_dir: Optional[str] = None):
        if not out_dir:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            out_dir = os.path.join(base_dir, "data", "ascii_mechanism")

        os.makedirs(out_dir, exist_ok=True)
        with open(
            os.path.join(out_dir, "ascii_mechanism_dataset.json"), "w", encoding="utf-8"
        ) as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(dataset)} samples.")
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)


if __name__ == "__main__":
    gen = ASCIIMechanismGenerator()
    ds = gen.generate_dataset(300)
    gen.save_dataset(ds)
