#!/usr/bin/env python3
"""
测试API配置是否正常工作
"""

import sys
import os

# 添加路径以导入配置
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import YUNWU_CONFIG, SILICONFLOW_CONFIG
from ascii_evaluator import LLMClient

def test_yunwu_api():
    """测试yunwu API"""
    print("\n=== 测试yunwu API ===")
    
    # 检查配置
    if not YUNWU_CONFIG['api_keys']:
        print("❌ yunwu API密钥未配置")
        return False
    
    print(f"✓ yunwu API密钥已配置: {len(YUNWU_CONFIG['api_keys'])}个")
    print(f"✓ 可用模型: {', '.join(YUNWU_CONFIG['models'][:3])}...")
    
    # 测试API调用
    try:
        client = LLMClient("yunwu", "gpt-4o")
        response = client.generate_response(
            "你是一个AI助手",
            "请回答：1+1等于几？"
        )
        print(f"✓ API调用成功，响应: {response[:50]}...")
        return True
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        return False

def test_siliconflow_api():
    """测试硅基流动API"""
    print("\n=== 测试硅基流动API ===")
    
    # 检查配置
    if not SILICONFLOW_CONFIG['api_keys']:
        print("❌ 硅基流动API密钥未配置")
        return False
    
    print(f"✓ 硅基流动API密钥已配置: {len(SILICONFLOW_CONFIG['api_keys'])}个")
    print(f"✓ 可用模型: {', '.join(SILICONFLOW_CONFIG['models'][:3])}...")
    
    # 测试API调用
    try:
        client = LLMClient("siliconflow", "deepseek-ai/DeepSeek-V3")
        response = client.generate_response(
            "你是一个AI助手",
            "请回答：1+1等于几？"
        )
        print(f"✓ API调用成功，响应: {response[:50]}...")
        return True
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        return False

def test_evaluation_setup():
    """测试evaluation设置"""
    print("\n=== 测试Evaluation设置 ===")
    
    # 测试不同的provider和model组合
    test_cases = [
        ("yunwu", "gpt-4o"),
        ("siliconflow", "deepseek-ai/DeepSeek-V3"),
        ("mock", "demo-model")
    ]
    
    for provider, model in test_cases:
        print(f"\n测试 {provider}/{model}:")
        try:
            client = LLMClient(provider, model)
            response = client.generate_response(
                "你是一个专门分析ASCII图形的AI助手",
                "这个图形是什么：\n+\n|\n-"
            )
            print(f"✓ 成功: {response[:30]}...")
        except Exception as e:
            print(f"❌ 失败: {e}")

def main():
    print("API配置测试工具")
    print("="*50)
    
    # 测试API
    yunwu_ok = test_yunwu_api()
    siliconflow_ok = test_siliconflow_api()
    
    # 测试evaluation设置
    test_evaluation_setup()
    
    # 总结
    print("\n" + "="*50)
    print("测试总结:")
    print(f"yunwu API: {'✓ 正常' if yunwu_ok else '❌ 异常'}")
    print(f"硅基流动API: {'✓ 正常' if siliconflow_ok else '❌ 异常'}")
    
    if yunwu_ok or siliconflow_ok:
        print("\n✓ 至少一个API可用，可以开始evaluation")
        print("\n使用示例:")
        print("python run_evaluation.py --provider yunwu --model gpt-4o --demo")
        print("python run_evaluation.py --provider siliconflow --model deepseek-ai/DeepSeek-V3 --max-samples 5")
    else:
        print("\n❌ 所有API都不可用，请检查配置")

if __name__ == "__main__":
    main()
