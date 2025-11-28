#!/usr/bin/env python3
import sys
import os

# Import the manual templates
try:
    from manual_templates import TETRAHEDRON_TEMPLATES, PRISM_TEMPLATES
except ImportError:
    sys.path.append(os.path.join(os.path.dirname(__file__)))
    from manual_templates import TETRAHEDRON_TEMPLATES, PRISM_TEMPLATES

def print_header(title):
    print(f"\n{'='*60}")
    print(f" VIEWING: {title}")
    print(f"{'='*60}")

def render_and_show(templates, sample_data):
    # 自动生成 f-prefixed key (1 -> f1) 以适配模板
    formatted_data = {}
    for k, v in sample_data.items():
        formatted_data[k] = v
        # 如果键是数字字符串 '1', 也自动添加 'f1'
        if k.isdigit():
            formatted_data[f"f{k}"] = v

    # 创建一个 SafeDict，防止模板里的 key 在数据里找不到时报错
    class SafeDict(dict):
        def __missing__(self, key):
            return f"{{{key}}}"
    
    data_map = SafeDict(formatted_data)

    for i, item in enumerate(templates):
        name = item.get("name", f"Variant {i+1}")
        desc = item.get("description", "")
        tmpl = item.get("template", "")
        
        print(f"\n>>> [{i+1}] {name}")
        if desc:
            print(f"    Note: {desc}")
        print("-" * 40)
        
        try:
            # 使用 format_map 进行渲染
            # 注意：模板里如果用了 {1}, 会被当成位置参数索引，导致 crash。
            # 请务必在 manual_templates.py 里使用 {f1}, {f2} 等名称键。
            formatted = tmpl.format_map(data_map)
            print(formatted)
            
        except IndexError:
            print(f"ERROR: Template uses numeric placeholders like {{1}}. Please change to {{f1}}.")
            print("Raw Template snippet:")
            print(tmpl[:100] + "...")
        except Exception as e:
            print(f"ERROR rendering template: {e}")
            print(tmpl)
        print("-" * 40)

def main():
    # 1. Test Tetrahedron
    print_header("TETRAHEDRON (四面体)")
    # 使用稍微长一点的测试符号，验证对齐
    tetra_data = {"1": "A", "2": "B", "3": "C", "4": "D"}
    render_and_show(TETRAHEDRON_TEMPLATES, tetra_data)
    
    # 2. Test Prism
    print_header("TRIANGULAR PRISM (三棱柱)")
    # 直接使用 f1-f5 作为测试数据，对应模板中的 {f1}-{f5}
    prism_data = {
        "f1": "A", 
        "f2": "B", 
        "f3": "C", 
        "f4": "D", 
        "f5": "E"
    }
    render_and_show(PRISM_TEMPLATES, prism_data)

    print("\nDone. Please ensure you use {f1}, {f2}... in templates instead of {1}, {2}.")

if __name__ == "__main__":
    main()
