import os

"""
Generator配置文件 - 管理API密钥和模型信息

"""
# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 数据目录
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DATA_ENHANCED_DIR = os.path.join(PROJECT_ROOT, "data-enhanced")

# 场景目录
SCENARIOS_DIR = os.path.join(PROJECT_ROOT, "scenarios")

# 工具目录
UTILS_DIR = os.path.join(PROJECT_ROOT, "utils")

# 字体目录
FONTS_DIR = os.path.join(PROJECT_ROOT, "fonts")

# 数据集列表
DATASETS = [
    "3d_folding",
    "ascii_balance",
    "ascii_circuit",
    "ascii_data_analyst",
    "ascii_jigsaw",
    "ascii_mechanism",
    "ascii_ray_tracing",
    "maze_pathfinding",
    "tetris_logic",
]

# 数据集配置
DATASET_CONFIG = {
    "3d_folding": {"name": "3D折叠", "num_samples": 300, "difficulties": [1, 2, 3]},
    "ascii_balance": {
        "name": "天平平衡",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "ascii_circuit": {
        "name": "电路逻辑",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "ascii_data_analyst": {
        "name": "数据分析",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "ascii_jigsaw": {"name": "拼图问题", "num_samples": 300, "difficulties": [1, 2, 3]},
    "ascii_mechanism": {
        "name": "机械齿轮",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "ascii_ray_tracing": {
        "name": "光线追踪",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "maze_pathfinding": {
        "name": "迷宫寻路",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
    "tetris_logic": {
        "name": "俄罗斯方块",
        "num_samples": 300,
        "difficulties": [1, 2, 3],
    },
}


# 云雾AI配置
YUNWU_CONFIG = {
    "base_url": "https://yunwu.ai/v1/chat/completions",
    "api_keys": [
        "sk-iqQufLzCkn1wjSSACabf50WIHYI17iJcCrNNdg3jqiepzYVI",
    ],
    "models": [
        "gpt-5.1",
        "gemini-2.5-pro", 
        "claude-sonnet-4-20250514",
        "gpt-4.1-mini",
        "gemini-2.5-flash",
        "qwen-max",
        "gpt-4o",
        "grok-4.1",
        "gemini-2.0-flash",
    ]
}


# 硅基流动平台配置 - 付费稳定版本
SILICONFLOW_CONFIG = {
    "base_url": "https://api.siliconflow.cn/v1/chat/completions",
    "api_keys": [
        "sk-olhkldsgcurmtwmhqqueyvqphdvynlttkdpwdrbjnzoameeh",
    ],
    "models": [
        "deepseek-ai/DeepSeek-V3",
        "moonshotai/Kimi-K2-Instruct-0905",
        "deepseek-ai/DeepSeek-V3.2",
        "Qwen/Qwen2.5-7B-Instruct",
        "Qwen/Qwen2.5-14B-Instruct",
        "Qwen/Qwen2.5-32B-Instruct",
        "Qwen/Qwen2.5-72B-Instruct",
    ],
}


def get_dataset_path(dataset_name: str, enhanced: bool = False) -> str:
    """获取数据集路径"""
    base_dir = DATA_ENHANCED_DIR if enhanced else DATA_DIR
    return os.path.join(base_dir, dataset_name, f"{dataset_name}_dataset.json")


def get_scenario_path(dataset_name: str) -> str:
    """获取场景目录路径"""
    return os.path.join(SCENARIOS_DIR, dataset_name)
