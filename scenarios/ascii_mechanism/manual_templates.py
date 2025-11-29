"""
Manual Templates for ASCII Mechanism.
Each template includes the ASCII Art and the logical connection definition.

Legend:
- <==> or )( : Mesh connection (Reverses direction)
- --- or | : Belt connection (Same direction)
- X or >< : Crossed Belt (Reverses direction)
- === : Shaft connection (Same direction)
"""

TEMPLATES = [
    # ==================================================================================
    # DIFFICULTY 1: Simple Chains
    # ==================================================================================
    
    {
        "difficulty": 1,
        "type": "chain",
        "template": r"""
   [Motor]      [Idler]      [Load]
    {g1}  <==>  {g2}  <==>  {g3}
""",
        "gears": ["g1", "g2", "g3"],
        "connections": [("g1", "g2", "mesh"), ("g2", "g3", "mesh")]
    },

    {
        "difficulty": 1,
        "type": "chain",
        "template": r"""
      {g1} [Driver]
       |
       | (Belt)
       v
      {g2} [Follower]
""",
        "gears": ["g1", "g2"],
        "connections": [("g1", "g2", "belt")]
    },

    {
        "difficulty": 1,
        "type": "chain",
        "template": r"""
    {g1}==={g2} <==> {g3}
    (Shaft)      (Mesh)
""",
        "gears": ["g1", "g2", "g3"],
        "connections": [("g1", "g2", "shaft"), ("g2", "g3", "mesh")]
    },

    {
        "difficulty": 1,
        "type": "chain",
        "template": r"""
    {g1}(20t) <==> {g2}(10t)
""",
        "gears": ["g1", "g2"],
        "ratios": {"g1": 20, "g2": 10},
        "connections": [("g1", "g2", "mesh")]
    },

    {
        "difficulty": 1,
        "type": "chain",
        "template": r"""
           /-- {g2}
          / (Belt)
    {g1} o
          \ (Belt)
           \-- {g3}
""",
        "gears": ["g1", "g2", "g3"],
        "connections": [("g1", "g2", "belt"), ("g1", "g3", "belt")]
    },

    # ==================================================================================
    # DIFFICULTY 2: Branching & Mixed
    # ==================================================================================

    {
        "difficulty": 2,
        "type": "branch",
        "template": r"""
             {g2}
            /
    {g1} <==+
            \
             {g3} <==> {g4}
""",
        "gears": ["g1", "g2", "g3", "g4"],
        "connections": [("g1", "g2", "mesh"), ("g1", "g3", "mesh"), ("g3", "g4", "mesh")]
    },

    {
        "difficulty": 2,
        "type": "branch",
        "template": r"""
    {g1} (Big)
      |
      +==={g2} (Small) <==> {g3}
      |
      +==={g4} (Small)
""",
        "gears": ["g1", "g2", "g3", "g4"],
        "connections": [("g1", "g2", "shaft"), ("g1", "g4", "shaft"), ("g2", "g3", "mesh")]
    },

    {
        "difficulty": 2,
        "type": "chain",
        "template": r"""
    {g1} >----X----< {g2}
        (Crossed Belt)
""",
        "gears": ["g1", "g2"],
        "connections": [("g1", "g2", "cross_belt")] # Reverses like mesh
    },

    {
        "difficulty": 2,
        "type": "worm",
        "template": r"""
         |
    {g1} | (Worm)
         |
        ---
       /   \
      | {g2}| (Gear)
       \___/
""",
        "gears": ["g1", "g2"],
        "connections": [("g1", "g2", "worm")] # Usually worm drives gear, very slow. Direction depends on thread.
        # Simplified: Worm turns CW -> Gear turns 'Up' or 'Right' depending on view.
        # Let's map it to simple Mesh logic for Direction, but high Ratio.
    },

    # ==================================================================================
    # DIFFICULTY 3: Complex & Jamming
    # ==================================================================================

    {
        "difficulty": 3,
        "type": "loop",
        "template": r"""
    {g1} <==> {g2}
     |         |
     | (Belt)  | (Belt)
     v         v
    {g4} <==> {g3}
""",
        "gears": ["g1", "g2", "g3", "g4"],
        "connections": [
            ("g1", "g2", "mesh"), ("g2", "g3", "belt"), 
            ("g3", "g4", "mesh"), ("g4", "g1", "belt")
        ],
        # Logic: 
        # g1(CW) -> g2(CCW) -> g3(CCW) -> g4(CW) -> g1(CW). 
        # Consistent! Loop works.
    },

    {
        "difficulty": 3,
        "type": "jam",
        "template": r"""
      (Locked System)
    {g1} <==> {g2}
     ^         ^
     | (Belt)  | (Belt)
     |         |
    {g3} <==> {g4}
""",
        "gears": ["g1", "g2", "g3", "g4"],
        "connections": [
            ("g1", "g2", "mesh"), ("g2", "g4", "belt"),
            ("g4", "g3", "mesh"), ("g3", "g1", "belt")
        ],
    },

    {
        "difficulty": 3,
        "type": "jam",
        "template": r"""
       {g1}
      /    \
   (Mesh) (Mesh)
    /        \
  {g2} <==> {g3}
""",
        "gears": ["g1", "g2", "g3"],
        "connections": [("g1", "g2", "mesh"), ("g2", "g3", "mesh"), ("g3", "g1", "mesh")]
        # Triangle Mesh -> JAM.
    }
]

