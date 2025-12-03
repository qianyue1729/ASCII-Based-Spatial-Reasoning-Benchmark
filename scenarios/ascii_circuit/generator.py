#!/usr/bin/env python3
"""
ASCII Circuit/Flowchart Generator (Manual Template Driven)

This generator loads ASCII templates from 'manual_templates.py' and fills them
with random values and logic execution questions.
"""

import json
import os
import sys
import random
import textwrap
from typing import List, Dict, Optional, Any, Set

# Add path to find manual_templates
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from manual_templates import TEMPLATES
except ImportError:
    print("Error: Could not import manual_templates.py")
    TEMPLATES = []


class ManualTemplateGenerator:
    def __init__(self):
        self.seen_configs: Set[str] = set()

    def _get_vars(self):
        return random.choice(["x", "y", "z", "a", "b", "val", "cnt", "res"])

    def _get_op(self):
        v = random.randint(1, 9)
        return random.choice([f"+={v}", f"-={v}", f"*={v}", f"={v}"])

    def _register_config(self, config_str: str) -> bool:
        if config_str in self.seen_configs:
            return False
        self.seen_configs.add(config_str)
        return True

    def _render_ascii(self, formatted_str: str) -> List[str]:
        """
        Helper to process ASCII art string:
        1. Dedent (remove common indentation)
        2. Split by lines
        3. Remove empty first/last lines caused by r\"\"\" syntax
        """
        dedented = textwrap.dedent(formatted_str)
        lines = dedented.split("\n")

        # Remove empty first line
        if lines and not lines[0].strip():
            lines.pop(0)

        # Remove empty last line
        if lines and not lines[-1].strip():
            lines.pop(-1)

        return lines

    # =================================================
    # LOGIC HANDLERS (Mapped by 'logic_type' in template)
    # =================================================

    def _logic_diamond(self, tmpl):
        """Standard 2-way branch logic"""
        var = self._get_vars()
        val = random.randint(5, 20)
        op1 = f"{var}{self._get_op()}"
        op2 = f"{var}{self._get_op()}"

        config = f"diamond:{var}:{val}:{op1}:{op2}"
        if not self._register_config(config):
            return None

        # Render ASCII
        try:
            formatted = tmpl["template"].format(var=var, val=val, op1=op1, op2=op2)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Diamond): Missing key {e}")
            return None

        # Generate Question
        inp = random.randint(0, 25)
        res = inp
        # Logic: If > val then op1 else op2
        # Note: The template assumes Left=Yes (>val), Right=No (<=val)
        if inp > val:
            op = op1
        else:
            op = op2

        v = int(op.split("=")[1])
        if "+=" in op:
            res += v
        elif "-=" in op:
            res -= v
        elif "*=" in op:
            res *= v
        elif "=" in op:
            res = v

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "eval",
                    "question": f"If {var}={inp}, what is final {var}?",
                    "answer": str(res),
                }
            ],
            "meta": {"type": "diamond", "template_id": str(hash(tmpl["template"]))},
        }

    def _logic_bypass(self, tmpl):
        """If True -> Op, else Bypass"""
        var = self._get_vars()
        val = random.randint(5, 20)
        op = f"{var}{self._get_op()}"

        config = f"bypass:{var}:{val}:{op}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, val=val, op=op)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Bypass): Missing key {e}")
            return None

        inp = random.randint(0, 25)
        res = inp
        # Logic: If > val then op else nothing
        if inp > val:
            v = int(op.split("=")[1])
            if "+=" in op:
                res += v
            elif "-=" in op:
                res -= v
            elif "*=" in op:
                res *= v
            elif "=" in op:
                res = v

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "eval",
                    "question": f"If {var}={inp}, what is final {var}?",
                    "answer": str(res),
                }
            ],
            "meta": {"type": "bypass"},
        }

    def _logic_cascade(self, tmpl):
        """Linear Ops"""
        var = self._get_vars()
        op1 = f"{var}{self._get_op()}"
        op2 = f"{var}{self._get_op()}"

        config = f"cascade:{var}:{op1}:{op2}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(op1=op1, op2=op2)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Cascade): Missing key {e}")
            return None

        inp = random.randint(0, 10)
        res = inp
        for op in [op1, op2]:
            v = int(op.split("=")[1])
            if "+=" in op:
                res += v
            elif "-=" in op:
                res -= v
            elif "*=" in op:
                res *= v
            elif "=" in op:
                res = v

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "eval",
                    "question": f"If {var}={inp}, what is final {var}?",
                    "answer": str(res),
                }
            ],
            "meta": {"type": "cascade"},
        }

    def _logic_double_decision(self, tmpl):
        """Two checks mapping to 3 outcomes"""
        var = self._get_vars()
        v1 = random.randint(5, 10)
        v2 = random.randint(11, 20)

        config = f"double:{var}:{v1}:{v2}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, val1=v1, val2=v2)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            return None

        inp = random.randint(0, 25)
        if inp <= v1:
            ans = "EndA"
        elif inp <= v2:
            ans = "EndB"
        else:
            ans = "EndC"

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "path",
                    "question": f"If {var}={inp}, which End?",
                    "answer": ans,
                }
            ],
            "meta": {"type": "double_decision"},
        }

    def _logic_switch(self, tmpl):
        """3-way switch (Check1 -> Check2 -> Else)"""
        var = self._get_vars()
        val1 = random.randint(5, 10)
        val2 = random.randint(15, 20)

        config = f"switch:{var}:{val1}:{val2}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, val1=val1, val2=val2)
            ascii_art = self._render_ascii(formatted)
        except KeyError:
            return None

        inp = random.randint(0, 30)
        # Logic: <val1 -> Case1; <val2 -> Case2; Else -> Case3
        if inp < val1:
            ans = "Case1"
        elif inp < val2:
            ans = "Case2"
        else:
            ans = "Case3"

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "path",
                    "question": f"If {var}={inp}, which Case?",
                    "answer": ans,
                }
            ],
            "meta": {"type": "switch"},
        }

    def _logic_loop_while(self, tmpl):
        """Standard While Loop counting up"""
        var = "i"
        limit = random.randint(2, 5)

        config = f"while:{limit}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, limit=limit)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Loop While): Missing key {e}")
            return None

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "loop",
                    "question": f"Final value of {var}?",
                    "answer": str(limit),
                }
            ],
            "meta": {"type": "loop_while"},
        }

    def _logic_loop_dowhile(self, tmpl):
        """Do-While Loop"""
        var = "x"
        start = random.randint(1, 3)
        limit = start + random.randint(2, 4)

        config = f"dowhile:{start}:{limit}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, start=start, limit=limit)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (DoWhile): Missing key {e}")
            return None

        # Logic: starts at 'start', increments, then checks < limit.
        # Same result as standard loop: it runs until x == limit.
        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "loop",
                    "question": f"Final value of {var}?",
                    "answer": str(limit),
                }
            ],
            "meta": {"type": "loop_dowhile"},
        }

    def _logic_loop_count(self, tmpl):
        """Countdown Loop"""
        var = "cnt"
        start = random.randint(3, 6)

        config = f"count:{start}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, start=start)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Count): Missing key {e}")
            return None

        # Runs 'start' times
        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "loop",
                    "question": f"How many times does the loop run?",
                    "answer": str(start),
                }
            ],
            "meta": {"type": "loop_count"},
        }

    def _logic_always_while(self, tmpl):
        """Infinite While Loop"""
        var = "i"
        limit = random.randint(5, 9)

        config = f"always_while:{limit}"
        if not self._register_config(config):
            return None

        try:
            formatted = tmpl["template"].format(var=var, limit=limit)
            ascii_art = self._render_ascii(formatted)
        except KeyError as e:
            print(f"Template Error (Always While): Missing key {e}")
            return None

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "termination",
                    "question": "Does this program terminate?",
                    "answer": "No",
                },
                {
                    "type": "eval",
                    "question": f"Final value of {var}?",
                    "answer": "Infinity",
                },
            ],
            "meta": {"type": "always_while"},
        }

    def _logic_error(self, tmpl):
        """Handle explicitly invalid templates"""
        # Just render the template as is (with random vars if needed)
        var = self._get_vars()
        val = random.randint(5, 20)
        op_dummy = f"{var}{self._get_op()}"

        # We might need placeholders even for invalid ones
        try:
            # Provide ALL potential keys that any template might use
            formatted = tmpl["template"].format(
                var=var,
                val=val,
                op=op_dummy,  # generic op
                op1=f"{var}+=1",
                op2=f"{var}*=2",  # branch ops
                val1=10,
                val2=20,  # multi-val
                width=5,  # alignment
            )
            ascii_art = self._render_ascii(formatted)
        except KeyError:
            # Fallback: if template uses a key we missed (unlikely now)
            ascii_art = self._render_ascii(tmpl["template"])

        # Question is about validity
        reason = tmpl.get("error_reason", "Structural Error")

        return {
            "difficulty": tmpl["difficulty"],
            "flowchart": ascii_art,
            "questions": [
                {
                    "type": "validity",
                    "question": "Is this flowchart valid?",
                    "answer": "No",
                },
                {
                    "type": "validity",
                    "question": "Why is this flowchart invalid?",
                    "answer": reason,
                },
            ],
            "meta": {"type": "error", "reason": reason},
        }

    # =================================================
    # DISPATCHER
    # =================================================

    def generate_sample(self, template):
        ltype = template.get("logic_type", "")
        if ltype == "diamond":
            return self._logic_diamond(template)
        elif ltype == "bypass":
            return self._logic_bypass(template)
        elif ltype == "cascade":
            return self._logic_cascade(template)
        elif ltype == "double_decision":
            return self._logic_double_decision(template)
        elif ltype == "switch":
            return self._logic_switch(template)
        elif ltype == "loop_while":
            return self._logic_loop_while(template)
        elif ltype == "loop_dowhile":
            return self._logic_loop_dowhile(template)
        elif ltype == "loop_count":
            return self._logic_loop_count(template)
        elif ltype == "always_while":
            return self._logic_always_while(template)
        elif ltype == "error":
            return self._logic_error(template)
        else:
            print(f"Unknown logic_type: {ltype}")
            return None

    def generate_dataset(self, target_count=300):
        samples = []

        # Group templates by difficulty
        by_diff = {1: [], 2: [], 3: []}
        for t in TEMPLATES:
            d = t.get("difficulty", 1)
            if d in by_diff:
                by_diff[d].append(t)

        # Generate for each difficulty
        # We want roughly target_count total, so target_count/3 per difficulty
        per_diff_target = target_count // 3

        for diff in [1, 2, 3]:
            tmpls = by_diff[diff]
            if not tmpls:
                continue

            # Quota per template
            # We'll iterate through templates cyclically until we hit the target for this difficulty
            # This ensures even distribution even if quota division isn't perfect

            generated_count = 0
            template_idx = 0

            # Limit total attempts to avoid infinite loops if all templates fail
            total_attempts = 0
            max_attempts = per_diff_target * 5

            while generated_count < per_diff_target and total_attempts < max_attempts:
                tmpl = tmpls[template_idx % len(tmpls)]
                template_idx += 1

                # Try to generate one sample from this template
                # (We don't loop here, we loop in the outer 'while' to cycle through templates)
                s = self.generate_sample(tmpl)
                total_attempts += 1

                if s:
                    s["id"] = f"ascii_circuit_d{diff}_{generated_count}"
                    samples.append(s)
                    generated_count += 1

        return samples

    def _extract_ascii_lines(self, sample):
        """Extract ASCII lines for rendering"""
        return sample.get("flowchart", [])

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

    def save_dataset(self, dataset, out_dir=None):
        if not out_dir:
            base_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )
            out_dir = os.path.join(base_dir, "data", "ascii_circuit")
        os.makedirs(out_dir, exist_ok=True)
        with open(
            os.path.join(out_dir, "ascii_circuit_dataset.json"), "w", encoding="utf-8"
        ) as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(dataset)} samples.")
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)

        # Render images
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)


if __name__ == "__main__":
    gen = ManualTemplateGenerator()
    ds = gen.generate_dataset(300)  # Set exact target to 300
    gen.save_dataset(ds)
