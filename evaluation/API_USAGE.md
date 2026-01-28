# ASCII Evaluation API 使用说明

## 配置状态

✅ **yunwu API**: 已配置并测试正常
✅ **硅基流动API**: 已配置并测试正常

## 可用模型

### yunwu API
- gpt-5.1
- gemini-2.5-pro
- claude-sonnet-4-20250514
- gpt-4.1-mini
- claude-3-haiku-20240307
- gemini-2.5-flash
- qwen-max
- gpt-4o
- grok-4.1
- gemini-2.0-flash

### 硅基流动API
- deepseek-ai/DeepSeek-V3
- Qwen/Qwen2.5-7B-Instruct
- Qwen/Qwen2.5-14B-Instruct
- Qwen/Qwen2.5-32B-Instruct
- Qwen/Qwen2.5-72B-Instruct
- moonshotai/Kimi-K2-Instruct-0905

## 使用方法

### 1. 测试API配置
```bash
python test_api.py
```

### 2. 运行evaluation

#### 使用yunwu API
```bash
# 快速测试
python run_evaluation.py --provider yunwu --model gpt-4o --demo

# 评估特定场景
python run_evaluation.py --provider yunwu --model gpt-4o --scenarios ascii_mechanism --max-samples 5

# 评估所有场景
python run_evaluation.py --provider yunwu --model gpt-4o --max-samples 10
```

#### 使用硅基流动API
```bash
# 快速测试
python run_evaluation.py --provider siliconflow --model deepseek-ai/DeepSeek-V3 --demo

# 评估特定场景
python run_evaluation.py --provider siliconflow --model deepseek-ai/DeepSeek-V3 --scenarios ascii_mechanism --max-samples 5

# 评估所有场景
python run_evaluation.py --provider siliconflow --model deepseek-ai/DeepSeek-V3 --max-samples 10
```

### 3. 交互模式
```bash
python run_evaluation.py --interactive
```

### 4. 查看可用场景
```bash
python run_evaluation.py --info
```

## 测试结果

### yunwu API (gpt-4o)
- 响应时间: ~2.6秒
- 准确率: 50% (机械齿轮测试)

### 硅基流动API (DeepSeek-V3)
- 响应时间: ~23秒
- 准确率: 50% (机械齿轮测试)

## 注意事项

1. 两个API都已正确配置并可以使用
2. 硅基流动API响应较慢但分析详细
3. yunwu API响应较快
4. 结果会自动保存到 `evaluation_results.json`
5. 可以通过 `--max-samples` 限制测试样本数量
6. 可以通过 `--scenarios` 指定特定场景

## 配置文件位置
- 主配置: `/home/ICML/ASCII-copy/config.py`
- 评估代码: `/home/ICML/ASCII-copy/evaluation/`
