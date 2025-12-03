# ASCII Reasoning Dataset Collection

A comprehensive collection of ASCII-based reasoning datasets for evaluating language models' spatial and logical reasoning capabilities.

## Quick Start

### View Datasets

```bash
# Interactive mode - select dataset from menu
python view.py

# View specific dataset directly
python view.py tetris_logic

# Or by number
python view.py 1
```

### Generate Datasets

```bash
# Interactive mode - select dataset from menu
python generate.py

# Generate specific dataset
python generate.py tetris_logic

# Generate all datasets
python generate.py all
```

## Project Structure

```
ASCII-copy/
├── config.py                # Global configuration
├── view.py                  # Unified dataset viewer
├── generate.py              # Unified dataset generator
├── render_ascii_to_images.py  # Convert ASCII to images
├── data/                    # Generated datasets (text)
│   ├── 3d_folding/
│   ├── ascii_balance/
│   ├── ascii_circuit/
│   ├── ascii_data_analyst/
│   ├── ascii_jigsaw/
│   ├── ascii_mechanism/
│   ├── ascii_ray_tracing/
│   ├── maze_pathfinding/
│   └── tetris_logic/
├── data-enhanced/           # Image-rendered datasets
│   └── [same structure as data/]
└── scenarios/               # Dataset generators and viewers
    ├── 3d_folding/
    │   ├── generator.py
    │   ├── view_dataset.py
    │   ├── prism_templates.py
    │   └── tetrahedron_templates.py
    ├── ascii_balance/
    ├── ascii_circuit/
    ├── ascii_data_analyst/
    ├── ascii_jigsaw/
    ├── ascii_mechanism/
    ├── ascii_ray_tracing/
    ├── maze_pathfinding/
    └── tetris_logic/
```

## Available Datasets

| Dataset | Description | Samples | Difficulties |
|---------|-------------|---------|--------------|
| **3d_folding** | 3D net folding problems | 300 | 1-3 |
| **ascii_balance** | Balance/scale reasoning | 300 | 1-3 |
| **ascii_circuit** | Logic circuit problems | 300 | 1-3 |
| **ascii_data_analyst** | Chart interpretation | 300 | 1-3 |
| **ascii_jigsaw** | Puzzle piece matching | 300 | 1-3 |
| **ascii_mechanism** | Gear rotation logic | 300 | 1-3 |
| **ascii_ray_tracing** | Light ray tracing | 300 | 1-3 |
| **maze_pathfinding** | Maze navigation | 300 | 1-3 |
| **tetris_logic** | Tetris block prediction | 300 | 1-3 |

## Dataset Format

Each dataset follows a unified JSON structure:

```json
{
  "id": "dataset_name_001",
  "difficulty": 1,
  "ascii_art": ["...", "..."],
  "questions": [{
    "type": "question_type",
    "question": "Question text",
    "answer": "Answer",
    "meta": {
      // Additional metadata
    }
  }],
  "meta": {
    // Sample-level metadata
  }
}
```

## Viewer Controls

All dataset viewers use unified keyboard controls:

- **[z]** - Previous sample
- **[c]** - Next sample
- **[x]** - Reload dataset
- **[q]** - Quit

## Configuration

Edit `config.py` to customize:

- Data directories
- Dataset parameters
- Generator settings (API keys, models, etc.)

## Image Rendering

Convert ASCII datasets to images for vision models:

```bash
python render_ascii_to_images.py
```

This creates PNG images in `data-enhanced/` with the same structure as `data/`.

## Dataset Details

### 3D Folding
Tests spatial reasoning by asking whether a 2D net can fold into a specific 3D shape.
- Types: Tetrahedrons, Prisms
- Difficulty scales with complexity of nets

### ASCII Balance
Tests weight reasoning and balance physics.
- Difficulty 1: Simple two-sided balances
- Difficulty 2: Multi-level balances
- Difficulty 3: Complex nested structures

### ASCII Circuit
Tests logical reasoning with digital circuits.
- Components: AND, OR, NOT, XOR gates
- Difficulty scales with circuit complexity

### ASCII Data Analyst
Tests chart interpretation and data analysis.
- Types: Bar charts, line charts, scatter plots
- Questions about trends, comparisons, statistics

### ASCII Jigsaw
Tests visual pattern matching and rotation.
- Identifies matching puzzle pieces
- Includes rotations and transformations

### ASCII Mechanism
Tests mechanical reasoning with gears and belts.
- Gear rotations (CW/CCW)
- Mesh connections (`><`)
- Belt connections (`==`)

### ASCII Ray Tracing
Tests physics and geometry understanding.
- Light rays through mirrors and lenses
- Reflection and refraction

### Maze Pathfinding
Tests pathfinding and spatial navigation.
- Various maze sizes and complexities
- Obstacles and dead ends

### Tetris Logic
Tests spatial reasoning and physics prediction.
- Difficulty 1: Simple drops (I, O blocks)
- Difficulty 2: Best position (complex blocks)
- Difficulty 3: Best rotation + position

## Development

### Adding a New Dataset

1. Create directory in `scenarios/new_dataset/`
2. Implement `generator.py` with main generation logic
3. Implement `view_dataset.py` following the template
4. Add dataset to `DATASETS` list in `config.py`
5. Add configuration to `DATASET_CONFIG` in `config.py`

### Generator Requirements

Each generator should:
- Output to `data/<dataset_name>/<dataset_name>_dataset.json`
- Follow the unified JSON format
- Generate exactly 300 samples (100 per difficulty)
- Use the `Sampler` class for diversity (from `scenarios/utils.py`)

### Viewer Requirements

Each viewer should:
- Be named `view_dataset.py`
- Support controls: z (prev), c (next), x (reload), q (quit)
- Load from `data/<dataset_name>/` by default
- Display: ID, difficulty, ASCII art, question, answer

## License

[Your License Here]

## Citation

If you use this dataset collection in your research, please cite:

```bibtex
@misc{ascii-reasoning-dataset,
  title={ASCII Reasoning Dataset Collection},
  author={[Your Name]},
  year={2025},
  url={[Your URL]}
}
```

