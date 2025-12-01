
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
        # Fallback for non-interactive terminals
        ch = input("Enter command (z=prev, c=next, q=quit): ").strip()[:1]
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def load_dataset(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def view_dataset():
    dataset_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 
                               "data-enhanced", "ascii_mechanism", "ascii_mechanism_dataset.json")
    
    samples = load_dataset(dataset_path)
    if not samples:
        print(f"No dataset found at {dataset_path}")
        return

    index = 0
    total = len(samples)
    
    while True:
        sample = samples[index]
        clear_screen()
        print(f"Sample {index + 1}/{total} (ID: {sample.get('id', 'N/A')})")
        print(f"Difficulty: {sample.get('difficulty', 'N/A')}")
        print("-" * 60)
        
        # Print ASCII Art
        # The ascii is a list of strings in 'mechanism_ascii'
        ascii_lines = sample.get('mechanism_ascii', [])
        for line in ascii_lines:
            print(line)
            
        print("-" * 60)
        
        # Print Question & Answer
        questions = sample.get('questions', [])
        if questions:
            q = questions[0] # Assuming 1 question per sample
            print(f"Type: {q['type']}")
            print(f"Question: {q['question']}")
            print(f"Answer: {q['answer']}")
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
            samples = load_dataset(dataset_path)
            total = len(samples)
            index = 0

if __name__ == "__main__":
    try:
        view_dataset()
    except KeyboardInterrupt:
        print("\nExited.")
    except Exception as e:
        print(f"\nError: {e}")
