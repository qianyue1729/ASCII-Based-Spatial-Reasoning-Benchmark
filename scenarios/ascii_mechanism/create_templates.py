
import random
import sys
import os

# Basic 5x5 Gear ASCII
#   ***
#  *   *
#  * {x} *
#  *   *
#   ***
GEAR_ART = [
    "  ***  ",
    " *   * ",
    " * {id} * ",
    " *   * ",
    "  ***  "
]

def create_templates(count=100):
    new_templates = []
    seen_ascii = set()
    
    # Increase attempts to find unique layouts
    max_attempts = count * 5
    attempts = 0
    
    while len(new_templates) < count and attempts < max_attempts:
        attempts += 1
        
        num_gears = random.randint(2, 8)
        
        # Grid layout system
        placed_gears = {} # (r, c) -> gear_id (g1, g2...)
        connections = []
        
        # Place first gear at (0,0)
        current_pos = (0, 0)
        placed_gears[current_pos] = "a"
        active_nodes = [current_pos]
        
        gear_idx = 1 # 0=a, 1=b...
        
        while gear_idx < num_gears:
            if not active_nodes: break
            
            base_pos = random.choice(active_nodes)
            base_id = placed_gears[base_pos]
            
            # Directions: Right, Left, Down, Up
            dirs = [(0,1), (0,-1), (1,0), (-1,0)]
            random.shuffle(dirs)
            
            grown = False
            for dr, dc in dirs:
                new_pos = (base_pos[0] + dr, base_pos[1] + dc)
                
                if new_pos in placed_gears:
                    continue # Occupied
                
                conn_type = "mesh"
                if dr == 0 and random.random() < 0.3:
                    conn_type = "belt"
                
                new_id = chr(97 + gear_idx) # 'b', 'c'...
                placed_gears[new_pos] = new_id
                connections.append((base_id, new_id, conn_type))
                
                active_nodes.append(new_pos)
                gear_idx += 1
                grown = True
                break
            
            if not grown:
                active_nodes.remove(base_pos)
                
        if len(placed_gears) < 2: continue

        # --- RENDER ASCII ---
        min_r = min(r for r, c in placed_gears)
        max_r = max(r for r, c in placed_gears)
        min_c = min(c for r, c in placed_gears)
        max_c = max(c for r, c in placed_gears)
        
        # Canvas Dimensions
        # Vertical spacing: 5 lines per gear
        # Horizontal spacing: 7 chars per gear (tight)
        
        height = (max_r - min_r + 1) * 5 + 2 # Add some padding
        width = (max_c - min_c + 1) * 7 + 4  # Add some padding
        
        canvas = [[' ' for _ in range(width + 5)] for _ in range(height + 5)]
        
        def draw(lines, r, c):
            for i, line in enumerate(lines):
                for j, ch in enumerate(line):
                    if 0 <= r+i < len(canvas) and 0 <= c+j < len(canvas[0]):
                        canvas[r+i][c+j] = ch

        # Draw Gears first
        for (r, c), gid in placed_gears.items():
            pr = (r - min_r) * 5 + 2
            pc = (c - min_c) * 7 + 2
            
            # Use literal ID for visual check, or placeholder for dataset
            # User asked to switch back to {a} later, but currently debugging with literals?
            # User: "你先不要 {a} 这种, 然后你先就 a,b,c,d,e,f,生成"
            # So we keep using Literal ID for now.
            literal_id = gid.upper()
            gear_ascii = [l.replace("{id}", literal_id) for l in GEAR_ART] 
            draw(gear_ascii, pr, pc)
            
        # Draw Connections (Modifying the canvas)
        for g1, g2, ctype in connections:
            p1 = next(k for k, v in placed_gears.items() if v == g1)
            p2 = next(k for k, v in placed_gears.items() if v == g2)
            
            dr = p2[0] - p1[0]
            dc = p2[1] - p1[1]
            
            pr1 = (p1[0] - min_r) * 5 + 2
            pc1 = (p1[1] - min_c) * 7 + 2 
            pr2 = (p2[0] - min_r) * 5 + 2
            pc2 = (p2[1] - min_c) * 7 + 2
            
            if ctype == "belt":
                # Horizontal belt only (dr=0)
                if dr == 0:
                    # Gap is between pc1+6 and pc2+1?
                    # Gear width is visually up to index 5 (from start).
                    # Left Gear: Ends at pc1 + 5 (index of rightmost *)
                    # Right Gear: Starts at pc2 + 1 (index of leftmost *)
                    # With Spacing 7: pc2 = pc1 + 7.
                    # Right Gear Starts at pc1 + 8.
                    # Gap is indices: pc1+6, pc1+7.
                    
                    start_c = min(pc1, pc2) + 6
                    end_c = max(pc1, pc2) + 1
                    
                    # But belt should be inside the gap?
                    # Draw == at gap
                    row_top = pr1 
                    row_bot = pr1 + 4
                    
                    # Gap range for spacing 7 is exactly 2 chars.
                    # If spacing was larger, we'd fill more.
                    # Let's iterate from Rightmost* of LeftGear + 1 TO Leftmost* of RightGear
                    
                    left_gear_end = min(pc1, pc2) + 5
                    right_gear_start = max(pc1, pc2) + 1
                    
                    for k in range(left_gear_end + 1, right_gear_start):
                        if k < len(canvas[0]):
                            canvas[row_top][k] = '='
                            canvas[row_bot][k] = '='
            
            elif ctype == "mesh":
                if dr == 0: # Horizontal
                    # Gap range same as belt
                    left_gear_end = min(pc1, pc2) + 5
                    right_gear_start = max(pc1, pc2) + 1
                    
                    # For spacing 7, indices are [pc1+6, pc1+7]
                    # We want ><
                    gap_start = left_gear_end + 1
                    if gap_start + 1 < right_gear_start:
                        if 0 <= pr1+2 < len(canvas):
                            canvas[pr1+2][gap_start] = '>'
                            canvas[pr1+2][gap_start+1] = '<'
                    
                elif dc == 0: # Vertical
                    # Top Gear Bottom Row: pr_top + 4
                    # Bottom Gear Top Row: pr_bot
                    
                    top_r = min(pr1, pr2)
                    bot_r = max(pr1, pr2)
                    
                    # Verify adjacency
                    # pr_bot = top_r + 5.
                    # top_r + 4 is adjacent to bot_r (top_r + 5)
                    
                    # Replace middle char of boundary rows
                    # Center col = pc1 + 3 (gear center)
                    
                    if top_r + 4 < len(canvas):
                         canvas[top_r+4][pc1+3] = 'v'
                    
                    if bot_r < len(canvas):
                         canvas[bot_r][pc1+3] = '^'

        # Trim canvas
        while canvas and all(c == ' ' for c in canvas[0]): canvas.pop(0)
        while canvas and all(c == ' ' for c in canvas[-1]): canvas.pop()
        if canvas:
            min_leading_spaces = min(len(row) - len("".join(row).lstrip()) for row in canvas if "".join(row).strip())
            if min_leading_spaces > 0:
                for i in range(len(canvas)):
                    canvas[i] = canvas[i][min_leading_spaces:]

        ascii_str = "\n".join("".join(row).rstrip() for row in canvas)
        
        if ascii_str in seen_ascii:
            continue
        seen_ascii.add(ascii_str)
        
        diff = 1
        if num_gears > 3: diff = 2
        if num_gears > 6: diff = 3
        if any(c[2] == 'belt' for c in connections) and diff < 3: diff += 0 
        
        # Important: Add newline at start of template string to prevent docstring indentation stripping issues
        tmpl = {
            "difficulty": diff,
            "type": "generated",
            "template": "r\"\"\"\n" + ascii_str + "\n\"\"\"",
            "gears": sorted(list(placed_gears.values())),
            "connections": connections
        }
        new_templates.append(tmpl)
        
    return new_templates

def export_templates(templates):
    header = r'''"""
Visual Templates for ASCII Mechanism.
Using visual representations of gears (*), belts (=), and shafts (+).

Legend:
- Gear: Circle/Octagon made of '*'
- Mesh: Adjacent gears touching '*'
- Belt: '=' connecting gears
- Shaft: '+' connecting centers (or implicit)
"""

TEMPLATES = [
'''
    with open("scenarios/ascii_mechanism/manual_templates.py", "w") as f:
        f.write(header)
        for t in templates:
            f.write("    {\n")
            f.write(f'        "difficulty": {t["difficulty"]},\n')
            f.write(f'        "type": "{t["type"]}",\n')
            f.write(f'        "template": {t["template"]},\n')
            f.write(f'        "gears": {t["gears"]},\n')
            f.write(f'        "connections": {t["connections"]}\n')
            f.write("    },\n\n")
        f.write("]\n")

if __name__ == "__main__":
    tmpls = create_templates(100)
    export_templates(tmpls)
    print(f"Generated {len(tmpls)} unique templates and saved to manual_templates.py")
