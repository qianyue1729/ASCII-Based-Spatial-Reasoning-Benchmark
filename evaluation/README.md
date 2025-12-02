# ASCII Reasoning Dataset Evaluation Framework

这是一个用于评估大语言模型在ASCII艺术推理任务上表现的综合评估框架。

## 数据集场景说明

### 1. ASCII Mechanism (机械齿轮系统)
- **任务**: 分析ASCII艺术表示的齿轮系统，判断齿轮间的旋转关系
- **能力要求**: 机械传动原理理解、空间推理
- **答案类型**: "same" 或 "opposite"

### 2. ASCII Circuit (程序流程图)
- **任务**: 分析ASCII流程图，跟踪变量值变化
- **能力要求**: 程序逻辑理解、控制流分析
- **答案类型**: 数值

### 3. Maze Pathfinding (迷宫路径寻找)
- **任务**: 判断迷宫中从起点到终点是否存在可行路径
- **能力要求**: 空间推理、路径规划
- **答案类型**: "Yes" 或 "No"

### 4. ASCII Data Analyst (数据图表分析)
- **任务**: 分析ASCII格式的数据图表，回答数据相关问题
- **能力要求**: 数据可视化理解、数值读取
- **答案类型**: 数值或描述性答案

### 5. Tetris Logic (俄罗斯方块逻辑)
- **任务**: 预测方块下落后的最终停留位置
- **能力要求**: 物理模拟、空间推理
- **答案类型**: 行号（数值）

### 6. 3D Folding (3D折叠几何)
- **任务**: 判断2D展开图是否能折叠成封闭3D形状
- **能力要求**: 3D空间想象、几何推理
- **答案类型**: "Yes" 或 "No"

### 7. ASCII Ray Tracing (光线追踪可见性)
- **任务**: 判断2D网格中两点间是否有直线可见性
- **能力要求**: 几何计算、障碍物检测
- **答案类型**: "visible" 或 "blocked"

### 8. ASCII Balance (物理平衡分析)
- **任务**: 分析堆叠方块的稳定性，预测倾倒方向
- **能力要求**: 物理学理解、力学分析
- **答案类型**: "stable", "tips left", 或 "tips right"

### 9. ASCII Jigsaw (ASCII拼图匹配)
- **任务**: 从多个选项中选择正确的缺失片段
- **能力要求**: 视觉模式识别、图案匹配
- **答案类型**: "A", "B", "C", 或 "D"

## 使用方法

### 基本使用

```bash
# 评估所有场景
python ascii_evaluator.py --provider openai --model gpt-4

# 评估特定场景
python ascii_evaluator.py --scenario ascii_mechanism --provider openai --model gpt-4

# 限制每个场景的样本数量
python ascii_evaluator.py --max-samples 10 --provider anthropic --model claude-3

# 指定输出文件
python ascii_evaluator.py --output my_results.json
```

### 自定义LLM接入

要接入真实的LLM API，需要修改 `ascii_evaluator.py` 中的 `LLMClient` 类：

```python
class LLMClient:
    def __init__(self, provider: str, model: str):
        self.provider = provider
        self.model = model
        # 初始化你的LLM客户端
        if provider == "openai":
            import openai
            self.client = openai.OpenAI(api_key="your-api-key")
        elif provider == "anthropic":
            import anthropic
            self.client = anthropic.Anthropic(api_key="your-api-key")
    
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        # 实现真实的LLM API调用
        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            return response.choices[0].message.content
        # 添加其他提供商的实现...
```

## 输出格式

评估完成后会生成详细的报告，包括：

1. **总体性能**: 整体准确率、平均响应时间
2. **分场景性能**: 每个场景的准确率和响应时间
3. **分难度性能**: 不同难度级别的表现
4. **分题型性能**: 不同问题类型的表现

结果会保存为JSON文件，包含详细的统计信息和每个样本的评估结果。

## Prompt设计原则

每个场景的prompt都经过精心设计：

1. **系统提示**: 设定LLM的专业角色和能力背景
2. **任务提示**: 清晰描述任务要求和输入格式
3. **指导说明**: 提供具体的分析步骤和答案格式要求
4. **格式约束**: 确保答案格式的一致性，便于自动评估

## 扩展性

框架设计具有良好的扩展性：

- 可以轻松添加新的场景类型
- 支持不同的LLM提供商
- 可以自定义评估指标
- 支持批量评估和结果分析

## 注意事项

1. 当前版本使用模拟响应，需要替换为真实的LLM API调用
2. 确保有足够的API配额进行大规模评估
3. 某些场景（如3D折叠）对LLM的空间推理能力要求很高
4. 建议先在小样本上测试，再进行全量评估
