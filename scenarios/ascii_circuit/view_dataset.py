#!/usr/bin/env python3
"""ASCII Circuit Dataset Viewer"""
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
    dataset_path = os.path.join(base_dir, "data", "ascii_circuit", "ascii_circuit_dataset.json")
    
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
        print("-" * 60)
        
        # ASCII Circuit
        flowchart = sample.get('flowchart', sample.get('ascii_circuit', []))
        if isinstance(flowchart, list):
            for line in flowchart:
                print(line)
        else:
            print(flowchart)
        
        print("-" * 60)
        
        # Question and Answer
        questions = sample.get('questions', [])
        if questions:
            q = questions[0]
            print(f"Type: {q.get('type', 'N/A')}")
            print(f"Question: {q.get('question', 'N/A')}")
            print(f"Answer: {q.get('answer', 'N/A')}")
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

