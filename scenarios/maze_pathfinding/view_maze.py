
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
    dataset_path = os.path.join(base_dir, "data-enhanced", "maze_pathfinding", "maze_pathfinding_dataset.json")
    
    if not os.path.exists(dataset_path):
        print(f"Dataset not found at {dataset_path}")
        print("Please run scenarios/maze_pathfinding/generator.py first.")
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
        print(f"=== Maze Pathfinding Dataset Viewer ({idx + 1}/{total}) ===")
        print(f"ID: {sample.get('id', 'N/A')}")
        print(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        print(f"Size: {sample.get('width', '?')}x{sample.get('height', '?')}")
        print("-" * 40)
        
        # Print ASCII Maze
        # Add a border or spacing for visibility
        maze_str = sample.get('ascii_maze', 'No Maze')
        print(maze_str)
        print("-" * 40)
        
        # Print Question(s)
        questions = sample.get('questions', [])
        for i, q in enumerate(questions):
            print(f"Question: {q.get('question', 'N/A')}")
            print(f"Answer:   {q.get('answer', 'N/A')}")
            if 'meta' in q:
                reachable = q['meta'].get('reachable', 'N/A')
                path_len = q['meta'].get('path_length', 'N/A')
                print(f"Meta:     Reachable={reachable}, Path Length={path_len}")
            print("-" * 30)

        print("\nControls: [z] Prev | [c] Next | [j] Jump to ID | [q] Quit")
        
        try:
            k = get_key()
        except:
            k = input("Command (z/c/j/q): ").strip().lower()
            if k: k = k[0]
            
        if k == 'q':
            break
        elif k == 'z':
            idx = (idx - 1 + total) % total
        elif k == 'c':
            idx = (idx + 1) % total
        elif k == 'j':
            try:
                # Jump logic
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, termios.tcgetattr(sys.stdin.fileno()))
                val = input("\nEnter sample index (1-300): ")
                new_idx = int(val) - 1
                if 0 <= new_idx < total:
                    idx = new_idx
                else:
                    input("Index out of range. Press Enter...")
            except ValueError:
                pass

if __name__ == "__main__":
    main()

