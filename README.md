# ASCII-Based Spatial Reasoning Benchmark

A comprehensive benchmark suite of 9 ASCII-based reasoning datasets designed to evaluate language models' spatial and logical reasoning capabilities without relying on vision encoders.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 Overview

This benchmark collection consists of **2,700 carefully curated samples** across 9 diverse reasoning tasks, each with 3 difficulty levels. All problems are represented using pure ASCII/Unicode characters, making them ideal for:

- Testing spatial reasoning in text-only language models
- Evaluating multimodal models with rendered ASCII images
- Studying cross-modal reasoning capabilities
- Benchmarking logical and physical intuition

**Key Features:**
- ✅ 2,700 JSON samples with detailed metadata
- ✅ 2,700 PNG images (pure ASCII art, no text)
- ✅ 3 difficulty levels per dataset (easy → hard)
- ✅ Diverse problem types covering multiple reasoning domains
- ✅ Automatic image generation with monospace fonts
- ✅ Reproducible generation with configurable parameters

## 📊 Datasets

| Dataset | Description | Reasoning Type | Samples |
|---------|-------------|----------------|---------|
| **3D Folding** | Can this 2D net fold into the given 3D shape? | Spatial | 300 |
| **ASCII Balance** | Is this block tower stable? Which block is critical? | Physics | 300 |
| **ASCII Circuit** | What's the output of this logic circuit? | Logical | 300 |
| **ASCII Data Analyst** | What's the trend/peak in this chart? | Analytical | 300 |
| **ASCII Jigsaw** | Which piece fits the missing spot? | Visual | 300 |
| **ASCII Mechanism** | How do these gears rotate? | Mechanical | 300 |
| **ASCII Ray Tracing** | Can the light ray reach the target? | Geometric | 300 |
| **Maze Pathfinding** | Is there a path from S to E? | Spatial | 300 |
| **Tetris Logic** | Where will this block land? | Physics | 300 |

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ASCII-copy.git
cd ASCII-copy

# Install dependencies
pip install -r requirements.txt

# Optional: Add your custom monospace font to fonts/ directory
# (CascadiaMono.ttf recommended)
```

### Generate Datasets

```bash
# Generate all datasets (JSON + PNG images)
python generate.py all

# Generate specific dataset
python generate.py tetris_logic

# Interactive mode
python generate.py
```

### View Datasets

```bash
# Interactive viewer
python view.py

# View specific dataset
python view.py maze_pathfinding
```

**Viewer Controls:** `[z]` Previous | `[c]` Next | `[x]` Reload | `[q]` Quit

## 📁 Project Structure

```
ASCII-copy/
├── config.py                  # Global configuration
├── generate.py                # Unified generator (JSON + images)
├── view.py                    # Interactive dataset viewer
├── README.md                  # This file
├── requirements.txt           # Python dependencies
├── utils/                     # Shared utilities
│   ├── utils.py              # Sampler for diversity
│   ├── render_utils.py       # Image rendering
│   └── render_ascii_only.py  # Standalone renderer
├── fonts/                     # Monospace fonts (user-provided)
│   └── CascadiaMono.ttf      # Recommended font
├── data/                      # Generated datasets
│   ├── 3d_folding/
│   │   ├── 3d_folding_dataset.json
│   │   └── images/           # 300 PNG images
│   └── ... (9 datasets)
└── scenarios/                 # Dataset generators
    ├── 3d_folding/
    │   ├── generator.py
    │   ├── view_dataset.py
    │   └── *_templates.py    # Manual templates
    └── ... (9 datasets)
```

## 🎯 Dataset Details

### 1. 3D Folding
Tests spatial reasoning by determining if a 2D net can fold into a specific 3D shape.

**Example:**
```
   +--+
   |  |
+--+--+--+
|  |  |  |
+--+--+--+
   |  |
   +--+

Question: Can this net fold into a tetrahedron?
Answer: yes
```

### 2. ASCII Balance
Tests physics understanding with block stability and critical block identification.

**Example:**
```
Level 3:     CCCC
Level 2:   BBBBBB
Level 1: AAAAAAAA
Ground: ----------

Question: Is block B a critical block?
Answer: true
```

### 3. ASCII Circuit
Tests logical reasoning with digital circuit evaluation.

**Example:**
```
[A]---AND---+
            |---OR---[OUT]
[B]---NOT---+

Question: If A=1 and B=0, what is OUT?
Answer: 1
```

### 4. ASCII Data Analyst
Tests chart interpretation and analytical reasoning.

**Example:**
```
100 | # # # # # # # #
 80 | # # # # # # # #
 60 | # # # # # # # #
 40 | # # # # # # # #
    +-----------------
     Jan Feb Mar Apr

Question: Which month has the highest value?
Answer: Jan, Feb, Mar, Apr
```

### 5. ASCII Jigsaw
Tests visual pattern matching with missing puzzle pieces.

**Example:**
```
+-------+
|88*    |
|88*    |
+-------+

Options: (A) 88  (B) **  (C) ##  (D) 00
Answer: A
```

### 6. ASCII Mechanism
Tests mechanical reasoning with gear systems.

**Example:**
```
  ***    ***
 *   *  *   *
*  A  ><  B  *
 *   *  *   *
  ***    ***

Question: If gear A rotates CW, does gear B rotate CW or CCW?
Answer: CCW
```

### 7. ASCII Ray Tracing
Tests geometric reasoning with light rays and mirrors.

**Example:**
```
S . . . /
. . . / .
. . / . .
. / . . T

Question: Can the ray reach target T?
Answer: yes
```

### 8. Maze Pathfinding
Tests pathfinding and spatial navigation.

**Example:**
```
###########
#S.......##
#.#####.###
#.....#...E
###########

Question: Is there a path from S to E?
Answer: yes
```

### 9. Tetris Logic
Tests spatial reasoning and physics simulation.

**Example:**
```
Piece: ##
       ##

Well:
 9 | . . . . . . . . . . |
 8 | . . . . . . . . . . |
 ...
 0 | . . . # # # . . . . |
   +---------------------+
     0 1 2 3 4 5 6 7 8 9

Question: Block drops from column 3. At which row will it rest?
Answer: 1
```

## 📋 Data Format

All datasets follow a unified JSON structure:

```json
{
  "id": "dataset_name_001",
  "difficulty": 1,
  "ascii_field": ["line1", "line2", ...],
  "questions": [{
    "type": "question_type",
    "question": "Question text",
    "answer": "Answer",
    "meta": {
      "additional_metadata": "..."
    }
  }],
  "meta": {
    "sample_metadata": "..."
  }
}
```

**Image files** are stored in `data/<dataset_name>/images/<sample_id>.png` and contain only the ASCII art (no questions/answers), suitable for vision models.

## 🛠️ Advanced Usage

### Custom Dataset Generation

Each dataset generator is modular and can be customized:

```python
from scenarios.tetris_logic.generator import TetrisLogicGenerator

gen = TetrisLogicGenerator()
dataset = gen.generate_dataset(per_difficulty=50)  # 150 samples total
gen.save_dataset(dataset)
```

### Programmatic Access

```python
import json

# Load dataset
with open('data/tetris_logic/tetris_logic_dataset.json') as f:
    data = json.load(f)

# Access sample
sample = data[0]
print(f"Difficulty: {sample['difficulty']}")
print(f"Question: {sample['questions'][0]['question']}")
print(f"Answer: {sample['questions'][0]['answer']}")

# Load corresponding image
from PIL import Image
img = Image.open(f"data/tetris_logic/images/{sample['id']}.png")
```

### Regenerate Images Only

If you only need to regenerate images without re-running generators:

```bash
python utils/render_ascii_only.py
```

## 🎨 Image Rendering

Images are automatically generated using the **CascadiaMono** monospace font with full Unicode support.

**Font Setup:**
1. Download [Cascadia Code](https://github.com/microsoft/cascadia-code/releases)
2. Place `CascadiaMono.ttf` in the `fonts/` directory
3. Images will be rendered with perfect character alignment

**Rendering specifications:**
- Font: CascadiaMono.ttf (16px)
- Character-by-character rendering for perfect alignment
- White background, black text
- Automatic padding

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Data directories
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

# Font directory
FONTS_DIR = os.path.join(PROJECT_ROOT, "fonts")

# Dataset parameters
DATASET_CONFIG = {
    "tetris_logic": {
        "name": "俄罗斯方块",
        "num_samples": 300,
        "difficulties": [1, 2, 3]
    },
    # ...
}
```

## 🧪 Dataset Quality

Each dataset ensures:

- **Diversity**: Using feature-based sampling to avoid duplicates
- **Balance**: Equal distribution across difficulty levels
- **Uniqueness**: Structural deduplication via feature hashing
- **Validity**: All samples are solvable and verified

**Diversity mechanism:**
- `Sampler` class tracks feature distributions
- Ensures no over-representation of specific patterns
- Maximum 5-10 samples per feature combination

## 📊 Statistics

```
Total Samples:  2,700
Total Images:   2,700
Datasets:       9
Per Dataset:    300 samples (100 per difficulty)
Difficulties:   3 levels (1=easy, 2=medium, 3=hard)
```

## 🔧 Development

### Adding a New Dataset

1. Create directory: `scenarios/new_dataset/`
2. Implement `generator.py`:
   ```python
   from utils import Sampler
   from render_utils import ASCIIImageRenderer
   
   class NewDatasetGenerator:
       def __init__(self):
           self.sampler = Sampler()
       
       def _extract_ascii_lines(self, sample):
           return sample.get("ascii_field", [])
       
       def _render_images(self, dataset, out_dir):
           # Standard rendering code
           ...
       
       def save_dataset(self, dataset, out_dir=None):
           # Save JSON
           ...
           # Render images
           self._render_images(dataset, out_dir)
   ```

3. Implement `view_dataset.py` with unified controls
4. Add to `config.py`:
   ```python
   DATASETS.append("new_dataset")
   DATASET_CONFIG["new_dataset"] = {...}
   ```

### Running Tests

```bash
# Test single dataset generation
python generate.py <dataset_name>

# Verify output
python view.py <dataset_name>
```

## 📦 Dependencies

```
Pillow>=10.0.0      # Image rendering
```

Install with:
```bash
pip install -r requirements.txt
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📚 Citation

If you use this benchmark in your research, please cite:

```bibtex
@misc{ascii-reasoning-benchmark,
  title={ASCII-Based Spatial Reasoning Benchmark: A Comprehensive Evaluation Suite for Language Models},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/ASCII-copy},
  note={A collection of 2,700 ASCII-based reasoning problems across 9 diverse tasks}
}
```

## 🙏 Acknowledgments

- **CascadiaMono Font** - Microsoft (excellent Unicode support)
- **Pillow** - Python Imaging Library for rendering
- **Community Contributors** - Template designs and problem ideas

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. Areas for contribution:

- New dataset types
- Additional difficulty levels
- Improved rendering algorithms
- Bug fixes and optimizations
- Documentation improvements

## 📞 Contact

For questions, issues, or collaboration:
- Open an issue on GitHub
- Email: your.email@example.com

## 🔄 Version History

### v1.0.0 (2025-12-03)
- Initial release
- 9 datasets with 300 samples each
- Automatic image generation
- Unified viewer and generator tools
- Complete documentation

---

**Star ⭐ this repo if you find it useful!**

Made with ❤️ for the AI research community.
