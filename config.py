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


# OpenRouter平台配置 - 用于变体生成
OPENROUTER_CONFIG = {
    "base_url": "https://openrouter.ai/api/v1/chat/completions",
    "api_keys": [
        # 原有的API密钥
        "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",
        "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",
        # 新购买的101个API密钥
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
        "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",
    ],
    "models": [
        "deepseek/deepseek-chat-v3-0324:free",
        "deepseek/deepseek-r1-0528:free",
        "deepseek/deepseek-chat-v3.1:free",
        "moonshotai/kimi-k2:free",
        "z-ai/glm-4.5-air:free",
        "google/gemma-3-4b-it:free",
        "google/gemma-3-12b-it:free",
        "google/gemma-3-27b-it:free",
    ],
}

# 硅基流动平台配置 - 付费稳定版本
SILICONFLOW_CONFIG = {
    "base_url": "https://api.siliconflow.cn/v1/chat/completions",
    "api_keys": [
        "sk-olhkldsgcurmtwmhqqueyvqphdvynlttkdpwdrbjnzoameeh",
    ],
    "models": [
        "deepseek-ai/DeepSeek-V3",
        "Qwen/Qwen2.5-7B-Instruct",
        "Qwen/Qwen2.5-14B-Instruct",
        "Qwen/Qwen2.5-32B-Instruct",
        "Qwen/Qwen2.5-72B-Instruct",
        "MiniMaxAI/MiniMax-M2",
        "deepseek-ai/DeepSeek-R1",
        "moonshotai/Kimi-K2-Instruct-0905",
    ],
}


def get_dataset_path(dataset_name: str, enhanced: bool = False) -> str:
    """获取数据集路径"""
    base_dir = DATA_ENHANCED_DIR if enhanced else DATA_DIR
    return os.path.join(base_dir, dataset_name, f"{dataset_name}_dataset.json")


def get_scenario_path(dataset_name: str) -> str:
    """获取场景目录路径"""
    return os.path.join(SCENARIOS_DIR, dataset_name)
