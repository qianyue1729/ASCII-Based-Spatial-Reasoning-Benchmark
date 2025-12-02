#!/usr/bin/env python3
"""
Scenario-specific prompts for evaluating LLM performance on ASCII art datasets.
Each scenario has a tailored prompt to help LLMs understand the task and provide accurate answers.
"""

SCENARIO_PROMPTS = {
    "ascii_mechanism": {
        "system_prompt": """You are an expert in mechanical engineering and gear systems. You will analyze ASCII art representations of mechanical systems with gears and determine their rotational relationships.""",
        
        "task_prompt": """Analyze the following ASCII art representation of a mechanical system:

{mechanism_ascii}

{question}

Instructions:
- Study the gear arrangement carefully
- '><' and 'v/^' symbols indicate meshed gears that reverse rotation direction
- '==' symbols indicate belt connections that maintain the same rotation direction
- Consider the chain of mechanical connections
- Answer exactly as requested in the question

Your answer:""",
        
        "description": "机械齿轮系统分析：让LLM分析ASCII艺术表示的齿轮系统，判断齿轮间的旋转关系（同向/反向）。需要理解机械传动原理。"
    },

    "ascii_circuit": {
        "system_prompt": """You are a programming expert skilled in analyzing flowcharts and control flow logic. You will trace through ASCII flowcharts to determine variable values.""",
        
        "task_prompt": """Analyze the following ASCII flowchart:

{flowchart}

{question}

Instructions:
- Follow the flowchart logic step by step
- Start from [Start] and follow the arrows
- Handle conditional branches (diamond shapes with Yes/No)
- Execute operations in rectangular boxes
- Continue until you reach [End]
- Provide only the final numerical answer

Your answer:""",
        
        "description": "程序流程图分析：让LLM分析ASCII流程图，跟踪变量值的变化过程，最终计算出正确的结果。需要理解程序逻辑和控制流。"
    },

    "maze_pathfinding": {
        "system_prompt": """You are an expert in spatial reasoning and pathfinding algorithms. You will analyze ASCII mazes to determine reachability.""",
        
        "task_prompt": """Analyze the following ASCII maze:

{ascii_maze}

{question}

Instructions:
- '#' represents walls (impassable)
- ' ' (space) represents open paths
- 'S' is the start position
- 'E' is the end position
- You can only move up, down, left, right (no diagonal movement)
- Determine if there's a valid path from S to E
- Answer with exactly "Yes" or "No"

Your answer:""",
        
        "description": "迷宫路径寻找：让LLM分析ASCII迷宫，判断从起点S到终点E是否存在可行路径。需要空间推理能力。"
    },

    "ascii_data_analyst": {
        "system_prompt": """You are a data analyst expert skilled in reading and interpreting ASCII charts and graphs. You will analyze visual data representations.""",
        
        "task_prompt": """Analyze the following ASCII chart:

{chart}

{question}

Instructions:
- Read the chart axes and scale carefully
- Identify data points marked with symbols (*, x, +, etc.)
- Match data points to their corresponding values on the Y-axis
- Consider the X-axis labels for context
- Provide precise numerical answers when requested

Your answer:""",
        
        "description": "数据图表分析：让LLM分析ASCII格式的数据图表，读取数据点、识别趋势、回答关于数据的问题。需要数据可视化理解能力。"
    },

    "tetris_logic": {
        "system_prompt": """You are an expert in spatial reasoning and physics simulation, specifically Tetris-like block dropping mechanics.""",
        
        "task_prompt": """Analyze the following Tetris scenario:

Piece to drop:
{piece_ascii}

Current well state:
{well_ascii}

{question}

Instructions:
- The piece drops from the top at the specified column
- Blocks fall due to gravity until they hit existing blocks or the bottom
- '#' represents filled cells, '.' represents empty cells
- The piece cannot overlap with existing blocks
- Determine the final resting position
- Answer with the row number (0-indexed from bottom)

Your answer:""",
        
        "description": "俄罗斯方块逻辑：让LLM模拟方块下落的物理过程，预测方块的最终停留位置。需要空间推理和物理模拟能力。"
    },

    "3d_folding": {
        "system_prompt": """You are an expert in 3D geometry and spatial visualization, skilled in analyzing 2D nets and their ability to fold into 3D shapes.""",
        
        "task_prompt": """Analyze the following 2D net:

{ascii_net}

{question}

Instructions:
- Examine the 2D net pattern carefully
- Consider how the faces would connect when folded
- Check if all edges would properly align
- Determine if the net can form a closed 3D shape without overlaps or gaps
- Answer with exactly "Yes" or "No"

Your answer:""",
        
        "description": "3D折叠几何：让LLM分析2D展开图是否能折叠成封闭的3D形状。需要强大的空间想象和几何推理能力。"
    },

    "ascii_ray_tracing": {
        "system_prompt": """You are an expert in computational geometry and ray tracing, skilled in analyzing line-of-sight problems in 2D grids.""",
        
        "task_prompt": """Analyze the following 2D grid with ray tracing scenario:

{grid}

{question}

Instructions:
- 'S' is the source position
- Target positions are marked (e.g., 'T', 'T1', etc.)
- '#' represents obstacles that block rays
- ' ' (space) represents empty space
- Determine if there's a clear straight line from source to target
- Answer with exactly "visible" or "blocked"

Your answer:""",
        
        "description": "光线追踪可见性：让LLM分析2D网格中的视线问题，判断从源点到目标点是否有直线可见性。需要几何和光线追踪理解。"
    },

    "ascii_balance": {
        "system_prompt": """You are an expert in physics and structural engineering, skilled in analyzing balance and stability of stacked objects.""",
        
        "task_prompt": """Analyze the following tower of blocks:

{tower_ascii}

{question}

Instructions:
- Examine the arrangement of blocks carefully
- Consider the center of mass and support points
- Determine if the structure is stable or will tip over
- If it tips, determine the direction (left or right)
- Answer with exactly "stable", "tips left", or "tips right"

Your answer:""",
        
        "description": "物理平衡分析：让LLM分析堆叠方块的稳定性，预测结构是否会倾倒及倾倒方向。需要物理学和力学理解。"
    },

    "ascii_jigsaw": {
        "system_prompt": """You are an expert in visual pattern recognition and spatial reasoning, skilled in solving jigsaw puzzles and pattern matching.""",
        
        "task_prompt": """{question}

Instructions:
- Examine the incomplete ASCII art carefully
- Look at the missing piece area (marked with '*')
- Compare each option (A, B, C, D) with the missing area
- Find the option that perfectly fits the pattern and style
- Consider character alignment, visual consistency, and overall design
- Answer with exactly the letter of the correct option (A, B, C, or D)

Your answer:""",
        
        "description": "ASCII拼图匹配：让LLM分析不完整的ASCII艺术作品，从多个选项中选择正确的缺失片段。需要视觉模式识别能力。"
    }
}

def get_prompt_for_scenario(scenario_name):
    """Get the prompt configuration for a specific scenario."""
    return SCENARIO_PROMPTS.get(scenario_name, None)

def format_prompt(scenario_name, sample_data):
    """Format the prompt with sample data for a specific scenario."""
    prompt_config = get_prompt_for_scenario(scenario_name)
    if not prompt_config:
        raise ValueError(f"Unknown scenario: {scenario_name}")
    
    # Extract the question
    question = sample_data['questions'][0]['question']
    
    # Format based on scenario type
    if scenario_name == "ascii_mechanism":
        mechanism_ascii = '\n'.join(sample_data['mechanism_ascii'])
        task_prompt = prompt_config['task_prompt'].format(
            mechanism_ascii=mechanism_ascii,
            question=question
        )
    elif scenario_name == "ascii_circuit":
        flowchart = '\n'.join(sample_data['flowchart'])
        task_prompt = prompt_config['task_prompt'].format(
            flowchart=flowchart,
            question=question
        )
    elif scenario_name == "maze_pathfinding":
        task_prompt = prompt_config['task_prompt'].format(
            ascii_maze=sample_data['ascii_maze'],
            question=question
        )
    elif scenario_name == "ascii_data_analyst":
        chart = '\n'.join(sample_data['chart'])
        task_prompt = prompt_config['task_prompt'].format(
            chart=chart,
            question=question
        )
    elif scenario_name == "tetris_logic":
        piece_ascii = '\n'.join(sample_data['piece_ascii'])
        well_ascii = '\n'.join(sample_data['well_ascii'])
        task_prompt = prompt_config['task_prompt'].format(
            piece_ascii=piece_ascii,
            well_ascii=well_ascii,
            question=question
        )
    elif scenario_name == "3d_folding":
        task_prompt = prompt_config['task_prompt'].format(
            ascii_net=sample_data['ascii_net'],
            question=question
        )
    elif scenario_name == "ascii_ray_tracing":
        grid = '\n'.join(sample_data['grid'])
        task_prompt = prompt_config['task_prompt'].format(
            grid=grid,
            question=question
        )
    elif scenario_name == "ascii_balance":
        tower_ascii = '\n'.join(sample_data['tower_ascii'])
        task_prompt = prompt_config['task_prompt'].format(
            tower_ascii=tower_ascii,
            question=question
        )
    elif scenario_name == "ascii_jigsaw":
        task_prompt = prompt_config['task_prompt'].format(
            question=question
        )
    else:
        raise ValueError(f"Unknown scenario: {scenario_name}")
    
    return {
        'system_prompt': prompt_config['system_prompt'],
        'task_prompt': task_prompt,
        'description': prompt_config['description']
    }
