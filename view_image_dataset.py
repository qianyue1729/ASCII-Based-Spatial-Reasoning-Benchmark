#!/usr/bin/env python3
"""
查看增强数据集（图片版本）
"""
import json
import os
import sys

def view_image_dataset(dataset_name: str):
    """查看图片数据集"""
    base_dir = "/home/ICML/ASCII-copy"
    json_path = os.path.join(base_dir, "data-enhanced", dataset_name, f"{dataset_name}_dataset.json")
    
    if not os.path.exists(json_path):
        print(f"数据集不存在: {json_path}")
        return
    
    with open(json_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    
    print(f"\n{'='*60}")
    print(f"数据集: {dataset_name}")
    print(f"样本数量: {len(dataset)}")
    print(f"{'='*60}\n")
    
    idx = 0
    while True:
        if idx < 0:
            idx = 0
        if idx >= len(dataset):
            idx = len(dataset) - 1
        
        sample = dataset[idx]
        
        # 显示样本信息
        print(f"\n样本 {idx + 1}/{len(dataset)} (ID: {sample['id']})")
        print(f"难度: {sample.get('difficulty', 'N/A')}")
        print("-" * 60)
        
        # 显示图片路径
        img_path = sample.get('image_path', 'N/A')
        if img_path:
            full_img_path = os.path.join(base_dir, "data-enhanced", dataset_name, img_path)
            if os.path.exists(full_img_path):
                print(f"图片路径: {img_path}")
                print(f"图片大小: {os.path.getsize(full_img_path)} bytes")
                
                # 尝试使用系统工具打开图片
                print(f"\n要查看图片，请运行:")
                print(f"  xdg-open {full_img_path}")
                print(f"  或")
                print(f"  eog {full_img_path}")
            else:
                print(f"图片不存在: {full_img_path}")
        else:
            print("无图片")
        
        print("-" * 60)
        
        # 显示问题和答案
        if 'questions' in sample and sample['questions']:
            q = sample['questions'][0]
            print(f"\n问题类型: {q.get('type', 'N/A')}")
            print(f"问题: {q.get('question', 'N/A')[:200]}...")
            print(f"答案: {q.get('answer', 'N/A')}")
        
        print("-" * 60)
        print("[z] 上一个  [c] 下一个  [q] 退出  [数字] 跳转")
        
        choice = input("选择: ").strip().lower()
        
        if choice == 'z':
            idx -= 1
        elif choice == 'c':
            idx += 1
        elif choice == 'q':
            break
        elif choice.isdigit():
            idx = int(choice) - 1
        else:
            print("无效选择")


def main():
    """主函数"""
    datasets = [
        '3d_folding',
        'ascii_balance',
        'ascii_circuit',
        'ascii_data_analyst',
        'ascii_jigsaw',
        'ascii_mechanism',
        'ascii_ray_tracing',
        'maze_pathfinding',
        'tetris_logic'
    ]
    
    print("\n可用数据集:")
    for i, name in enumerate(datasets, 1):
        print(f"  {i}. {name}")
    
    choice = input("\n选择数据集 (输入数字或名称): ").strip()
    
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(datasets):
            view_image_dataset(datasets[idx])
        else:
            print("无效选择")
    elif choice in datasets:
        view_image_dataset(choice)
    else:
        print("无效选择")


if __name__ == "__main__":
    main()

