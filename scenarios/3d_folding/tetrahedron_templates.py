"""
四面体 ASCII 展开图模板 (Tetrahedron Templates)
占位符: {a}, {b}, {c}, {d}
"""

TETRAHEDRON_TEMPLATES = {
    "Tet1": {
        "type": "tetrahedron",
        "template": r"""
       + - - - + - - - +
      / \     / \     /
     / {a} \ {b} / {c} \ {d} /
    /     \ /     \ / 
   + - - - + - - - +
"""
    },
    "Tet2": {
        "type": "tetrahedron",
        "template": r"""
     + - - - + - - - +
      \     / \     / \
       \ {a} / {b} \ {c} / {d} \
        \ /     \ /     \
         + - - - + - - - +
"""
    },
    "Tet3": {
        "type": "tetrahedron",
        "template": r"""
           +
          / \
         / {b} \
        /     \
       + - - - +
      / \  {a}  / \
     / {c} \   / {d} \
    /     \ /     \
   + - - - + - - - +
"""
    },
    "Tet4": {
        "type": "tetrahedron",
        "template": r"""
         + - - - + - - - +
         \  {a}  / \  {c}  /
          \   / {b} \   /
           \ /     \ /
            + - - - +
             \  {d}  /
              \   /
               \ /
                +
"""
    },
    "Tet5": {
        "type": "tetrahedron",
        "template": r"""
            + - - - +
           / \     /
          / {a} \ {b} /
         /     \ /
        + - - - +
       / \     /
      / {d} \ {c} /
     /     \ /
    + - - - +
"""
    },
    "Tet6": {
        "type": "tetrahedron",
        "template": r"""
+ - - - +
 \     / \
  \ {a} / {b} \
   \ /     \
    + - - - + 
     \     / \     
      \ {c} / {d} \   
       \ /     \ 
        + - - - +
"""
    },
    "Tet7": {
        "type": "tetrahedron",
        "template": r"""
          + 
         / \     
        / {a} \   
       /     \ 
      + - - - +
       \     / \
        \ {b} / {c} \
         \ /     \
          + - - - +
           \     /
            \ {d} /
             \ /
              +
"""
    },
    "Tet8": {
        "type": "tetrahedron",
        "template": r"""
          + 
         / \     
        / {a} \   
       /     \ 
      + - - - +
     / \     /
    / {c} \ {b} /
   /     \ /  
  + - - - +
   \     /
    \ {d} /
     \ /
      +
"""
    },
    "Tet9": {
        "type": "tetrahedron-error",
        "template": r"""
      + - - - +
     / \     /
    / {a} \ {b} /
   /     \ /
  + - - - +
   \  {c}  / \
    \   / {d} \  
     \ /     \
      + - - - +
"""
    },
    "Tet10": {
        "type": "tetrahedron-error",
        "template": r"""
      + - - - +
       \     / \
        \ {b} / {a} \
         \ /     \
          + - - - +
         / \     /
        / {d} \ {c} /
       /     \ /
      + - - - +
"""
    },
    "Tet11": {
        "type": "tetrahedron-error",
        "template": r"""
       + 
      / \
     / {a} \
    /     \
   + - - - + - - - +
    \     / \     /
     \ {b} / {c} \ {d} /
      \ /     \ /
       + - - - +
"""
    },
    "Tet12": {
        "type": "tetrahedron-error",
        "template": r"""
                  +
                 / \     
                / {a} \  
               /     \ 
      + - - - + - - - +
       \     / \     /
        \ {c} / {d} \ {e} /
         \ /     \ /
          + - - - +
"""
    },
    "Tet13": {
        "type": "tetrahedron-error",
        "template": r"""
              + - - - +
             / \     / \
            / {c} \ {a} / {b} \
           /     \ /     \
          + - - - + - - - +
           \     /
            \ {d} /
             \ /
              +
"""
    },
    "Tet14": {
        "type": "tetrahedron-error",
        "template": r"""
              + - - - +
             / \     / \
            / {c} \ {a} / {b} \
           /     \ /     \
          + - - - + - - - +
                   \     /
                    \ {d} /
                     \ /
                      +
"""
    },
}