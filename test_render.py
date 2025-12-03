#!/usr/bin/env python3
"""测试渲染一个样本"""
import json
from render_ascii_to_images import ASCIIRenderer

# 读取一个样本
with open('/home/ICML/ASCII-copy/data/tetris_logic/tetris_logic_dataset.json', 'r') as f:
    dataset = json.load(f)

sample = dataset[0]
print(f"测试样本: {sample['id']}")

# 渲染
renderer = ASCIIRenderer()
img = renderer.render_sample(sample)

# 保存
img.save('/home/ICML/ASCII-copy/test_render.png')
print("测试图片已保存到: test_render.png")
print(f"图片尺寸: {img.size}")

