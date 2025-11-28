"""
Manual ASCII Templates for Circuit/Flowchart Generation.
Expanded to ~100 templates with diverse visual styles.

INSTRUCTIONS FOR USER:
1. Add your ASCII Art templates to the TEMPLATES list.
2. Use Python f-string placeholders for dynamic content:
   - {var:^3}, {var:^31}, {var:^32}: var:^3iable names (e.g., x, y, cnt)
   - {val}, {val1}: Numerical constants (e.g., 10, 5)
   - {op}, {op1}: Operations (e.g., +=1, *=2)
   - {width:^N}: Use :^N to center text in a field of width N.

3. 'logic_type' supported:
   - 'diamond', 'bypass', 'cascade', 'double_decision', 'switch'
   - 'loop_while', 'loop_dowhile', 'loop_count'
"""

TEMPLATES = [
    # ==================================================================================
    # DIFFICULTY 1: BASIC BRANCHING (Diamond, Bypass, Cascade, Switch)
    # ==================================================================================
    
    # --- Style 1: Classic Vertical ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
        [Start]
           |
       <{var:^3}>{val:^3}?>
    Yes /     \ No
       ↓       ↓
   [{op1:^6}]  [{op2:^6}]
       \       /
        +--+--+
           |
         [End]
"""
    },

    # --- Style 3: Wide Spread ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
          [Start]
             |
         <{var:^3}>{val:^3}?>
    +--------+--------+
 Yes|                 |No
    v                 v
 [{op1:^6}]           [{op2:^6}]
    |                 |
    +--------+--------+
             |
           [End]
"""
    },
    # --- Style 4: Right Angle ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val:^3}?> --No--> [{op2:^6}] ----+
      | Yes                        |
      v                            |
   [{op1:^6}]                        |
      |                            |
      +----------------------------+
    [End]
"""
    },
    # --- Style 5: Asymmetric Left ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
         [Start]
            |
         <{var:^3}>{val:^3}?>
        Yes/    \
          /      \ No
       [{op1:^6}]   |
          |       v
          |    [{op2:^6}]
          |       |
          +-------+
              |
            [End]
"""
    },
    # --- Style 6: Compact Bypass ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val}?> --No--+
      | Yes         |
      v             |
   [{op:^6}]         |
      |             |
      +<------------+
      |
    [End]
"""
    },
    # --- Style 7: Wide Bypass ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
      [Start]
         |
      <{var:^3}>{val:^3}?>
      | Yes   \
      v        \ No
   [{op:^6}]     \
      |          \
      +-----------+
            |
          [End]
"""
    },
    # --- Style 8: Horizontal Flow ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
[Start] -> [{op1:^6}] -> [{op2:^6}] -> [End]
"""
    },
    # --- Style 9: Vertical Ladder ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
   [Start]
      |
   [{op1:^6}]
      |
   [{op2:^6}]
      |
    [End]
"""
    },
    # --- Style 10: Zigzag Cascade ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
   [Start]
      |
   [{op1:^6}] --+
              |
   +----------+
   |
   +-> [{op2:^6}] -> [End]
"""
    },
    # --- Style 11: 3-Way Vertical ---
    {
        "difficulty": 1,
        "logic_type": "switch",
        "template": r"""
      [Start]
         |
      <{var:^3}<{val1}?> --Yes--> [Case1]
         | No
         v
      <{var:^3}<{val2}?> --Yes--> [Case2]
         | No
         v
       [Case3]
"""
    },
    # --- Style 12: 3-Way Horizontal Split ---
    {
        "difficulty": 1,
        "logic_type": "switch",
        "template": r"""
         [Start]
            |
      +--<{var:^3}?>--+
      |     |    |
      <{val1}   <{val2}  Else
      |     |    |
      v     v    v
   [Case1] [Case2] [Case3]
"""
    },
    # --- Style 13: Compact Diamond ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
    [S]
     |
   <{var:^3}>{val:^3}?>
   Y/   \N
   /     \
[{op1:^3}] [{op2:^3}]
   \     /
    \   /
     [End]
"""
    },
    # --- Style 14: Minimalist Bypass ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
   [S]
    |
  <{var:^3}>{val:^3}?>-N-+
   Y|          |
  [{op:^6}]     |
    |          |
    +----------+
       |
      [End]
"""
    },
    # --- Style 15: Curved Diamond ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
      (Start)
         |
      <{var:^3}>{val}?>
     /       \
   Yes       No
   /           \
({op1:^6})   ({op2:^6})
   \           /
    \         /
       (End)
"""
    },
    # --- Style 16: Bracketed Cascade ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
   [Start]
      |
   [{op1:^6}]
      |
   [{op2:^6}]
      |
    [End]
"""
    },
    # --- Style 17: Right-Heavy Bypass ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val:^3}?> --Yes--> [{op:^6}] ---+
      | No                         |
      +----------------------------+
                    |
                  [End]
"""
    },
    # --- Style 18: Offset Switch ---
    {
        "difficulty": 1,
        "logic_type": "switch",
        "template": r"""
   [Start]
      |
   <{var:^3}<{val1:^3}?> -Y-> [Case1]
      | N
      +-> <{var:^3}<{val2}?> -Y-> [Case2]
             | N
             +-> [Case3]
"""
    },
    # --- Style 19: Wide Switch ---
    {
        "difficulty": 1,
        "logic_type": "switch",
        "template": r"""
            [Start]
               |
    +----------+----------+
(<{val1:^3}?)     (<{val2:^3}?)      Else
    |          |          |
 [Case1]    [Case2]    [Case3]
"""
    },
    # --- Style 20: Arrow Heavy Diamond ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
          [Start]
             |
             |
         <{var:^3}>{val}?>
      Yes |    | No
    +-----+    +-----+
    |                |
    v                v
 [{op1:^6}]          [{op2:^6}]
    |                |
    v                v
    +-------+--------+
            |
            v
          [End]
"""
    },
    # --- Style 21: Tight Diamond ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
       [S]
        |
     <{var:^3}>{val}?>
   Y/       \N
[{op1:^6}]   [{op2:^6}]
      \     /
        [E]
"""
    },
    # --- Style 22: Skewed Right Cascade ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
[Start]
  \
  [{op1:^6}]
      \
      [{op2:^6}]
          \
         [End]
"""
    },
    # --- Style 23: Connector Heavy ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val:^3}?>===No===+
      | Yes          |
      v              |
   [{op:^6}]          |
      |              |
      +==============+
             |
           [End]
"""
    },
    # --- Style 24: Boxed Switch ---
    {
        "difficulty": 1,
        "logic_type": "switch",
        "template": r"""
   +--[Start]--+
   |           |
   +--<{var:^3}?>---+
   |     |     |
(<{val1:^3}?)(<{val2:^3}?) Else
   |     |     |
  [C1]  [C2]  [C3]
"""
    },
    # --- Style 25: Simple Branch ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
      [Start]
         |
      <{var:^3}>{val:^3}?>
      /     \
   [{op1:^6}] [{op2:^6}]
      \     /
       [End]
"""
    },
    # --- Style 26: Dotted Bypass ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val:^3}?> ..No...+
      | Yes          .
      v              .
   [{op:^6}]          .
      |              .
      +..............+
             |
           [End]
"""
    },
    # --- Style 27: Wide Arrow ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
   [Start]
      |
      V
   [{op1:^6}]
      |
      V
   [{op2:^6}]
      |
      V
    [End]
"""
    },
    # --- Style 28: Side-by-Side ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
         [Start]
            |
         <{var:^3}>{val}?>
    Yes            No
    |               |
[{op1:^6}]         [{op2:^6}]
    |               |
    +-------+-------+
            |
          [End]
"""
    },
    # --- Style 29: Long Vertical ---
    {
        "difficulty": 1,
        "logic_type": "error",
        "template": r"""
   [Start]
      |
      |
   <{var:^3}>{val:^3}?>
      |
      | Yes
      v
   [{op:^6}] <--- No --+
      |               |
      |               |
      +---------------+
      |
    [End]
"""
    },
    # --- Style 30: Short & Fat ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
     [Start]
        |
     <{var:^3}>{val:^3}?>
  Y /        \ N
[{op1:^6}]    [{op2:^6}]
    \        /
     \      /
      [End]
"""
    },

    # ==================================================================================
    # DIFFICULTY 2: COMPLEX DECISIONS (Double Decision, Parallel, Complex Switch)
    # ==================================================================================

    # --- Style 31: Nested Vertical ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
      [Start]
         |
      <{var:^3}>{val1}?> --No--> [EndA]
         | Yes
         v
      <{var:^3}>{val2}?> --Yes-> [EndC]
         | No
         v
       [EndB]
"""
    },
    # --- Style 32: Nested Tree ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
           [Start]
              |
           <{var:^3}>{val1}?>
          / Yes     \ No
         v           v
      <{var:^3}>{val2}?>      [EndA]
     / Yes     \ No
    v           v
 [EndC]       [EndB]
"""
    },
    # --- Style 33: Sequential Checks ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
    [Start]
       |
    <{var:^3}>{val1:^3}?> --No---------------+
       | Yes                      |
       v                          v
    <{var:^3}>{val2:^3}?> --No-> [EndB]    [EndA]
       | Yes
       v
     [EndC]
"""
    },
    # --- Style 34: Parallel Processing (Simulated) ---
    {
        "difficulty": 2,
        "logic_type": "diamond", # Using diamond to simulate parallel visual
        "template": r"""
             [Start]
                |
           <{var:^3}>{val:^3}?>
    +----Yes----+----No----+
    |                      |
    v                      v
 [{op1:^6}]                  [{op2:^6}]
    |                      |
    +-----------+----------+
                |
              [End]
"""
    },
    # --- Style 35: 4-Way Switch (Mapped to 3-Way Logic) ---
    {
        "difficulty": 2,
        "logic_type": "switch",
        "template": r"""
      [Start]
         |
   +-----+-----+
   |     |     |
(<{val1:^3}?)(<{val2:^3}?)Else
   |     |     |
   v     v     v
[Case1] [Case2] [Case3]
"""
    },
    # --- Style 36: Double Diamond ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
      [Start]
         |
      <{var:^3}>{val1:^3}?>
     No /     \ Yes
       v       v
    [EndA]   <{var:^3}>{val2:^3}?>
            No /     \ Yes
              v       v
           [EndB]   [EndC]
"""
    },
    # --- Style 37: Complex Bypass (Visual) ---
    {
        "difficulty": 2,
        "logic_type": "bypass",
        "template": r"""
         [Start]
            |
            v
         <{var:^3}>{val}?>
        Yes /     \ No
           v       v
        [{op:^6}]   |
           |       |
           +---+---+
               |
               v
             [End]
"""
    },
    # --- Style 38: Long Cascade ---
    {
        "difficulty": 2,
        "logic_type": "cascade",
        "template": r"""
    [Start] -> [{op1:^6}]
                   |
                   v
               [{op2:^6}] -> [End]
"""
    },
    # --- Style 39: Asymmetric Double ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val1}?> --No--> [EndA]
      | Yes
      |
      +-> <{var:^3}>{val2}?> --No--> [EndB]
             | Yes
             v
           [EndC]
"""
    },
    # --- Style 40: Wide Tree ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
         [Start]
            |
      +--<{var:^3}>{val1:^3}?>-----+
      | No              | Yes
      v                 v
   [EndA]         +--<{var:^3}>{val2}?>------+
                  | No              | Yes
                  v                 v
               [EndB]            [EndC]
"""
    },
    # --- Style 41: Boxed Nested ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
    +--[Start]--+
    |           |
    | <{var:^3}>{val1:^3}?>|
    | No/   \Yes|
    v       v
 [EndA]  <{var:^3}>{val2:^3}?>
         No/   \Yes
         v      v
      [EndB] [EndC]
"""
    },
    # --- Style 42: Pipeline ---
    {
        "difficulty": 2,
        "logic_type": "diamond",
        "template": r"""
   [Start]
      |
   <{var:^3}>{val}?>
   |      |
Process1 Process2
   |      |
[{op1:^6}] [{op2:^6}]
   |      |
   +--+---+
      |
    [End]
"""
    },
    # --- Style 43: Ladder Logic Style ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
|--[Start]--+
            |
            +--<{var:^3}>{val1:^3}?>--(No)--[EndA]
            |
            +--<{var:^3}>{val2:^3}?>--(No)--[EndB]
            |
            +--(Yes)------------------[EndC]
"""
    },
    # --- Style 44: Grid Layout ---
    {
        "difficulty": 2,
        "logic_type": "switch",
        "template": r"""
[Start]
  |
  +--   <{val1:^3}? --> [C1]
  |
  +--   <{val2:^3}? --> [C2]
  |
  +- Else  -----> [C3]
"""
    },
    # --- Style 45: Cross-over (Visual) ---
    {
        "difficulty": 2,
        "logic_type": "diamond",
        "template": r"""
    [Start]
       |
    <{var:^3}>{val}?>
   Y/     \N
   /       \
[{op1:^6}]   [{op2:^6}]
   \       /
    +--+--+
       |
     [End]
"""
    },
    # --- Style 46: Zigzag Double ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
[Start]
  |
<{var:^3}>{val1:^3}?>-N->[EndA]
  |Y
  v
<{var:^3}>{val2:^3}?>-N->[EndB]
  |Y
  v
[EndC]
"""
    },
    # --- Style 47: Compact Tree ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
    [S]
     |
 <{var:^3}>{val1:^3}?>
   N/  \Y
 [EA] <{var:^3}>{val2:^3}?>
       N/ \Y
     [EB] [EC]
"""
    },
    # --- Style 48: Horizontal Double ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
[S]-><{var:^3}>{val1:^3}?>-N->[EA]
        |Y
        v
     <{var:^3}>{val2:^3}?>-N->[EB]
        |Y
        v
      [EC]
"""
    },
    # --- Style 49: Decorative Box ---
    {
        "difficulty": 2,
        "logic_type": "diamond",
        "template": r"""
##################
#    [Start]     #
#       |        #
#   <{var:^3}>{val:^3}?>   #
#   Y/     \N    #
#[{op1:^6}][{op2:^6}]#
#    \     /     #
#     [End]      #
##################
"""
    },
    # --- Style 50: Split Cascade ---
    {
        "difficulty": 2,
        "logic_type": "bypass",
        "template": r"""
         [Start]
            |
        <{var:^3}>{val:^3}?>
       / Yes   \ No
   [{op:^6}]     \
      |          |
      +----------+
           |
         [End]
"""
    },
    # --- Style 51: Right Side Logic ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
[Start]
  |
  +-- <{var:^3}>{val1}?> --No--> [EndA]
  |
  +-- <{var:^3}>{val2}?> --No--> [EndB]
  |
  +-- Yes --> [EndC]
"""
    },
    # --- Style 52: Center Trunk ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
       [Start]
          |
       <{var:^3}>{val1}?>
      /       \
   [EndA]    <{var:^3}>{val2}?>
             /       \
          [EndB]    [EndC]
"""
    },
    # --- Style 53: Wide Cascade ---
    {
        "difficulty": 2,
        "logic_type": "cascade",
        "template": r"""
   [Start]
     |
     v
  [{op1:^6}]
     |
     v
  [{op2:^6}]
     |
     v
   [End]
"""
    },
    # --- Style 54: Minimalist Switch ---
    {
        "difficulty": 2,
        "logic_type": "switch",
        "template": r"""
   [S]
    |
  <{var:^3}?>
 <1 <2 El
 v  v  v
[A][B][C]
"""
    },
    # --- Style 55: Heavy Frame ---
    {
        "difficulty": 2,
        "logic_type": "diamond",
        "template": r"""
   +=======+
   |[Start]|
   +===+===+
       |
   <{var:^3}>{val:^3}?>
   Y/     \N
   v       v
[{op1:^6}] [{op2:^6}]
    \     /
     \   /
     [End]
"""
    },
    # --- Style 56: Logic Gate Style ---
    {
        "difficulty": 2,
        "logic_type": "bypass",
        "template": r"""
In: [Start]
      |
    <{var:^3}>{val:^3}?> -1-> [{op:^6}]
      |0               |
      +----------------+
      |
Out:[End]
"""
    },
    # --- Style 57: Flow Down Right ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
[Start]
 |
 +-> <{var:^3}>{val1:^3}?> -N-> [EndA]
       | Y
       +-> <{var:^3}>{val2:^3}?> -N-> [EndB]
             | Y
             +-> [EndC]
"""
    },
    # --- Style 58: Vertical Stack ---
    {
        "difficulty": 2,
        "logic_type": "cascade",
        "template": r"""
   [Start]
      |
   [{op1:^6}]
      |
      |
   [{op2:^6}]
      |
    [End]
"""
    },
    # --- Style 59: Diamond Cluster ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
      [S]
       |
    <{var:^3}>{val1}?>
    N/   \Y
  [EA]  <{var:^3}>{val2}?>
        N/   \Y
      [EB]  [EC]
"""
    },
    # --- Style 60: Wide Branching ---
    {
        "difficulty": 2,
        "logic_type": "diamond",
        "template": r"""
        [Start]
           |
     +--<{var:^3}>{val:^3}?>----+
     |                |
     v                v
  [{op1:^6}]         [{op2:^6}]
     |                |
     +----------------+
             |
           [End]
"""
    },

    # ==================================================================================
    # DIFFICULTY 3: LOOPS (While, Do-While, Count, Infinite)
    # ==================================================================================

    # --- Style 61: Standard Right Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
      [Start]
         |
       [{var:^3}=0]
         |
         ↓
      <{var:^3}<{limit:^3}?>------No------> [End]
         | Yes
         ↓
       [{var:^3}+=1]
         |
         +----------←----------+
"""
    },
    # --- Style 62: Boxy While Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
         [Start]
            |
          [{var:^3}=0]
            |
            v
      +--<{var:^3}<{limit:^3}?>-----+
      | Yes          No |
      v                 v
   [{var:^3}+=1]           [End]
      |                 ^
      +-----------------+
"""
    },
    # --- Style 63: Standard Do-While ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
      [Start]
         |
       [{var:^3}={start}]
         |
         ↓ ←------------+
       [{var:^3}+=1]         |
         |              |
      <{var:^3}<{limit}?> --Yes----+
         | No
         ↓
       [End]
"""
    },
    # --- Style 64: Standard Countdown ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
      [Start]
         |
      [{var:^3}={start}]
         |
         v
      <{var:^3}>0?> --No--> [End]
         | Yes          |
         v              |
      [{var:^3}-=1]          |
         |              |
         +--------------+
"""
    },
    # --- Style 65: Compact Countdown ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
         [Start]
            |
         [{var:^3}={start}]
            |
      +---->+-----+
      |           | No
      |        <{var:^3}>0?> ---> [End]
      |           | Yes
      |           v
      +-------<- [{var:^3}-=1]
"""
    },
    # --- Style 66: Long Vertical While ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
    [Start] --> [{var:^3}=0]
                    |
            +-------+
            |
            v
         <{var:^3}<{limit}?> --No--> [End]
            | Yes           ^
            v               |
         [{var:^3}+=1]           |
            |               |
            +---------------+
"""
    },
    # --- Style 67: Left-Hand Do-While ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
       [Start]
          |
       [{var:^3}={start}]
          |
          v
          | <-------+
          v         |
       [{var:^3}+=1]     |
          |         |
       <{var:^3}<{limit}?> -Yes+
          | No
          v
        [End]
"""
    },
    # --- Style 68: Split Path Loop ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
      [Start]
         |
       [{var:^3}=0]
         |
         v <--------+
      <{var:^3}<{val:^3}?> ---+
         | Yes      | No
         v          |
    [{var:^3}+=1]        |
         |          |
         +----------+
                    |
                    v
                  [End]
"""
    },
    # --- Style 69: Square Countdown ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
   [Start] -> [{var:^3}={start}]
                  |
          +-------+
          |
          v
       <{var:^3}>0?> --No--> [End]
          | Yes           |
          v               |
       [{var:^3}-=1]           |
          |               |
          +---------------+
"""
    },
    # --- Style 70: Wide While ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
      [Start]
         |
       [{var:^3}=0]
         |
         +----> <{var:^3}< 0  ?> ----No------> [End]
                    | Yes         |
                    v             |
                  [{var:^3}+=1]        |
                    |             V
                    +-------------+
"""
    },
    # --- Style 71: Tight Do-While ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
   [S]
    |
  [{var:^3}={start}]
    |
    v<-------+
  [{var:^3}+=1]   |
    |        |
  <{var:^3}<{limit}?>-Y-+
    |N
   [E]
"""
    },
    # --- Style 72: Arrow Loop ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
      [Start]
         |
      [{var:^3}={val:^3}]
         |
         v
      /-----\
     |{var:^3}>0?| --No-> [End]
      \--|--/
         | Yes
      [{var:^3}-=1]
         |
         ↑
         |
      ---+
"""
    },
    # --- Style 73: Heavy Border Loop ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
  [Start]
     |
   [{var:^3}=0]
     |
     v
+<{var:^3}< 0 ?> + --N-> [End]
|    | Y    |
|    v      |
| [{var:^3}+=1]  |
|    |      |
^----+------^
"""
    },
    # --- Style 74: Left-Hand While ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
       [Start]
          |
        [{var:^3}=0]
          |
    +---->v
    |     |
    |  <{var:^3}<{limit}?>  
    |   /     \  
    | Yes     No 
    |  |        \    
    |[{var:^3}+=1]  [End]
    |  |
    +--+
"""
    },
    # --- Style 75: Minimalist Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
[S]
 |
[{var:^3}={start}]
 |
 v<-----------+
<{var:^3}>0?-Y->[{var:^3}-=1]
 |N  |
[E]  +
"""
    },
    # --- Style 76: Wide Do-While ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
      [Start]
         |
       [{var:^3}={start}]
         |
         v <------------------+
         |                    |
       [{var:^3}+=1]               |
         |                    |
         v                    |
      <{var:^3}<{limit}?> ---Yes---------+
         |
         v
       [End]
"""
    },
    # --- Style 77: Stacked Loop ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
   [Start]
      |
    [{var:^3}=0]
      |
      v
   +--+
   | <{var:^3}< 10?>
   |  | Y
   |  v
   | [{var:^3}+=1]
   |  |
   +--^
      | No
    [End]
"""
    },
    # --- Style 78: Zigzag Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
    [Start]
       |
    [{var:^3}={start}]
       |
    +->+--+
    |     |
    |  <{var:^3}>0? --No-> [End]
    |     | Yes
    |     v
    |  [{var:^3}-=1]
    |     |
    +-----+
"""
    },
    # --- Style 79: Flowchart Symbol Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
    (Start)
       |
    [{var:^3}={start}]
       |
       v <---+
    [{var:^3}+=1] |
       |     |
    <{var:^3}<{limit}?>-Y
       | N
     (End)
"""
    },
    # --- Style 80: Horizontal Loop ---
    {
        "difficulty": 3,
        "logic_type": "always_while",
        "template": r"""
[S]->[{var:^3}=0]-----> <{var:^3}< 5?>-N->[{var:^3}+=1 ]
            ^         Y            |
            |         |            |
            +---------+          [End]
"""
    },
    # --- Style 81: Round Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
   [Start]
      |
   [{var:^3}={start}]
      |
   +->+--+
   |     |
   |  <{var:^3}>0? -N-> [End]
   |     |Y
   |     v
   +--[{var:^3}-=1]
"""
    },
    # --- Style 82: Simple While ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
    [S]
     |
   [{var:^3}=0]
     |
     v
+-> <{var:^3}<{limit}?>-N->[E]
|    |Y
|  [{var:^3}+=1]
|    |
|    |
|    |
+----+
"""
    },
    # --- Style 83: Boxed Do-While ---
    {
        "difficulty": 3,
        "logic_type": "always_while",
        "template": r"""
   +--[Start]--+
   |           |
   | [{var:^3}= 1]  |
   +---->|     |
   |     v     |
   |  [{var:^3}+=1] |
   |     |     |
   | <{var:^3}> 0?> |
   |   /   \   |
   +--Yes   No-+
            |
          [End]
"""
    },
    # --- Style 84: Ladder Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
   [Start]
      |
    [{var:^3}=0]
      |
      v
+--><{var:^3}<{limit}?>---+
|     | Y      | N
|     v        v
|   [{var:^3}+=1]   [End]
|     |
+-----+
"""
    },
    # --- Style 85: Compact Count ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
[S]->[{var:^3}=1]
        |
        v
     +->+<-+
     |  |  |
     | <{var:^3}>0? -N-> [E]
     |  |Y |
     +- {var:^3}-=1
"""
    },
    # --- Style 86: Wide Track ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
      [Start]
         |
       [{var:^3}={start}]
         |
    +--->+----+
    |         |
    |       [{var:^3}+=1]
    |         |
    |      <{var:^3}<{limit:^3}?>
    |         | Y
    +---------+
              | N
            [End]
"""
    },
    # --- Style 87: Center Loop ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
      [Start]
         |
       [{var:^3}=0]
         |
         v
      <{var:^3}<{limit}?>
      /     \
    Yes     No
    /         \
 [{var:^3}+=1]     [End]
    |
    ^
    |
    +
"""
    },
    # --- Style 88: Right-Hand Drive ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
[Start]
  |
[{var:^3}={start}]
  |
  +-> <{var:^3}>0?> --No--> [End]
  |     | Yes
  |     v
  |  [{var:^3}-=1]
  |     |
  ------+
"""
    },
    # --- Style 89: Basic Do-While ---
    {
        "difficulty": 3,
        "logic_type": "loop_dowhile",
        "template": r"""
    [Start]
       |
    [{var:^3}={start}]
       |
       v
    [{var:^3}+=1] <-----+
       |           |
    <{var:^3}<{limit}?> --Yes-+
       | No
     [End]
"""
    },
    # --- Style 90: Full Box Loop ---
    {
        "difficulty": 3,
        "logic_type": "error",
        "template": r"""
+---------+
| [Start] |
+---+-----+
    |
  [{var:^3}=0 ]
    |
+---v
^{var:^3}< 5?+--N-> [End]
|   Y   v
|   v   |
[{var:^3}+=1]|
+---+---+
"""
    },
    
    # ==================================================================================
    # BONUS / EXTRAS (Mixture of logic types with fancy borders)
    # ==================================================================================
    
    # --- Style 91: Double Border Diamond ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
||  [Start]   ||
||     |      ||
|| <{var:^3}>{val:^3}?> ||
||  /     \   ||
[{op1:^6}]   [{op2:^6}] 
||  \     /   ||
||   [End]    ||
"""
    },
    # --- Style 92: Starry Sky ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
*  [Start]   *
*     |      *
*  <{var:^3}>{val:^3}?>*
*  |Y     \N *
* [{op:^6}] \ *
*  |       | *
*  +-------+ *
*     |      *
*   [End]    *
"""
    },
    # --- Style 93: Flower Box ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
 @@@ [Start] @@@
       |
    <{var:^3}>{val1}?>
    /     \
 [EndA]  <{var:^3}>{val2}?>
         /     \
      [EndB] [EndC]
"""
    },
    # --- Style 94: Industrial Pipe ---
    {
        "difficulty": 2,
        "logic_type": "cascade",
        "template": r"""
[Start] == [{op1:^6}] == [{op2:^6}] == [End]
"""
    },
    # --- Style 95: Cloud ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
 (  [Start]  )
       |
   <{var:^3}>{val}?>
   /       \
[{op1:^6}][{op2:^6}]
   \       /
    ( [End] )
"""
    },
    # --- Style 96: Computer Screen ---
    {
        "difficulty": 3,
        "logic_type": "loop_while",
        "template": r"""
+----------------+
| [Start]        |
|  |             |
| [{var:^3}=0]        |
|  v             |
+-><{var:^3}<{limit}?>      |
|  |Y      |N    |
| [{var:^3}+=1] +->[E]|
|  |             |
|  |             |
+--+-------------+
"""
    },
    # --- Style 97: Sticky Note ---
    {
        "difficulty": 1,
        "logic_type": "bypass",
        "template": r"""
  / [Start]    /
 /    |       /
/ <{var:^3}>{val:^3}?> /
  |Y     |N
[{op:^6}] |
  |      |
  +------+
    |
  [End]
"""
    },
    # --- Style 98: Bubbles ---
    {
        "difficulty": 2,
        "logic_type": "double_decision",
        "template": r"""
   N [Start] N
        |
     <{var:^3}>{val1}?>
     N/    \Y
  [EndA]  <{var:^3}>{val2}?>
          N/    \Y
       [EndB] [EndC]
"""
    },

    # --- Style 100: The End ---
    {
        "difficulty": 3,
        "logic_type": "loop_count",
        "template": r"""
   [Start]
      |
   [{var:^3}={start}]
      |
   +->v--+
   | <{var:^3}>0? -N-> [End]
   |  |Y 
   | [{var:^3}-=1]
   +--+
"""
    },
    # --- Style 101: Compact Horizontal Branch ---
    {
        "difficulty": 1,
        "logic_type": "diamond",
        "template": r"""
[S]-<{var:^3}>{val}?>
     |Y   |N
[{op1:^6}] [{op2:^6}]
     |    |
     +----+-[E]
"""
    },
    # --- Style 102: Vertical Zigzag ---
    {
        "difficulty": 1,
        "logic_type": "cascade",
        "template": r"""
   [Start]
     |
  [{op1:^6}]
     \
     /
  [{op2:^6}]
     |
   [End]
"""
    },
    # --- Style 103: Retry Logic (Do-While Visual) ---
    {
        "difficulty": 2,
        "logic_type": "loop_dowhile", 
        "template": r"""
    [Start]
       |
    [{var:^3}={start}]
       |
       v <----+
    [Attempt] |
       |      |
    <{var:^3}<{limit}?>-Fail
       | Success
     [End]
"""
    },
    # --- Style 104: Double Checkpoint ---
    {
        "difficulty": 2,
        "logic_type": "cascade",
        "template": r"""
[Start]->[Check1]->[{op1:^6}]->[Check2]->[{op2:^6}]->[End]
"""
    },
   
]
