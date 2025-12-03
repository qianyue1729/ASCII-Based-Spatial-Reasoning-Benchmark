#!/usr/bin/env python3
"""Maze Pathfinding Dataset Viewer"""
import json
import os
import sys
import tty
import termios

def get_key():
    """Read a single keypress"""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    except:
        ch = input("Enter command (z=prev, c=next, x=reload, q=quit): ").strip()[:1]
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def clear_screen():
    """Clear the screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset():
    """Load the dataset"""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dataset_path = os.path.join(base_dir, "data", "maze_pathfinding", "maze_pathfinding_dataset.json")
    
    if os.path.exists(dataset_path):
        with open(dataset_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    print(f"Dataset not found: {dataset_path}")
    return []

def view_dataset():
    """View the dataset"""
    samples = load_dataset()
    if not samples:
        return

    index = 0
    total = len(samples)
    
    while True:
        sample = samples[index]
        clear_screen()
        
        # Header
        print(f"Sample {index + 1}/{total} (ID: {sample.get('id', 'N/A')})")
        print(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        print(f"Size: {sample.get('width', '?')}x{sample.get('height', '?')}")
        print("-" * 60)
        
        # ASCII Maze
        ascii_maze = sample.get('ascii_maze', sample.get('maze_ascii', ''))
        if isinstance(ascii_maze, list):
            for line in ascii_maze:
                print(line)
        else:
            print(ascii_maze)
        
        print("-" * 60)
        
        # Question and Answer
        questions = sample.get('questions', [])
        if questions:
            q = questions[0]
            print(f"Question: {q.get('question', 'N/A')}")
            print(f"Answer: {q.get('answer', 'N/A')}")
            if 'meta' in q:
                reachable = q['meta'].get('reachable', 'N/A')
                path_len = q['meta'].get('path_length', 'N/A')
                print(f"Meta: Reachable={reachable}, Path Length={path_len}")
        else:
            print("No questions")
        
        print("-" * 60)
        print("[z] Previous  [c] Next  [x] Reload  [q] Quit")
        
        key = get_key().lower()
        
        if key == 'q':
            break
        elif key == 'c':
            index = (index + 1) % total
        elif key == 'z':
            index = (index - 1 + total) % total
        elif key == 'x':
            samples = load_dataset()
            total = len(samples)
            index = min(index, total - 1)

if __name__ == "__main__":
    try:
        view_dataset()
    except KeyboardInterrupt:
        print("\nExited")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

