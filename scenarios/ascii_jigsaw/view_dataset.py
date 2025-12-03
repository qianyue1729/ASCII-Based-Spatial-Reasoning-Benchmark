
import json
import os
import sys
import tty
import termios

def getch():
    """Read a single character from stdin."""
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

def view_dataset_interactive():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(base_dir, "data", "ascii_jigsaw", "ascii_jigsaw_dataset.json")
    if not os.path.exists(path):
        print(f"Dataset not found at {path}")
        return

    with open(path, 'r') as f:
        data = json.load(f)

    total = len(data)
    idx = 0
    
    while True:
        sample = data[idx]
        clear_screen()
        print(f"Sample {idx + 1}/{total}")
        print("-" * 60)
        print(f"ID: {sample['id']}")
        print(f"Difficulty: {sample['difficulty']}")
        print(f"Source ID: {sample['source_id']}")
        print("-" * 60)
        
        q = sample['questions'][0]
        print(q['question'])
        print("-" * 60)
        print(f"Answer: {q['answer']} (Value: {q['meta']['correct_value']})")
        print("-" * 60)
        print("[c] Next  [z] Previous  [q] Quit")
        
        ch = getch()
        if ch == 'c':
            idx = (idx + 1) % total
        elif ch == 'z':
            idx = (idx - 1 + total) % total
        elif ch == 'q':
            break
        elif ch == '\x03': # Ctrl+C
            break

if __name__ == "__main__":
    try:
        view_dataset_interactive()
    except KeyboardInterrupt:
        pass
    print("\nExited.")

