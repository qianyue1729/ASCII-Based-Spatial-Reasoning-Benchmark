#!/usr/bin/env python3
"""
Test script to verify ASCII templates for various polyhedra nets.
"""

def render_tetra_compact():
    """
    Leftmost figure: Large triangle composed of 4 smaller ones.
    Face 4 is the center inverted triangle.
    """
    print("\n--- Tetrahedron (Compact / Big Triangle) ---")
    # Width calculation:
    # Base: /____\/____\ -> 2 triangles.
    # Each triangle base 8 chars: /______\
    # Total width: 16 chars.
    
    f = {"1": "1", "2": "2", "3": "3", "4": "4"}
    
    template = r"""
          /\
         / {1}\
        /____\
       /\ {4} /\
      / {2}\  / {3}\
     /____\/____\
"""
    # Adjust for alignment.
    # Top triangle needs to be centered.
    # Bottom row is 2 triangles side-by-side.
    # Triangle width 8 chars: /______\
    # Bottom row: /______\/______\ (16 chars)
    # Top triangle: Centered over the split.
    # Left padding for top: 4 chars (half a triangle width).
    
    # Revised with 8-char width triangles:
    #       /______\
    
    t = r"""
          /\
         /  \
        / {1}  \
       /______\
      / \    / \
     /   \  /   \
    / {2} \/ {3} \
   /______/\______\
"""
    # The inverted triangle is formed by the gap between 2 and 3?
    # No, the gap is V shaped.
    # We need to explicitly draw the inverted triangle's top edge (which is the bottom of 1)
    # and its sides.
    # The template above creates a hole. 
    # Let's try to put {4} in the hole.
    
    # Center of the hole is roughly where the vertices meet.
    
    t_labeled = r"""
          /\
         /  \
        / {1}  \
       /______\
      /\      /\
     /  \ {4} /  \
    / {2} \  / {3} \
   /______/\/______\
"""
    print(t_labeled.format(**f))


def render_tetra_linear():
    """Rightmost figure: Linear strip."""
    print("\n--- Tetrahedron (Linear Strip) ---")
    f = {"1": "1", "2": "2", "3": "3", "4": "4"}
    t = r"""
      /\    /\    /\    /\
     / {1}\  / {2}\  / {3}\  / {4}\
    /____\/____\/____\/____\
"""
    print(t.format(**f))


def render_prism_standard():
    """2nd from left: Standard Prism Net."""
    print("\n--- Triangular Prism ---")
    f = {"T": "T", "B": "B", "S1": "S1", "S2": "S2", "S3": "S3"}
    
    # Aligning Top Triangle over S2 (Middle)
    # Square width 8: +------+
    # S2 starts at char 7 (0-7 is S1, 7-14 is S2).
    # So we need 7 spaces padding for the triangle.
    
    t = r"""
          /\
         /  \
        / {T}  \
       /______\
+------+------+------+
| {S1} | {S2} | {S3} |
+------+------+------+
       \      /
        \ {B}  /
         \    /
          \  /
           \/
"""
    # Pad values to 2-4 chars
    vals = {k: f"{v:^4}" for k, v in f.items()}
    print(t.format(**vals))


def render_octahedron_strip():
    """3rd from left: Octahedron Strip."""
    print("\n--- Octahedron ---")
    f = {str(i): str(i) for i in range(1, 9)}
    
    # Upper row: 1, 2, 3, 4 (Upright)
    # Lower row: 5, 6, 7, 8 (Inverted)
    # Interlocked.
    
    #    /\  
    #   / 1\ 
    #  /____\
    #  \ 5  /
    #   \  /
    #    \/
    
    # Sequence:
    # Up1, Down5, Up2, Down6...
    
    t = r"""
      /\    /\    /\    /\
     / {1}\  / {2}\  / {3}\  / {4}\
    /____\/____\/____\/____\
    \    /\    /\    /\    /
     \ {5}/  \ {6}/  \ {7}/  \ {8}/
      \/    \/    \/    \/
"""
    print(t.format(**f))


if __name__ == "__main__":
    render_tetra_compact()
    render_prism_standard()
    render_tetra_linear()

