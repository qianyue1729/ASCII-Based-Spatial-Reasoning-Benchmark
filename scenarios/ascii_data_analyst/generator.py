#!/usr/bin/env python3
"""
ASCII Data Analyst Dataset Generator (Enhanced)

Features:
- Diverse Data Patterns: Linear, Sine, Step, U-Shape, Random Walk
- Diverse Axis Labels: Months, Days, Quarters, Years
- Diverse Rendering: Bar (different fills), Line (connected logic)
- Sampler: Ensures Uniformity and Independence via feature hashing
"""

import json
import os
import sys
import random
import math
import string
from typing import Dict, List, Tuple, Optional, Set
import hashlib

# ==============================================================================
# CONFIG & CONSTANTS
# ==============================================================================

LABEL_SETS = {
    "months": [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ],
    "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "quarters": ["Q1", "Q2", "Q3", "Q4"],
    "years": [str(y) for y in range(2018, 2026)],
    "weeks": ["W1", "W2", "W3", "W4", "W5", "W6"],
}

CHART_TYPES = ["bar", "line", "scatter"]
TREND_TYPES = ["linear", "sine", "step", "u_shape", "random", "mixed"]


class Sampler:
    def __init__(self):
        self.seen_hashes: Set[str] = set()
        # Grid: key = (chart_type, trend_type, label_set_name), val = count
        self.grid_counts: Dict[Tuple[str, str, str], int] = {}

        # Pre-populate grid keys
        for c in CHART_TYPES:
            for t in TREND_TYPES:
                for l in LABEL_SETS.keys():
                    self.grid_counts[(c, t, l)] = 0

    def register(self, meta: Dict) -> bool:
        """
        Register a sample based on its features.
        """
        # Signature logic (same as before)
        features = [
            meta.get("chart_type"),
            meta.get("trend_type"),
            meta.get("label_set_name"),
            meta.get("peak_month"),
            str(meta.get("anomaly_index")),
            str(meta.get("x_scrambled")),
        ]
        vals = list(meta.get("values", {}).values())
        if vals:
            norm_vals = [round(v / (max(vals) + 1) * 10) for v in vals]
            features.append(str(norm_vals))

        sig = "|".join(str(f) for f in features)
        h = hashlib.md5(sig.encode()).hexdigest()

        if h in self.seen_hashes:
            return False

        self.seen_hashes.add(h)

        # Update Grid Count
        key = (meta["chart_type"], meta["trend_type"], meta["label_set_name"])
        self.grid_counts[key] = self.grid_counts.get(key, 0) + 1
        return True

    def get_suggested_config(self) -> Dict:
        """Suggest a configuration (Type, Trend, LabelSet) to balance the dataset"""
        # Find the minimum count in the grid
        min_count = min(self.grid_counts.values())

        # Find all candidates with this minimum count
        candidates = [k for k, v in self.grid_counts.items() if v == min_count]

        # Pick one randomly
        choice = random.choice(candidates)

        return {
            "chart_type": choice[0],
            "trend_type": choice[1],
            "label_set_name": choice[2],
        }


class AsciiChartGenerator:
    def __init__(self):
        self.sampler = Sampler()

    # ==========================================================================
    # DATA GENERATION
    # ==========================================================================

    def _gen_data(
        self, config: Dict, difficulty: int
    ) -> Tuple[List[str], Dict[str, int], Dict]:
        # Select Labels based on config suggestion if available, else random
        label_set_name = config.get("label_set_name")
        if not label_set_name:
            label_set_name = random.choice(list(LABEL_SETS.keys()))

        all_labels = LABEL_SETS[label_set_name]

        # Determine length (8 to 16)
        length = random.randint(8, 16)

        # Generate Labels (cyclic if needed)
        x_labels = []
        start_idx = random.randint(0, len(all_labels) - 1)
        for i in range(length):
            x_labels.append(all_labels[(start_idx + i) % len(all_labels)])

        # Ensure labels are unique if we want map logic to work easily?
        # For "years", they are unique. For "months", cyclic is fine.
        # To support values_map, we need unique keys.
        # If cyclic (Jan, Feb... Jan), we need to distinguish.
        # Let's append index suffix if duplicate: "Jan" -> "Jan " or use index in map.
        # Actually, let's just use list of tuples for values?
        # Or simplify: force unique labels by appending suffix if needed.

        unique_labels = []
        seen_lbls = {}
        for lbl in x_labels:
            if lbl not in seen_lbls:
                seen_lbls[lbl] = 1
                unique_labels.append(lbl)
            else:
                # If repeat, maybe skip? Or append suffix?
                # Appending suffix makes length variable.
                # Let's just stick to label sets that are long enough OR loop with suffix.
                # Actually, simplest fix for cyclic is:
                suffix = "'" * seen_lbls[lbl]
                unique_labels.append(f"{lbl}{suffix}")
                seen_lbls[lbl] += 1
        x_labels = unique_labels

        trend = config.get("trend_type", "linear")
        vals = []

        # Base parameters
        base = random.randint(20, 80)
        scale = random.randint(5, 30)

        # Add 'mixed' trend internally if 'random' is chosen
        if trend == "random" and random.random() < 0.3:
            # Mixed linear + sine
            trend = "mixed"

        for i in range(length):
            v = 0
            if trend == "linear":
                direction = 1 if random.random() > 0.5 else -1
                v = base + i * scale * direction + random.randint(-5, 5)
            elif trend == "sine":
                v = base + int(math.sin(i * 0.8) * scale) + random.randint(-3, 3)
            elif trend == "step":
                # Force equal values for step
                v = base + (i // 3) * scale  # wider steps
            elif trend == "u_shape":
                center = length // 2
                v = base + abs(i - center) * scale + random.randint(-3, 3)
            elif trend == "mixed":
                # Linear + Sine
                v = base + i * (scale // 2) + int(math.sin(i) * scale)
            else:  # random walk-ish
                if i == 0:
                    v = base
                else:
                    # Chance to stay same (create plateau)
                    if random.random() < 0.2:
                        v = vals[-1]
                    else:
                        v = vals[-1] + random.randint(-scale, scale)

            vals.append(max(1, int(v)))  # Ensure positive

        # Difficulty 2+: Add Anomaly
        anomaly_idx = None
        if difficulty >= 2 and random.random() < 0.8:
            anomaly_idx = random.randint(0, length - 1)
            vals[anomaly_idx] = int(vals[anomaly_idx] * random.choice([0.2, 2.5]))
            vals[anomaly_idx] = max(1, vals[anomaly_idx])

        # Difficulty 3: Scramble X-Axis
        x_order_in_chart = x_labels.copy()
        is_scrambled = False
        if difficulty >= 3 and random.random() < 0.5:
            random.shuffle(x_order_in_chart)
            is_scrambled = True

        values_map = {l: v for l, v in zip(x_labels, vals)}

        meta = {
            "trend_type": trend,
            "label_set_name": label_set_name,
            "x_labels": x_labels,  # Logical order
            "x_order_in_chart": x_order_in_chart,  # Visual order
            "anomaly_index": anomaly_idx,
            "x_scrambled": is_scrambled,
            "values": values_map,
        }
        return x_labels, values_map, meta

    # ==========================================================================
    # RENDERING
    # ==========================================================================

    def _get_ticks(self, values: Dict[str, int], difficulty: int) -> List[int]:
        vals = list(values.values())
        mx, mn = max(vals), min(vals)

        if difficulty >= 3 and random.random() < 0.3:
            # Log scale-ish
            return [1, 10, 100, 1000]

        # Linear scale
        steps = random.randint(8, 12)  # Increased height

        # Determine base first
        # For diff 1, base is 0. For diff 2+, base can be close to min
        # But we need 'step' to determine exact base.
        # Chicken and egg?
        # Solution: Estimate step roughly first, or set base = 0 for rng calculation

        raw_base = 0
        if difficulty >= 2:
            raw_base = max(0, mn - (mx - mn) // steps) if mx != mn else max(0, mn - 10)

        # Calculate step based on raw range
        rng = mx - raw_base
        if rng == 0:
            rng = 10
        step = max(1, math.ceil(rng / (steps - 1)))

        # Now refine base to be a multiple of step or nice number?
        # Or just use the raw logic:
        base = max(0, mn - step) if difficulty >= 2 else 0

        # Re-calculate step if base changed significantly?
        # Let's stick to simple: rng should cover from base to max
        rng = mx - base
        step = max(1, math.ceil(rng / (steps - 1)))

        ticks = []
        curr = base
        for _ in range(steps + 5):  # Generate enough ticks to cover
            ticks.append(curr)
            curr += step
            if curr >= mx:  # Stop once we cover or exceed max
                # ensure at least one tick above max if possible or equal
                break

        # Ensure last tick >= mx
        if ticks and ticks[-1] < mx:
            ticks.append(ticks[-1] + step)

        return sorted(list(set(ticks)))

    def _render(
        self, chart_type: str, values: Dict[str, int], meta: Dict, difficulty: int
    ) -> List[str]:
        x_order = meta["x_order_in_chart"]
        ticks = self._get_ticks(values, difficulty)
        lines = []

        # Determine column width based on longest tick label
        tick_w = max(len(str(t)) for t in ticks)

        # Determine cell width based on longest x-label
        max_lbl_len = max(len(l) for l in x_order)
        cell_w = max(3, max_lbl_len)  # at least 3 chars

        # Rendering Loop (Top to Bottom)
        for t in reversed(ticks):
            prefix = f"{t:>{tick_w}} |"
            row_chars = []

            for lbl in x_order:
                val = values[lbl]

                if chart_type == "bar":
                    # Bar: fill if val >= tick
                    # Variation: different fill chars
                    fill = (
                        "#" if difficulty == 1 else random.choice(["#", "|", "X", "/"])
                    )
                    char = (
                        fill * (cell_w - 1) if val >= t else " " * (cell_w - 1)
                    )  # Fill width
                    # Center char in cell
                    # Actually bar looks better if it fills width
                    char = f"{char:^{cell_w}}"
                elif chart_type == "scatter":
                    # Scatter: just points
                    closest_tick = min(ticks, key=lambda x: abs(x - val))
                    # Use different markers
                    marker = random.choice(["o", "x", "+", "*"])
                    c = marker if closest_tick == t else " "
                    char = f"{c:^{cell_w}}"
                else:
                    # Line: try to connect?
                    # For ASCII, just points is standard "line chart" representation usually
                    # But let's use '*' for now
                    closest_tick = min(ticks, key=lambda x: abs(x - val))
                    c = "*" if closest_tick == t else " "
                    # Optional: add vertical line '|' if val is much higher? No, that's bar.
                    char = f"{c:^{cell_w}}"

                row_chars.append(char)

            lines.append(f"{prefix} {' '.join(row_chars)}")

        # Axis
        axis_len = len(lines[-1]) - len(prefix)
        lines.append(" " * tick_w + " +" + "-" * axis_len)

        # Labels
        # prefix len is tick_w + 2 (" |")
        # chart starts at prefix + 1 space = tick_w + 3
        lbl_row = " " * (tick_w + 3)
        for lbl in x_order:
            lbl_row += f"{lbl:^{cell_w}} "
        lines.append(lbl_row)

        meta["y_ticks"] = ticks
        return lines

    # ==========================================================================
    # QUESTIONS
    # ==========================================================================

    def _gen_questions(self, meta: Dict, difficulty: int) -> List[Dict]:
        qs = []
        vals = meta["values"]
        ticks = meta.get("y_ticks", [])

        def get_visual_val(v, ticks, chart_type):
            if not ticks:
                return v
            if chart_type == "bar":
                # Bar visual height is based on threshold t <= v
                # Find the highest tick t such that v >= t
                valid_ticks = [t for t in ticks if v >= t]
                if not valid_ticks:
                    return -float("inf")
                return max(valid_ticks)
            else:
                # Line/Scatter visual height is closest tick
                return min(ticks, key=lambda t: abs(t - v))

        # 1. Peak Value (Visual)
        # Map each label to its visual value (tick)
        visual_vals = {
            k: get_visual_val(v, ticks, meta["chart_type"]) for k, v in vals.items()
        }
        max_visual = max(visual_vals.values())
        peak_lbls = [k for k, v in visual_vals.items() if v == max_visual]

        # Sort by x-axis order if possible, else alphabetical
        # Using x_order_in_chart makes sense for visual scan
        if "x_order_in_chart" in meta:
            peak_lbls.sort(
                key=lambda x: (
                    meta["x_order_in_chart"].index(x)
                    if x in meta["x_order_in_chart"]
                    else 999
                )
            )
        else:
            peak_lbls.sort()

        peak_ans = ", ".join(peak_lbls)

        qs.append(
            {
                "type": "peak_label",
                "question": "Which label(s) on the x-axis correspond to the highest value? (If multiple, separate by comma)",
                "answer": peak_ans,
            }
        )

        # 2. Min Value (Variation)
        if random.random() < 0.5:
            min_visual = min(visual_vals.values())
            min_lbls = [k for k, v in visual_vals.items() if v == min_visual]

            if "x_order_in_chart" in meta:
                min_lbls.sort(
                    key=lambda x: (
                        meta["x_order_in_chart"].index(x)
                        if x in meta["x_order_in_chart"]
                        else 999
                    )
                )
            else:
                min_lbls.sort()

            min_ans = ", ".join(min_lbls)

            qs.append(
                {
                    "type": "min_label",
                    "question": "Which label(s) correspond to the lowest value? (If multiple, separate by comma)",
                    "answer": min_ans,
                }
            )

        # 3. Anomaly
        if meta["anomaly_index"] is not None:
            anom_lbl = meta["x_labels"][meta["anomaly_index"]]
            qs.append(
                {
                    "type": "anomaly",
                    "question": "Identify the outlier label that deviates significantly from the trend.",
                    "answer": anom_lbl,
                }
            )

        # 4. Trend Description (Multiple Choice)
        # We generate this for all difficulties if possible, but harder ones might be ambiguous
        # Let's stick to difficulty <= 2 or where trend is clear
        if meta["trend_type"] in ["linear", "sine", "step", "u_shape", "random"]:

            # Map internal type to readable description
            type_map = {
                "linear": "Linear (Monotonic Increase/Decrease)",
                "sine": "Cyclical / Sine Wave",
                "step": "Step-wise / Plateau",
                "u_shape": "U-Shape / Parabolic",
                "random": "Random / No clear trend",
                "mixed": "Complex / Mixed",
            }

            correct_type = meta["trend_type"]
            correct_desc = type_map.get(correct_type, correct_type)

            # Select distractors
            distractors = [
                t for t in type_map.keys() if t != correct_type and t != "mixed"
            ]
            # If correct is 'mixed', we might skip it or handle carefully.
            # Let's just pick 3 random distractors
            selected_distractors = random.sample(distractors, 3)

            options = [correct_desc] + [type_map[d] for d in selected_distractors]
            random.shuffle(options)

            # Build Question String
            q_text = "Which of the following best describes the overall trend shown in the chart?\n"
            letters = string.ascii_uppercase[:4]  # A, B, C, D
            correct_letter = ""

            for letter, opt in zip(letters, options):
                q_text += f"({letter}) {opt}\n"
                if opt == correct_desc:
                    correct_letter = letter

            qs.append(
                {"type": "trend", "question": q_text.strip(), "answer": correct_letter}
            )

        # 5. Value Retrieval (Simple)
        target_lbl = random.choice(meta["x_order_in_chart"])
        qs.append(
            {
                "type": "retrieve",
                "question": f"What is the approximate value for {target_lbl}?",
                "answer": str(vals[target_lbl]),
            }
        )

        return qs

    # ==========================================================================
    # MAIN LOOP
    # ==========================================================================

    def generate_dataset(self, count=300) -> List[Dict]:
        samples = []
        per_diff = count // 3

        for diff in [1, 2, 3]:
            c = 0
            attempts = 0
            while c < per_diff and attempts < per_diff * 50:
                attempts += 1

                # Get balanced config
                cfg = self.sampler.get_suggested_config()

                # Generate Data
                x_labels, values, meta = self._gen_data(cfg, diff)
                meta["chart_type"] = cfg["chart_type"]

                # Deduplicate
                meta["peak_month"] = max(values, key=values.get)  # Add for hash
                if not self.sampler.register(meta):
                    continue

                # Render
                ascii_art = self._render(cfg["chart_type"], values, meta, diff)

                # Questions
                qs = self._gen_questions(meta, diff)

                sample = {
                    "id": f"ascii_data_d{diff}_{c}",
                    "difficulty": diff,
                    "chart_type": cfg["chart_type"],
                    "chart": ascii_art,
                    "meta": meta,
                    "questions": qs,
                }
                samples.append(sample)
                c += 1

            print(f"Difficulty {diff}: Generated {c} samples (Attempts: {attempts})")

        return samples

    def _extract_ascii_lines(self, sample):
        chart = sample.get("chart", [])
        if isinstance(chart, str):
            return chart.split("\n")
        return chart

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

    def save(self, data, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Saved to {path}")
        print("\n=== Rendering ASCII images ===")
        out_dir = os.path.dirname(path)
        self._render_images(data, out_dir)


if __name__ == "__main__":
    gen = AsciiChartGenerator()
    ds = gen.generate_dataset(300)
    base_dir = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    output_path = os.path.join(
        base_dir, "data", "ascii_data_analyst", "ascii_data_analyst_dataset.json"
    )
    gen.save(ds, output_path)
