#!/usr/bin/env python3
"""
ASCII Ray Tracing Dataset Viewer
"""
import json
import os
import sys
import tty
import termios

def get_char():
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

def view_dataset(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)

    idx = 0
    total = len(data)

    while True:
        sample = data[idx]
        clear_screen()
        print(f"Sample {idx + 1}/{total} (ID: {sample['id']})")
        print(f"Difficulty: {sample['difficulty']}")
        print("-" * 40)
        
        # Print Grid
        for line in sample['grid']:
            print(line)
            
        print("-" * 40)
        
        # Print Question & Answer
        q = sample['questions'][0]
        print(f"Type: {q['type']}")
        print(f"Q: {q['question']}")
        print(f"A: {q['answer']}")
        
        if 'meta' in q:
            meta = q['meta']
            if 'reflections' in meta:
                print(f"Reflections: {meta['reflections']}")

        print("-" * 40)
        print("[z]Prev  [c]Next  [q]Quit")

        ch = get_char().lower()
        if ch == 'q': break
        elif ch == 'c': idx = (idx + 1) % total
        elif ch == 'z': idx = (idx - 1 + total) % total

if __name__ == "__main__":
    path = "/home/ICML/ASCII-copy/data-enhanced/ascii_ray_tracing/ascii_ray_tracing_dataset.json"
    if not os.path.exists(path):
        # Try generating a small batch if not exists
        print("Dataset not found. Please generate it first.")
    else:
        view_dataset(path)

