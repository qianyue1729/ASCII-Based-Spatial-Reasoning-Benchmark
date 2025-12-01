
#!/usr/bin/env python3
import sys
import os
import importlib
import termios
import tty
import random
import textwrap

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import manual_templates
except ImportError:
    print("Error: Could not import manual_templates.py")
    sys.exit(1)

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

def render_template(tmpl):
    # Mock variable filling
    var_keys = tmpl.get('gears', [])
    # Assign random names A, B, C...
    names = ["A", "B", "C", "D", "E", "F", "G", "H", "X", "Y", "Z"]
    if len(var_keys) > len(names):
        names = [f"G{i}" for i in range(len(var_keys))]
    
    var_map = dict(zip(var_keys, names[:len(var_keys)]))
    
    try:
        ascii_art = tmpl['template'].format(**var_map)
        # Explicitly handle the leading newline we added in create_templates
        if ascii_art.startswith('\n'):
            ascii_art = ascii_art[1:]
        # Only strip trailing whitespace to preserve indentation
        ascii_art = ascii_art.rstrip()
    except Exception as e:
        return f"Error rendering template: {e}"
        
    return ascii_art, var_map

def main():
    idx = 0
    
    while True:
        # Reload to pick up changes
        importlib.reload(manual_templates)
        templates = manual_templates.TEMPLATES
        
        if not templates:
            print("No templates found.")
            return

        idx = idx % len(templates)
        tmpl = templates[idx]
        
        clear_screen()
        print(f"=== Template Viewer ({idx + 1}/{len(templates)}) ===")
        print(f"Type: {tmpl.get('type', 'N/A')}")
        print(f"Difficulty: {tmpl.get('difficulty', 'N/A')}")
        print(f"Connections: {tmpl.get('connections', [])}")
        print("-" * 60)
        
        art, vmap = render_template(tmpl)
        print(art)
        print("-" * 60)
        print(f"Variables: {vmap}")
        print("\nControls: [z] Prev | [c] Next | [x] Refresh | [q] Quit")
        
        try:
            k = get_key()
        except:
            k = input("Command: ").strip().lower()
            if k: k = k[0]
            
        if k == 'q':
            break
        elif k == 'z':
            idx = (idx - 1 + len(templates)) % len(templates)
        elif k == 'c':
            idx = (idx + 1) % len(templates)
        elif k == 'x':
            print("Reloading...")
            continue

if __name__ == "__main__":
    main()

