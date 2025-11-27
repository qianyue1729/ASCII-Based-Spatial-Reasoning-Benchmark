#!/usr/bin/env python3
"""
ASCII Data Analyst Dataset Generator

Scenario 3: ASCII Data Analyst (bar + line charts)

Difficulties:
  1. linear scale, normal time order
  2. non-zero baseline / compressed scale
  3. non-linear or misleading axes (e.g., scrambled x order)

Chart types:
  - bar
  - line (discrete points)

Generates 300 samples: per_difficulty=100.
"""

import json
import os
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class ChartConfig:
    num_months: int = 5


MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class AsciiChartGenerator:
    def __init__(self, cfg: ChartConfig = ChartConfig()) -> None:
        self.cfg = cfg

    # ---------- value generation helpers ----------

    def _gen_trend_values(self, difficulty: int) -> Tuple[List[str], Dict[str, int], Dict]:
        """Generate month labels and numeric values with a clear trend.

        Returns (months, values_map, meta_extra).
        """
        n = self.cfg.num_months
        months = MONTH_NAMES[:n]

        # base trend: increasing or decreasing
        direction = random.choice(["up", "down"])
        base = random.randint(10, 30)
        step = random.randint(5, 20)

        vals: List[int] = []
        for i in range(n):
            if direction == "up":
                vals.append(base + i * step)
            else:
                vals.append(base + (n - 1 - i) * step)

        # difficulty 2: add one anomaly (outlier)
        anomaly_idx = None
        if difficulty >= 2:
            anomaly_idx = random.randrange(n)
            # spike or drop
            if random.random() < 0.5:
                vals[anomaly_idx] += random.randint(step * 2, step * 4)
            else:
                vals[anomaly_idx] = max(1, vals[anomaly_idx] - random.randint(step * 2, step * 4))

        # difficulty 3: may scramble x order
        if difficulty >= 3:
            order = months.copy()
            random.shuffle(order)
            x_order_in_chart = order
        else:
            x_order_in_chart = months.copy()

        values_map = {m: v for m, v in zip(months, vals)}
        meta = {
            "trend_direction": direction,
            "anomaly_month": months[anomaly_idx] if anomaly_idx is not None else None,
            "x_labels": months,
            "x_order_in_chart": x_order_in_chart,
        }
        return months, values_map, meta

    # ---------- ASCII rendering ----------

    def _linear_ticks(self, values: Dict[str, int], difficulty: int) -> List[int]:
        all_vals = list(values.values())
        vmin, vmax = min(all_vals), max(all_vals)
        if difficulty == 1:
            base = 0
        else:
            base = max(0, vmin - (vmax - vmin) // 3)
        top = vmax
        steps = 5
        if top == base:
            return [top]
        step = max(1, (top - base) // (steps - 1))
        ticks = [base + i * step for i in range(steps)]
        return sorted(set(ticks))

    def _nonlinear_ticks(self, values: Dict[str, int]) -> List[int]:
        # simple log-like ticks
        return [1, 10, 100, 1000]

    def _render_bar_chart(self, months: List[str], values: Dict[str, int], difficulty: int, meta: Dict) -> Tuple[List[str], Dict]:
        if difficulty < 3:
            ticks = self._linear_ticks(values, difficulty)
            scale_type = "linear"
        else:
            ticks = self._nonlinear_ticks(values)
            scale_type = "nonlinear"

        x_order = meta["x_order_in_chart"]
        # build each row from top tick to bottom
        lines: List[str] = []
        for t in reversed(ticks):
            label = f"{t:4d} |"
            row_cells: List[str] = []
            for m in x_order:
                v = values[m]
                if scale_type == "linear":
                    ch = "*" if v >= t else " "
                else:
                    ch = "*" if v >= t else " "
                row_cells.append(ch)
            line = label + " " + " ".join(row_cells)
            lines.append(line.rstrip())

        # x-axis
        axis = "      +" + "-" * (2 * len(x_order) - 1)
        labels_line = "      "
        for m in x_order:
            labels_line += f" {m}"
        lines.append(axis)
        lines.append(labels_line.rstrip())

        meta_out = dict(meta)
        meta_out.update({
            "y_ticks": ticks,
            "y_scale_type": scale_type,
            "chart_type": "bar",
        })
        return lines, meta_out

    def _render_line_chart(self, months: List[str], values: Dict[str, int], difficulty: int, meta: Dict) -> Tuple[List[str], Dict]:
        if difficulty < 3:
            ticks = self._linear_ticks(values, difficulty)
            scale_type = "linear"
        else:
            ticks = self._nonlinear_ticks(values)
            scale_type = "nonlinear"

        x_order = meta["x_order_in_chart"]
        # map values to closest tick index
        def closest_tick_index(v: int) -> int:
            best_i, best_d = 0, float("inf")
            for i, t in enumerate(ticks):
                d = abs(v - t)
                if d < best_d:
                    best_d = d
                    best_i = i
            return best_i

        value_row_index: Dict[str, int] = {}
        for m in months:
            value_row_index[m] = closest_tick_index(values[m])

        lines: List[str] = []
        # rows from top tick to bottom
        for row_i, t in reversed(list(enumerate(ticks))):
            label = f"{t:4d} |"
            row_cells: List[str] = []
            for m in x_order:
                if value_row_index[m] == row_i:
                    ch = "*"
                else:
                    ch = " "
                row_cells.append(ch)
            line = label + " " + " ".join(row_cells)
            lines.append(line.rstrip())

        axis = "      +" + "-" * (2 * len(x_order) - 1)
        labels_line = "      "
        for m in x_order:
            labels_line += f" {m}"
        lines.append(axis)
        lines.append(labels_line.rstrip())

        meta_out = dict(meta)
        meta_out.update({
            "y_ticks": ticks,
            "y_scale_type": scale_type,
            "chart_type": "line",
        })
        return lines, meta_out

    # ---------- question generation ----------

    def _peak_month(self, values: Dict[str, int]) -> str:
        return max(values.items(), key=lambda kv: kv[1])[0]

    def _min_month(self, values: Dict[str, int]) -> str:
        return min(values.items(), key=lambda kv: kv[1])[0]

    def _extrapolate_next(self, values: Dict[str, int], months: List[str]) -> int:
        # simple linear extrapolation based on first and last
        x0, x1 = 0, len(months) - 1
        y0, y1 = values[months[0]], values[months[-1]]
        if x1 == x0:
            return y1
        slope = (y1 - y0) / (x1 - x0)
        y_next = y1 + slope
        return int(round(y_next))

    def _build_questions(self, difficulty: int, chart_type: str, months: List[str], values: Dict[str, int], meta: Dict) -> List[Dict]:
        qs: List[Dict] = []

        # Q1: peak month
        peak = self._peak_month(values)
        q1 = {
            "type": "peak_month",
            "question": "According to the chart, in which month does the value reach its maximum?",
            "answer": peak,
        }
        qs.append(q1)

        # Q2: anomaly (if exists)
        if meta.get("anomaly_month") is not None:
            q2 = {
                "type": "anomaly_month",
                "question": "Looking at the pattern in the chart, which month is most likely an outlier that does not follow the overall trend?",
                "answer": meta["anomaly_month"],
            }
            qs.append(q2)

        # Q3: extrapolation (harder, mainly difficulty>=2)
        if difficulty >= 2:
            next_val = self._extrapolate_next(values, months)
            q3 = {
                "type": "next_value",
                "question": "Based on the trend shown in the chart, what would be a reasonable estimate for the value in the next month after the last one on the x-axis? Answer with an integer.",
                "answer": next_val,
            }
            qs.append(q3)

        return qs

    # ---------- dataset generation ----------

    def generate_single_sample(self, sample_id: int, difficulty: int) -> Dict:
        months, values, meta_base = self._gen_trend_values(difficulty)
        chart_type = random.choice(["bar", "line"])

        if chart_type == "bar":
            lines, meta = self._render_bar_chart(months, values, difficulty, meta_base)
        else:
            lines, meta = self._render_line_chart(months, values, difficulty, meta_base)

        questions = self._build_questions(difficulty, chart_type, months, values, meta)

        return {
            "id": f"ascii_data_{sample_id:03d}",
            "difficulty": difficulty,
            "chart_type": chart_type,
            "chart": lines,
            "axis": {
                "x_labels": meta["x_labels"],
                "x_order_in_chart": meta["x_order_in_chart"],
                "y_ticks": meta["y_ticks"],
                "y_scale_type": meta["y_scale_type"],
            },
            "values": values,
            "meta": meta,
            "questions": questions,
        }

    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        ds: List[Dict] = []
        sid = 1
        for d in [1, 2, 3]:
            for _ in range(per_difficulty):
                ds.append(self.generate_single_sample(sid, d))
                sid += 1
        return ds

    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/ascii_data_analyst") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_data_analyst_dataset.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)

        print(f"Dataset saved to {path}")
        print(f"Total samples: {len(dataset)}")

        diff_counts: Dict[int, int] = {}
        type_counts: Dict[str, int] = {}
        for s in dataset:
            d = s["difficulty"]
            diff_counts[d] = diff_counts.get(d, 0) + 1
            t = s["chart_type"]
            type_counts[t] = type_counts.get(t, 0) + 1

        print("\n=== Difficulty distribution ===")
        for d, c in sorted(diff_counts.items()):
            print(f"  {d}: {c}")
        print("=== Chart type distribution ===")
        for t, c in type_counts.items():
            print(f"  {t}: {c}")

        return path


if __name__ == "__main__":
    gen = AsciiChartGenerator()

    # preview one sample per difficulty
    for d in [1, 2, 3]:
        sample = gen.generate_single_sample(sample_id=d, difficulty=d)
        print(f"=== Difficulty {d} sample ({sample['chart_type']}) ===")
        print("\n".join(sample["chart"]))
        for q in sample["questions"]:
            print("Q:", q["question"])
            print("A:", q["answer"])
            print()

    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
