#!/usr/bin/env python3
import sys
import os
import importlib
import termios
import tty

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tetrahedron_templates import TETRAHEDRON_TEMPLATES
from prism_templates import PRISM_TEMPLATES

# Combine for viewer
TEMPLATES = {}
TEMPLATES.update(TETRAHEDRON_TEMPLATES)
TEMPLATES.update(PRISM_TEMPLATES)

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

def get_variables(count):
    chars = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    keys = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    vars = {}
    for i in range(count):
        if i < len(keys):
            vars[keys[i]] = chars[i % len(chars)]
        else:
            # Fallback if we somehow need more than a-h
            vars[f"v{i}"] = chars[i % len(chars)]
    return vars

def render_template(template_str, variables):
    try:
        return template_str.format(**variables)
    except Exception as e:
        return f"Error rendering: {e}"

def main():
    idx = 0
    
    while True:
        # Get sorted keys
        keys = sorted(TEMPLATES.keys())
        if not keys:
            print("No templates found in templates files")
            return

        # Clamp index
        idx = idx % len(keys)
        key = keys[idx]
        data = TEMPLATES[key]
        
        # Determine vars
        # Default to 4 for tetra, 5 for prism
        ptype = data.get('type', '')
        var_count = 5 if 'prism' in ptype else 4
        if ptype == 'cube': var_count = 6
        
        variables = get_variables(var_count)
        
        clear_screen()
        print(f"Template: {key} ({idx+1}/{len(keys)})")
        print(f"Type: {data.get('type', 'unknown')}")
        print(f"Description: {data.get('description', 'N/A')}")
        print("-" * 60)
        print(render_template(data['template'], variables))
        print("-" * 60)
        print(f"Variables: {variables}")
        print("\nControls: [z] Prev | [c] Next | [x] Refresh | [q] Quit")
        
        try:
            k = get_key()
        except:
            k = input("Enter command (z/c/x/q): ").strip().lower()
            if k: k = k[0]
        
        if k == 'q':
            break
        elif k == 'z':
            idx = (idx - 1 + len(keys)) % len(keys)
        elif k == 'c':
            idx = (idx + 1) % len(keys)
        elif k == 'x':
            print("Reloading...")
            import tetrahedron_templates
            import prism_templates
            importlib.reload(tetrahedron_templates)
            importlib.reload(prism_templates)
            from tetrahedron_templates import TETRAHEDRON_TEMPLATES
            from prism_templates import PRISM_TEMPLATES
            TEMPLATES.clear()
            TEMPLATES.update(TETRAHEDRON_TEMPLATES)
            TEMPLATES.update(PRISM_TEMPLATES)

if __name__ == "__main__":
    main()
