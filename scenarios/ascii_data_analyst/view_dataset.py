#!/usr/bin/env python3
"""
Viewer for the generated ASCII Data Analyst Dataset.
"""

import json
import os
import sys
import tty
import termios

def get_char():
    """Read a single character from stdin without waiting for Enter."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(base_dir, "data", "ascii_data_analyst", "ascii_data_analyst_dataset.json")
    if not os.path.exists(path):
        print(f"Dataset not found at {path}")
        return []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON: {e}")
        return []

def render_sample(data, index):
    if not data: return 0
    
    if index < 0: index = 0
    if index >= len(data): index = len(data) - 1
    
    sample = data[index]
    
    clear_screen()
    print("="*60)
    print(f"Sample Index: {index} / {len(data)-1}")
    print(f"ID: {sample.get('id')}")
    print(f"Difficulty: {sample.get('difficulty')}")
    print(f"Type: {sample.get('chart_type')}")
    
    meta = sample.get("meta", {})
    print(f"Trend: {meta.get('trend_type')}, Labels: {meta.get('label_set_name')}")
    if meta.get("anomaly_index") is not None:
        print(f"Anomaly Index: {meta.get('anomaly_index')}")
    if meta.get("x_scrambled"):
        print("X-Axis Scrambled: Yes")
        
    print("-" * 40)
    
    # Render Chart
    chart = sample.get('chart', [])
    for line in chart:
        print(line)
        
    print("-" * 20)
    # Render Questions
    qs = sample.get('questions', [])
    for i, q in enumerate(qs):
        print(f"Q{i+1} [{q.get('type')}]: {q.get('question')}")
        print(f"A{i+1}: {q.get('answer')}")
        print("-" * 10)
        
    print("="*60)
    print("[z] Previous  [c] Next  [x] Reload  [q] Quit")
    return len(data)

def main():
    data = load_dataset()
    if not data: return
    
    index = 0
    total = render_sample(data, index)
    
    while True:
        ch = get_char().lower()
        
        if ch == 'q' or ch == '\x03':
            print("\nExited")
            break
        elif ch == 'c':
            index = (index + 1) % total
            render_sample(data, index)
        elif ch == 'z':
            index = (index - 1 + total) % total
            render_sample(data, index)
        elif ch == 'x':
            data = load_dataset()
            total = len(data)
            index = min(index, total - 1)
            render_sample(data, index)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited")
    except Exception as e:
        print(f"\nError: {e}")

