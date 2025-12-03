
#!/usr/bin/env python3
import json
import os
import sys
import termios
import tty

def get_key():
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

def main():
    # Path to the dataset
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    dataset_path = os.path.join(base_dir, "data", "3d_folding", "3d_folding_dataset.json")
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        print("Please run generator.py first.")
        return

    try:
        with open(dataset_path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print("Error decoding JSON file.")
        return

    total = len(data)
    idx = 0
    
    while True:
        sample = data[idx]
        
        clear_screen()
        print(f"=== 3D Folding Dataset Viewer ({idx + 1}/{total}) ===")
        print(f"ID: {sample.get('id', 'N/A')}")
        print(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        print(f"Shape: {sample.get('polyhedron_type', 'N/A')}")
        print(f"Task: {sample.get('task_type', 'N/A')}")
        print("-" * 60)
        
        # Print ASCII Net
        print(sample.get('ascii_net', 'No ASCII Net'))
        print("-" * 60)
        
        # Print Question(s)
        questions = sample.get('questions', [])
        for i, q in enumerate(questions):
            print(f"Q{i+1} Type: {q.get('type', 'N/A')}")
            print(f"Question: {q.get('question', 'N/A')}")
            print(f"Answer:   {q.get('answer', 'N/A')}")
            if 'meta' in q:
                print(f"Meta:     {q['meta']}")
            print("-" * 30)

        print("\n[z] Previous  [c] Next  [x] Reload  [q] Quit")
        
        try:
            k = get_key()
        except:
            k = input("Command (z/c/x/q): ").strip().lower()
            if k: k = k[0]
            
        if k == 'q':
            break
        elif k == 'z':
            idx = (idx - 1 + total) % total
        elif k == 'c':
            idx = (idx + 1) % total
        elif k == 'x':
            # Reload dataset
            try:
                with open(dataset_path, 'r') as f:
                    data = json.load(f)
                total = len(data)
                idx = min(idx, total - 1)
                print("Dataset reloaded")
            except:
                pass

if __name__ == "__main__":
    main()
