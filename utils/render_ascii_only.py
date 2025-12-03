#!/usr/bin/env python3
"""
Render ONLY the ASCII art portion of datasets to images
No questions, no answers, no metadata - just the pure ASCII graphics
"""
import json
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PROJECT_ROOT, DATA_DIR, FONTS_DIR


class PureASCIIRenderer:
    """Render only the ASCII art without any text"""

    def __init__(self, font_size: int = 16):
        self.font_size = font_size

        # Try to find a monospace font with good Unicode support
        self.font = None

        font_paths = [
            # Project fonts directory (uploaded fonts) - PRIORITY
            os.path.join(FONTS_DIR, "CascadiaMono.ttf"),
            os.path.join(FONTS_DIR, "CascadiaCode.ttf"),
            os.path.join(FONTS_DIR, "Arial Unicode.ttf"),
            # System fonts (fallback)
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeMono.ttf",
            "/System/Library/Fonts/Courier.dfont",
            "C:\\Windows\\Fonts\\consola.ttf",
        ]

        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.font = ImageFont.truetype(font_path, font_size)
                    print(f"Using font: {font_path}")
                    break
                except:
                    continue

        if self.font is None:
            # Try to create a larger default font for better visibility
            try:
                # PIL's default font is tiny and may not support Unicode well
                self.font = ImageFont.load_default()
                print(
                    "Warning: Using default font (may not display all Unicode characters)"
                )
            except:
                self.font = ImageFont.load_default()

        # Measure character size
        self._measure_char_size()

    def _measure_char_size(self):
        """Measure actual character dimensions"""
        temp_img = Image.new("RGB", (200, 200), color="white")
        draw = ImageDraw.Draw(temp_img)

        bbox = draw.textbbox((0, 0), "M", font=self.font)
        self.char_width = bbox[2] - bbox[0]
        self.char_height = bbox[3] - bbox[1]

        bbox_line = draw.textbbox((0, 0), "M\nM", font=self.font)
        line_height = bbox_line[3] - bbox_line[1]
        self.line_spacing = line_height - self.char_height

        print(
            f"Character size: width={self.char_width}px, height={self.char_height}px, line_spacing={self.line_spacing}px"
        )

    def extract_ascii_art(self, sample: Dict, dataset_type: str) -> List[str]:
        """
        Extract ONLY the ASCII art lines from a sample
        Returns list of strings to render
        """
        if dataset_type == "3d_folding":
            net = sample.get("ascii_net", [])
            if isinstance(net, str):
                return net.split("\n")
            return net

        elif dataset_type == "ascii_balance":
            return sample.get("tower_ascii", [])

        elif dataset_type == "ascii_circuit":
            return sample.get("flowchart", [])

        elif dataset_type == "ascii_data_analyst":
            # Field is 'chart', not 'chart_ascii'
            chart = sample.get("chart", [])
            if isinstance(chart, str):
                return chart.split("\n")
            return chart

        elif dataset_type == "ascii_jigsaw":
            # Extract only the ASCII art part, skip the text description
            lines = []
            if "questions" in sample and sample["questions"]:
                question_text = sample["questions"][0].get("question", "")
                all_lines = question_text.split("\n")

                # Find where the ASCII art starts (after the text description)
                # ASCII art starts with the border line '+-'
                in_ascii = False
                for line in all_lines:
                    if line.strip().startswith("+-") or line.strip().startswith("|"):
                        in_ascii = True

                    if in_ascii:
                        lines.append(line)

                    # Stop if we hit "Options:" text
                    if "Options:" in line and not line.strip().startswith("|"):
                        # Skip this line but continue to get the actual options
                        continue

            return lines

        elif dataset_type == "ascii_mechanism":
            # Field is 'mechanism_ascii', not 'ascii_art'
            mech = sample.get("mechanism_ascii", [])
            if isinstance(mech, str):
                return mech.split("\n")
            return mech

        elif dataset_type == "ascii_ray_tracing":
            # Field is 'grid', not 'scene_ascii'
            grid = sample.get("grid", [])
            if isinstance(grid, list) and len(grid) > 0:
                # Grid is a 2D array, need to convert to ASCII
                lines = []
                for row in grid:
                    if isinstance(row, list):
                        lines.append("".join(str(cell) for cell in row))
                    else:
                        lines.append(str(row))
                return lines
            return []

        elif dataset_type == "maze_pathfinding":
            maze = sample.get("ascii_maze", sample.get("maze_ascii", ""))
            if isinstance(maze, str):
                return maze.split("\n")
            return maze

        elif dataset_type == "tetris_logic":
            lines = []

            # Add piece
            piece = sample.get("piece_ascii", [])
            if isinstance(piece, list):
                for line in piece:
                    lines.append(line)

            # Add rotated piece if exists
            if "rotated_piece_ascii" in sample and sample["rotated_piece_ascii"]:
                lines.append("")
                lines.append("(Rotated)")
                rotated = sample["rotated_piece_ascii"]
                if isinstance(rotated, list):
                    for line in rotated:
                        lines.append(line)

            lines.append("")

            # Add well
            well = sample.get("well_ascii", [])
            if isinstance(well, list):
                for line in well:
                    lines.append(line)

            return lines

        return []

    def render_ascii_lines(self, lines: List[str], padding: int = 20) -> Image.Image:
        """
        Render ASCII lines to image with proper character spacing
        """
        if not lines:
            return Image.new("RGB", (100, 100), color="white")

        # Calculate image size
        max_line_length = max(len(line) for line in lines) if lines else 0
        num_lines = len(lines)

        fixed_line_height = self.char_height + 4

        img_width = max_line_length * self.char_width + 2 * padding
        img_height = num_lines * fixed_line_height + 2 * padding

        # Create image
        img = Image.new("RGB", (img_width, img_height), color="white")
        draw = ImageDraw.Draw(img)

        # Draw text character by character for perfect alignment
        y = padding
        for line in lines:
            x = padding
            for char in line:
                if char != " " and char.strip():
                    draw.text((x, y), char, fill="black", font=self.font)
                x += self.char_width
            y += fixed_line_height

        return img

    def render_sample(self, sample: Dict, dataset_type: str) -> Image.Image:
        """Render a single sample's ASCII art only"""
        lines = self.extract_ascii_art(sample, dataset_type)
        return self.render_ascii_lines(lines)


def process_dataset(dataset_name: str):
    """
    Process one dataset and render ASCII-only images
    """
    print(f"\n{'='*60}")
    print(f"Processing: {dataset_name}")
    print(f"{'='*60}")

    # Load dataset
    json_path = os.path.join(DATA_DIR, dataset_name, f"{dataset_name}_dataset.json")

    if not os.path.exists(json_path):
        print(f"Dataset not found: {json_path}")
        return False

    with open(json_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    print(f"Loaded {len(dataset)} samples")

    # Create output directory
    output_dir = os.path.join(DATA_DIR, dataset_name, "images")
    os.makedirs(output_dir, exist_ok=True)

    # Initialize renderer
    renderer = PureASCIIRenderer()

    # Render each sample
    success_count = 0
    for i, sample in enumerate(dataset):
        sample_id = sample.get("id", f"{dataset_name}_{i+1:03d}")

        try:
            # Render ASCII art only
            img = renderer.render_sample(sample, dataset_name)

            # Save image
            img_filename = f"{sample_id}.png"
            img_path = os.path.join(output_dir, img_filename)
            img.save(img_path)

            success_count += 1

            if (i + 1) % 50 == 0:
                print(f"  Processed: {i + 1}/{len(dataset)}")

        except Exception as e:
            print(f"  Error processing {sample_id}: {e}")
            continue

    print(f"✓ Successfully rendered {success_count}/{len(dataset)} images")
    print(f"  Output directory: {output_dir}")

    return True


def main():
    """Main function"""
    from config import DATASETS

    datasets = DATASETS

    print("=" * 60)
    print("Pure ASCII Art Renderer")
    print("Renders ONLY the ASCII graphics (no questions/answers)")
    print("=" * 60)

    success_datasets = []
    failed_datasets = []

    for dataset_name in datasets:
        if process_dataset(dataset_name):
            success_datasets.append(dataset_name)
        else:
            failed_datasets.append(dataset_name)

    # Summary
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Successfully processed: {len(success_datasets)}/{len(datasets)}")
    if failed_datasets:
        print(f"Failed: {', '.join(failed_datasets)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
