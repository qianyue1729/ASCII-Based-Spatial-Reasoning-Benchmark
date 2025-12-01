
import json
import os
import sys
import tty
import termios

def get_key():
    """Reads a single keypress from stdin."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    except termios.error:
        ch = input("Enter command (z=prev, c=next, q=quit): ").strip()[:1]
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset():
    # Try paths in priority (Prefer data-enhanced)
    paths = [
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data-enhanced", "tetris_logic", "tetris_logic_dataset.json"),
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data0", "tetris_logic", "tetris_logic_dataset.json"),
    ]
    
    for path in paths:
        if os.path.exists(path):
            print(f"Loading dataset from: {path}")
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    print("No dataset found in data0 or data-enhanced.")
    return []

def view_dataset():
    samples = load_dataset()
    if not samples:
        return

    index = 0
    total = len(samples)
    
    while True:
        sample = samples[index]
        clear_screen()
        print(f"Sample {index + 1}/{total} (ID: {sample.get('id', 'N/A')})")
        print(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        print(f"Piece Type: {sample.get('piece_type', 'N/A')}")
        print("-" * 60)
        
        # Print Piece ASCII
        print("Piece:")
        piece_ascii = sample.get('piece_ascii', [])
        if 'rotated_piece_ascii' in sample:
             print("(Original)")
             for line in piece_ascii: print(line)
             print("(Best Rotation)")
             for line in sample.get('rotated_piece_ascii', []): print(line)
        else:
            for line in piece_ascii:
                print(line)
            
        print("\nWell:")
        # Print Well ASCII
        well_ascii = sample.get('well_ascii', [])
        for line in well_ascii:
            print(line)
            
        print("-" * 60)
        
        # Print Question & Answer
        questions = sample.get('questions', [])
        if questions:
            q = questions[0]
            print(f"Type: {q.get('type')}")
            print(f"Question: {q.get('question')}")
            print(f"Answer: {q.get('answer')}")
            if 'meta' in q:
                print(f"Meta: {q['meta']}")
        else:
            print("No questions found.")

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
            print("Reloading...")
            samples = load_dataset()
            total = len(samples)
            index = 0

if __name__ == "__main__":
    try:
        view_dataset()
    except KeyboardInterrupt:
        print("\nExited.")
    except Exception as e:
        print(f"\nError: {e}")

