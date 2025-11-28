#!/usr/bin/env python3
"""
Advanced Interactive Template Checker with Hot-Reload & Instant Keys.
Features: 
- Instant key response (no Enter needed)
- Hot-reload of manual_templates.py (edit and see changes immediately)
- Keys: [z]Prev [c]Next [x]Reload [q]Quit
"""

import os
import sys
import tty
import termios
import importlib
import time

# Add path to find modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Initial import
import manual_templates
import generator

def get_char():
    """Read a single character from stdin without waiting for Enter."""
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

def render_template(index):
    # HOT RELOAD LOGIC
    try:
        # Force clear cache for manual_templates to ensure fresh load
        if 'manual_templates' in sys.modules:
            del sys.modules['manual_templates']
        
        import manual_templates
        importlib.reload(generator)
        
        TEMPLATES = manual_templates.TEMPLATES
        ManualTemplateGenerator = generator.ManualTemplateGenerator
    except Exception as e:
        print(f"Error reloading modules: {e}")
        return 0

    if not TEMPLATES:
        print("No templates found!")
        return 0

    # Bounds check
    if index < 0: index = 0
    if index >= len(TEMPLATES): index = len(TEMPLATES) - 1

    tmpl = TEMPLATES[index]
    
    clear_screen()
    print("="*60)
    print(f"Template Index: {index} / {len(TEMPLATES)-1}")
    print(f"Diff: {tmpl.get('difficulty')}, Logic: {tmpl.get('logic_type')}")
    
    # Show raw snippet (first line)
    raw = tmpl.get('template', '').strip().split('\n')
    snippet = raw[0] if raw else "EMPTY"
    print(f"Raw Snippet (First Line): {snippet}")
    print("-" * 40)

    # Generate
    runner = ManualTemplateGenerator()
    try:
        # Try a few times to find valid config
        sample = None
        for _ in range(10):
            sample = runner.generate_sample(tmpl)
            if sample: break
        
        if sample:
            for line in sample['flowchart']:
                print(line)
            print("-" * 20)
            q = sample['questions'][0]
            print(f"Q: {q['question']}")
            print(f"A: {q['answer']}")
        else:
            print("!!! RENDER FAILED !!! (Check placeholders)")
            print("Raw Template Body:")
            print(tmpl.get('template'))
    except Exception as e:
        print(f"!!! EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        
    print("="*60)
    print("[z]Prev  [c]Next  [x]Reload (Edit file & press x)  [q]Quit")
    
    return len(TEMPLATES)

def main():
    index = 0
    total = render_template(index)
    
    while True:
        ch = get_char().lower()
        
        if ch == 'q' or ch == '\x03': # q or Ctrl+C
            print("\nBye!")
            break
            
        elif ch == 'c': # Next
            index += 1
            total = render_template(index) # re-render and get new total
            if index >= total: index = total - 1
            
        elif ch == 'z': # Prev
            index -= 1
            if index < 0: index = 0
            render_template(index)
            
        elif ch == 'x': # Reload
            # Just calling render again will trigger the reload logic inside
            total = render_template(index)
            
        # If user presses other keys, ignore or handle if needed.

if __name__ == "__main__":
    main()
