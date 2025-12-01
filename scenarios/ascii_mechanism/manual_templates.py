"""
Visual Templates for ASCII Mechanism.
Using visual representations of gears (*), belts (=), and shafts (+).

Legend:
- Gear: Circle/Octagon made of '*'
- Mesh: Adjacent gears touching '*'
- Belt: '=' connecting gears
- Shaft: '+' connecting centers (or implicit)
"""

TEMPLATES = [
    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* E *  * C *
*   *  *   *
 *v*    *v*
 *^*    *^*    ***
*   *  *   *  *   *
* A *><* B *><* D *
*   *  *   *  *   *
 ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* A *><* B *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b'],
        "connections": [('a', 'b', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* B *><* A *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* D *  * C *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* B *><* A *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* B *
*   *
 *v*
 *^*
*   *
* A *
*   *
 *v*
 *^*
*   *
* C *
*   *
 ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
 ***    *^* == ***
*   *  *   *  *   *
* D *><* B *  * A *
*   *  *   *  *   *
 ***    *v* == ***
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * C *
              *   *
               *v*
 ***    *** == *^*
*   *  *   *  *   *
* E *><* B *  * A *
*   *  *   *  *   *
 ***    *v* == ***
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* E *  * B *
*   *  *   *
 *v*    *v*
 *^* == *^*
*   *  *   *
* D *  * A *
*   *  *   *
 *** == *v*
        *^*
       *   *
       * C *
       *   *
        *v*
 *** == *^*
*   *  *   *
* G *  * F *
*   *  *   *
 *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'belt'), ('d', 'e', 'mesh'), ('c', 'f', 'mesh'), ('f', 'g', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * A *
       *   *
        *v*
        *^*
       *   *
       * B *
       *   *
        *v*
 *** == *^*
*   *  *   *
* E *  * C *
*   *  *   *
 *** == *v*
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('c', 'e', 'belt')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * H *
       *   *
        *v*
        *^*    ***
       *   *  *   *
       * C *><* D *
       *   *  *   *
        *v*    ***
 *** == *^* == ***
*   *  *   *  *   *
* A *  * B *  * F *
*   *  *   *  *   *
 *** == *v* == *v*
        *^*    *^*
       *   *  *   *
       * E *  * G *
       *   *  *   *
        ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('b', 'f', 'belt'), ('f', 'g', 'mesh'), ('c', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * C *
       *   *
        *v*
 ***    *^* == ***
*   *  *   *  *   *
* A *><* B *  * D *
*   *  *   *  *   *
 ***    *** == ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***    ***    ***
       *   *  *   *  *   *
       * A *><* C *><* E *
       *   *  *   *  *   *
        *v*    ***    ***
 ***    *^*
*   *  *   *
* D *><* B *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('c', 'e', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* A *
*   *
 *v*
 *^*
*   *
* B *
*   *
 ***
""",
        "gears": ['a', 'b'],
        "connections": [('a', 'b', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* B *
*   *
 *v*
 *^*    ***
*   *  *   *
* A *><* C *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* A *><* B *
*   *  *   *
 *v*    ***
 *^*
*   *
* C *
*   *
 ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* A *><* B *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 *** == ***
*   *  *   *
* F *  * E *
*   *  *   *
 *** == *v*
        *^*    ***
       *   *  *   *
       * A *><* B *
       *   *  *   *
        *v*    *v*
        *^*    *^*
       *   *  *   *
       * C *  * D *
       *   *  *   *
        ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh'), ('e', 'f', 'belt')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * G *
       *   *
        *v*
        *^*
       *   *
       * F *
       *   *
        *v*
 ***    *^*
*   *  *   *
* H *  * D *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* B *><* A *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * C *
       *   *
        *v*
        *^*
       *   *
       * E *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('c', 'e', 'mesh'), ('d', 'f', 'mesh'), ('f', 'g', 'mesh'), ('b', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * F *
              *   *
               *v*
               *^*
              *   *
              * E *
              *   *
               *v*
 ***    ***    *^*
*   *  *   *  *   *
* C *><* A *><* B *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('b', 'e', 'mesh'), ('e', 'f', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * H *
              *   *
               *v*
        ***    *^*
       *   *  *   *
       * B *><* E *
       *   *  *   *
        *v*    ***
        *^*
       *   *
       * A *
       *   *
        *v*
        *^*
       *   *
       * C *
       *   *
        *v*
        *^*
       *   *
       * D *
       *   *
        *v*
 ***    *^*
*   *  *   *
* G *><* F *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('d', 'f', 'mesh'), ('f', 'g', 'mesh'), ('e', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* A *
*   *
 *v*
 *^*    ***    ***
*   *  *   *  *   *
* B *><* C *><* D *
*   *  *   *  *   *
 ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 *** == ***    ***
*   *  *   *  *   *
* E *  * B *><* A *
*   *  *   *  *   *
 *** == ***    *v*
        ***    *^*    ***
       *   *  *   *  *   *
       * F *><* C *><* D *
       *   *  *   *  *   *
        ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'belt'), ('c', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* D *
*   *
 *v*
 *^*
*   *
* A *
*   *
 *v*
 *^* == ***
*   *  *   *
* B *  * E *
*   *  *   *
 *v* == ***
 *^*
*   *
* C *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('b', 'e', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***    ***
*   *  *   *  *   *
* C *><* B *><* A *
*   *  *   *  *   *
 ***    ***    *v*
               *^*
              *   *
              * D *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * F *
              *   *
               *v*
 *** == ***    *^*
*   *  *   *  *   *
* G *  * C *  * D *
*   *  *   *  *   *
 *** == *v*    *v*
 ***    *^* == *^*
*   *  *   *  *   *
* E *><* A *  * B *
*   *  *   *  *   *
 ***    *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh'), ('d', 'f', 'mesh'), ('c', 'g', 'belt')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* A *
*   *
 *v*
 *^*
*   *
* B *
*   *
 *v*
 *^*
*   *
* C *
*   *
 ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* B *><* A *
*   *  *   *
 *v*    ***
 *^*
*   *
* C *
*   *
 ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* G *  * C *
*   *  *   *
 *v*    *v*
 *^*    *^*    ***
*   *  *   *  *   *
* A *><* B *><* E *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * D *
       *   *
        *v*
        *^*
       *   *
       * F *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh'), ('d', 'f', 'mesh'), ('a', 'g', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 *** == ***
*   *  *   *
* E *  * A *
*   *  *   *
 *** == *v*
 ***    *^*    ***
*   *  *   *  *   *
* C *><* B *><* F *
*   *  *   *  *   *
 *v*    *v*    ***
 *^*    *^*
*   *  *   *
* G *  * D *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'belt'), ('b', 'f', 'mesh'), ('c', 'g', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* A *
*   *
 *v*
 *^* == ***
*   *  *   *
* B *  * C *
*   *  *   *
 *v* == ***
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * F *  * D *
       *   *  *   *
        *v*    *v*
 ***    *^* == *^*    ***
*   *  *   *  *   *  *   *
* B *><* A *  * C *><* G *
*   *  *   *  *   *  *   *
 ***    *** == *v*    ***
               *^*
              *   *
              * E *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'belt'), ('c', 'd', 'mesh'), ('c', 'e', 'mesh'), ('a', 'f', 'mesh'), ('c', 'g', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* D *
*   *
 *v*
 *^*
*   *
* B *
*   *
 *v*
 *^*    ***
*   *  *   *
* A *><* C *
*   *  *   *
 *v*    ***
 *^*
*   *
* E *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***    ***
*   *  *   *  *   *
* D *><* B *><* A *
*   *  *   *  *   *
 ***    ***    *v*
               *^*
              *   *
              * C *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* C *
*   *
 *v*
 *^*    ***
*   *  *   *
* A *><* B *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * D *><* E *
       *   *  *   *
        *v*    ***
 ***    *^* == ***
*   *  *   *  *   *
* C *><* A *  * B *
*   *  *   *  *   *
 ***    *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('d', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * C *
              *   *
               *v*
 ***    ***    *^*    ***
*   *  *   *  *   *  *   *
* D *><* A *><* B *><* E *
*   *  *   *  *   *  *   *
 ***    ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 *** == ***
*   *  *   *
* A *  * B *
*   *  *   *
 *** == ***
""",
        "gears": ['a', 'b'],
        "connections": [('a', 'b', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * C *
       *   *
        *v*
 *** == *^* == ***
*   *  *   *  *   *
* D *  * A *  * B *
*   *  *   *  *   *
 *** == *** == ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('a', 'd', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    *** == ***    ***
*   *  *   *  *   *  *   *
* E *><* B *  * C *><* F *
*   *  *   *  *   *  *   *
 ***    *v* == ***    ***
 ***    *^*
*   *  *   *
* D *><* A *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('a', 'd', 'mesh'), ('b', 'e', 'mesh'), ('c', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***    ***
              *   *  *   *
              * D *><* E *
              *   *  *   *
               *v*    ***
 ***    ***    *^*
*   *  *   *  *   *
* B *><* A *><* C *
*   *  *   *  *   *
 ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('d', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* C *  * D *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* A *><* B *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * E *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* A *><* C *
*   *  *   *
 *v*    ***
 *^* == ***
*   *  *   *
* B *  * D *
*   *  *   *
 *** == ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * F *
       *   *
        *v*
        *^*
       *   *
       * D *
       *   *
        *v*
 ***    *^* == ***
*   *  *   *  *   *
* B *><* A *  * E *
*   *  *   *  *   *
 ***    *v* == ***
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('a', 'e', 'belt'), ('d', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * B *
       *   *
        *v*
 ***    *^*    ***
*   *  *   *  *   *
* C *><* A *><* E *
*   *  *   *  *   *
 *v*    *v*    ***
 *^*    *^*
*   *  *   *
* F *  * D *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('a', 'e', 'mesh'), ('c', 'f', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* B *><* A *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b'],
        "connections": [('a', 'b', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***
*   *
* G *
*   *
 *v*
 *^*
*   *
* C *
*   *
 *v*
 *^*    ***
*   *  *   *
* B *><* A *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* E *  * D *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * F *
       *   *
        *v*
        *^*
       *   *
       * H *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('b', 'e', 'mesh'), ('d', 'f', 'mesh'), ('c', 'g', 'mesh'), ('f', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* A *
*   *
 *v*
 *^* == ***
*   *  *   *
* B *  * C *
*   *  *   *
 *** == *v*
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('c', 'd', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***
*   *
* H *
*   *
 *v*
 *^*    ***    ***
*   *  *   *  *   *
* G *><* A *><* C *
*   *  *   *  *   *
 ***    *v*    ***
 ***    *^*
*   *  *   *
* D *><* B *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* E *  * F *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('d', 'e', 'mesh'), ('b', 'f', 'mesh'), ('a', 'g', 'mesh'), ('g', 'h', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * G *><* D *
       *   *  *   *
        ***    *v*
 *** == *** == *^*    ***
*   *  *   *  *   *  *   *
* F *  * E *  * B *><* A *
*   *  *   *  *   *  *   *
 *** == *** == *v*    ***
        ***    *^*
       *   *  *   *
       * H *><* C *
       *   *  *   *
        ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'belt'), ('e', 'f', 'belt'), ('d', 'g', 'mesh'), ('c', 'h', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* C *><* F *
*   *  *   *
 *v*    ***
 *^*    ***    ***
*   *  *   *  *   *
* B *><* A *><* G *
*   *  *   *  *   *
 *v*    ***    ***
 *^*    ***    ***
*   *  *   *  *   *
* D *><* E *><* H *
*   *  *   *  *   *
 ***    ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('d', 'e', 'mesh'), ('c', 'f', 'mesh'), ('a', 'g', 'mesh'), ('e', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* B *><* D *
*   *  *   *
 *v*    ***
 *^*    ***
*   *  *   *
* A *><* C *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
 *** == *^*
*   *  *   *
* A *  * B *
*   *  *   *
 *v* == ***
 *^*
*   *
* C *
*   *
 *v*
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * D *
              *   *
               *v*
 *** == ***    *^*
*   *  *   *  *   *
* C *  * A *><* B *
*   *  *   *  *   *
 *** == ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'belt'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* C *
*   *
 *v*
 *^*
*   *
* A *
*   *
 *v*
 *^* == ***
*   *  *   *
* B *  * D *
*   *  *   *
 *** == ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'belt')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * F *
              *   *
               *v*
 ***    ***    *^*    ***    ***
*   *  *   *  *   *  *   *  *   *
* G *><* D *><* B *><* A *><* C *
*   *  *   *  *   *  *   *  *   *
 ***    ***    ***    *v*    *v*
                      *^*    *^*
                     *   *  *   *
                     * E *  * H *
                     *   *  *   *
                      ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh'), ('b', 'f', 'mesh'), ('d', 'g', 'mesh'), ('c', 'h', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 ***
*   *
* B *
*   *
 *v*
 *^*
*   *
* A *
*   *
 ***
""",
        "gears": ['a', 'b'],
        "connections": [('a', 'b', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* F *
*   *
 *v*
 *^*    ***    ***
*   *  *   *  *   *
* D *><* A *><* B *
*   *  *   *  *   *
 ***    ***    *v*
               *^* == ***
              *   *  *   *
              * C *  * E *
              *   *  *   *
               *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('c', 'e', 'belt'), ('d', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * A *
       *   *
        *v*
 ***    *^*
*   *  *   *
* C *><* B *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* D *  * F *
*   *  *   *
 *v*    ***
 *^*
*   *
* E *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('d', 'e', 'mesh'), ('b', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * F *
       *   *
        *v*
 *** == *^* == ***
*   *  *   *  *   *
* B *  * A *  * C *
*   *  *   *  *   *
 *** == *v* == *v*
        *^*    *^*
       *   *  *   *
       * E *  * D *
       *   *  *   *
        ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'belt'), ('c', 'd', 'mesh'), ('a', 'e', 'mesh'), ('a', 'f', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * G *
              *   *
               *v*
        ***    *^*
       *   *  *   *
       * C *><* F *
       *   *  *   *
        *v*    ***
 *** == *^*    ***    ***
*   *  *   *  *   *  *   *
* A *  * B *><* D *><* H *
*   *  *   *  *   *  *   *
 *** == ***    *v*    ***
               *^*
              *   *
              * E *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('d', 'e', 'mesh'), ('c', 'f', 'mesh'), ('f', 'g', 'mesh'), ('d', 'h', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * G *
       *   *
        *v*
 ***    *^* == ***
*   *  *   *  *   *
* D *><* F *  * H *
*   *  *   *  *   *
 *v*    *** == ***
 *^* == ***    ***
*   *  *   *  *   *
* C *  * B *><* E *
*   *  *   *  *   *
 *** == *v*    ***
        *^*
       *   *
       * A *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('d', 'f', 'mesh'), ('f', 'g', 'mesh'), ('f', 'h', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***    ***
*   *  *   *  *   *
* E *><* C *><* D *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * B *
       *   *
        *v*
        *^*
       *   *
       * A *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('c', 'e', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * H *
              *   *
               *v*
        ***    *^*
       *   *  *   *
       * E *><* G *
       *   *  *   *
        *v*    ***
        *^*
       *   *
       * D *
       *   *
        *v*
 *** == *^*    ***
*   *  *   *  *   *
* F *  * B *><* C *
*   *  *   *  *   *
 *** == *v*    ***
        *^*
       *   *
       * A *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('d', 'e', 'mesh'), ('b', 'f', 'belt'), ('e', 'g', 'mesh'), ('g', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * B *><* E *
       *   *  *   *
        *v*    ***
        *^*
       *   *
       * A *
       *   *
        *v*
 ***    *^*
*   *  *   *
* D *><* C *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* C *
*   *
 *v*
 *^* == ***
*   *  *   *
* B *  * D *
*   *  *   *
 *v* == ***
 *^*
*   *
* A *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
        *^*
       *   *
       * D *
       *   *
        *v*
        *^*
       *   *
       * C *
       *   *
        *v*
 *** == *^*
*   *  *   *
* A *  * B *
*   *  *   *
 *v* == ***
 *^*
*   *
* F *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('d', 'e', 'mesh'), ('a', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * B *
       *   *
        *v*
 ***    *^*
*   *  *   *
* D *><* A *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 *** == ***
*   *  *   *
* C *  * B *
*   *  *   *
 *** == *v*
        *^*
       *   *
       * A *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * H *
       *   *
        *v*
 ***    *^*    ***
*   *  *   *  *   *
* E *  * F *  * G *
*   *  *   *  *   *
 *v*    *v*    *v*
 *^* == *^*    *^*
*   *  *   *  *   *
* C *  * A *><* B *
*   *  *   *  *   *
 *** == *v*    ***
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'belt'), ('a', 'd', 'mesh'), ('c', 'e', 'mesh'), ('a', 'f', 'mesh'), ('b', 'g', 'mesh'), ('f', 'h', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
 *** == *^*    ***
*   *  *   *  *   *
* A *  * B *><* D *
*   *  *   *  *   *
 *v* == *v*    ***
 *^*    *^*
*   *  *   *
* C *  * F *
*   *  *   *
 *v*    ***
 *^*
*   *
* G *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh'), ('b', 'f', 'mesh'), ('c', 'g', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * D *
       *   *
        *v*
 ***    *^*    ***
*   *  *   *  *   *
* A *><* B *><* G *
*   *  *   *  *   *
 *v*    *v*    ***
 *^*    *^*
*   *  *   *
* F *  * C *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * E *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('c', 'e', 'mesh'), ('a', 'f', 'mesh'), ('b', 'g', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * D *
       *   *
        *v*
 ***    *^*    ***
*   *  *   *  *   *
* B *><* A *><* C *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * E *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('a', 'e', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
 *** == *** == ***
*   *  *   *  *   *
* C *  * A *  * B *
*   *  *   *  *   *
 *** == *** == ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * F *
       *   *
        *v*
 ***    *^*
*   *  *   *
* A *><* C *
*   *  *   *
 *v*    ***
 *^*    ***
*   *  *   *
* B *><* E *
*   *  *   *
 *v*    ***
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh'), ('c', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***    ***
*   *  *   *  *   *
* B *><* A *><* F *
*   *  *   *  *   *
 *v*    *v*    ***
 *^*    *^*
*   *  *   *
* E *  * C *
*   *  *   *
 ***    *v*
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('a', 'f', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
 ***
*   *
* E *
*   *
 *v*
 *^*
*   *
* D *
*   *
 *v*
 *^*
*   *
* A *
*   *
 *v*
 *^*    ***    ***
*   *  *   *  *   *
* B *><* C *><* G *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * F *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('d', 'e', 'mesh'), ('c', 'f', 'mesh'), ('c', 'g', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    *** == ***
*   *  *   *  *   *
* C *><* B *  * A *
*   *  *   *  *   *
 *v*    *** == ***
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * G *
              *   *
               *v*
        ***    *^*
       *   *  *   *
       * A *><* B *
       *   *  *   *
        *v*    *v*
 ***    *^*    *^*
*   *  *   *  *   *
* D *><* C *  * E *
*   *  *   *  *   *
 *v*    ***    ***
 *^*
*   *
* F *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('d', 'f', 'mesh'), ('b', 'g', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        *** == ***
       *   *  *   *
       * C *  * G *
       *   *  *   *
        *v* == ***
 ***    *^*    ***
*   *  *   *  *   *
* F *><* A *><* B *
*   *  *   *  *   *
 ***    ***    *v*
        *** == *^*
       *   *  *   *
       * E *  * D *
       *   *  *   *
        *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('d', 'e', 'belt'), ('a', 'f', 'mesh'), ('c', 'g', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    *** == ***
*   *  *   *  *   *
* E *  * B *  * C *
*   *  *   *  *   *
 *v*    *v* == ***
 *^* == *^*
*   *  *   *
* D *  * A *
*   *  *   *
 *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('a', 'd', 'belt'), ('d', 'e', 'mesh')]
    },

    {
        "difficulty": 1,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * C *
       *   *
        *v*
 ***    *^*
*   *  *   *
* A *><* B *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * B *
       *   *
        *v*
 ***    *^*    ***
*   *  *   *  *   *
* E *><* A *><* C *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('a', 'e', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
                      ***
                     *   *
                     * C *
                     *   *
                      *v*
 ***    *** == ***    *^*    ***
*   *  *   *  *   *  *   *  *   *
* G *><* F *  * D *><* B *><* H *
*   *  *   *  *   *  *   *  *   *
 ***    *** == ***    *v*    ***
                      *^*
                     *   *
                     * A *
                     *   *
                      *v*
                      *^*
                     *   *
                     * E *
                     *   *
                      ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh'), ('d', 'f', 'belt'), ('f', 'g', 'mesh'), ('b', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* D *
*   *
 *v*
 *^* == ***    ***
*   *  *   *  *   *
* C *  * A *><* B *
*   *  *   *  *   *
 *** == ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'belt'), ('c', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * D *
              *   *
               *v*
 ***    *** == *^*
*   *  *   *  *   *
* E *><* B *  * A *
*   *  *   *  *   *
 ***    *v* == ***
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
 *** == *^*    ***
*   *  *   *  *   *
* C *  * B *><* A *
*   *  *   *  *   *
 *v* == *v*    ***
 *^*    *^*
*   *  *   *
* D *  * F *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'belt'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('b', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * A *  * F *
       *   *  *   *
        *v*    *v*
 ***    *^*    *^*
*   *  *   *  *   *
* C *><* B *><* E *
*   *  *   *  *   *
 ***    *v*    ***
        *^*
       *   *
       * D *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh'), ('e', 'f', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***
*   *
* E *
*   *
 *v*
 *^* == ***    ***
*   *  *   *  *   *
* B *  * A *><* C *
*   *  *   *  *   *
 *v* == ***    ***
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * D *
       *   *
        *v*
        *^*    ***
       *   *  *   *
       * C *><* A *
       *   *  *   *
        ***    *v*
 ***    *** == *^*
*   *  *   *  *   *
* F *><* E *  * B *
*   *  *   *  *   *
 ***    *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'belt'), ('e', 'f', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * H *
       *   *
        *v*
        *^* == ***
       *   *  *   *
       * F *  * E *
       *   *  *   *
        *** == *v*
 ***    *** == *^*
*   *  *   *  *   *
* G *><* A *  * B *
*   *  *   *  *   *
 ***    *v* == ***
        *^*    ***
       *   *  *   *
       * C *><* D *
       *   *  *   *
        ***    ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh'), ('e', 'f', 'belt'), ('a', 'g', 'mesh'), ('f', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* C *><* D *
*   *  *   *
 *v*    ***
 *^*    ***
*   *  *   *
* B *><* A *
*   *  *   *
 *v*    ***
 *^*
*   *
* E *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'mesh'), ('b', 'e', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * D *
              *   *
               *v*
        *** == *^*    ***
       *   *  *   *  *   *
       * E *  * A *><* B *
       *   *  *   *  *   *
        *** == *v*    ***
 ***    ***    *^*
*   *  *   *  *   *
* H *><* G *><* C *
*   *  *   *  *   *
 ***    ***    *v*
               *^*
              *   *
              * F *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('a', 'e', 'belt'), ('c', 'f', 'mesh'), ('c', 'g', 'mesh'), ('g', 'h', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***    ***
       *   *  *   *
       * F *><* A *
       *   *  *   *
        ***    *v*
 ***    ***    *^* == ***
*   *  *   *  *   *  *   *
* E *><* C *><* B *  * G *
*   *  *   *  *   *  *   *
 ***    ***    *v* == ***
               *^*
              *   *
              * D *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('b', 'd', 'mesh'), ('c', 'e', 'mesh'), ('a', 'f', 'mesh'), ('b', 'g', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***
*   *  *   *
* A *><* C *
*   *  *   *
 *v*    *v*
 *^*    *^*
*   *  *   *
* B *  * D *
*   *  *   *
 ***    ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('c', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    *** == ***
*   *  *   *  *   *
* B *><* A *  * C *
*   *  *   *  *   *
 *v*    *** == ***
 *^*
*   *
* D *
*   *
 ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'belt'), ('b', 'd', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    ***    ***
*   *  *   *  *   *
* D *><* A *><* B *
*   *  *   *  *   *
 ***    ***    *v*
               *^*
              *   *
              * C *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('a', 'd', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
               ***
              *   *
              * C *
              *   *
               *v*
 *** == ***    *^* == ***
*   *  *   *  *   *  *   *
* F *  * B *><* A *  * G *
*   *  *   *  *   *  *   *
 *** == ***    *v* == ***
               *^*
              *   *
              * D *
              *   *
               *v*
               *^*
              *   *
              * E *
              *   *
               ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('a', 'd', 'mesh'), ('d', 'e', 'mesh'), ('b', 'f', 'belt'), ('a', 'g', 'belt')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * E *
       *   *
        *v*
        *^*    ***
       *   *  *   *
       * A *><* B *
       *   *  *   *
        ***    *v*
 ***    *** == *^*
*   *  *   *  *   *
* F *><* D *  * C *
*   *  *   *  *   *
 ***    *** == ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f'],
        "connections": [('a', 'b', 'mesh'), ('b', 'c', 'mesh'), ('c', 'd', 'belt'), ('a', 'e', 'mesh'), ('d', 'f', 'mesh')]
    },

    {
        "difficulty": 3,
        "type": "generated",
        "template": r"""
        ***
       *   *
       * G *
       *   *
        *v*
        *^*    ***
       *   *  *   *
       * A *><* C *
       *   *  *   *
        *v*    *v*
 ***    *^*    *^*    ***
*   *  *   *  *   *  *   *
* D *><* B *  * E *><* F *
*   *  *   *  *   *  *   *
 ***    *v*    ***    ***
        *^*
       *   *
       * H *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
        "connections": [('a', 'b', 'mesh'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('c', 'e', 'mesh'), ('e', 'f', 'mesh'), ('a', 'g', 'mesh'), ('b', 'h', 'mesh')]
    },

    {
        "difficulty": 2,
        "type": "generated",
        "template": r"""
 ***    *** == ***    ***
*   *  *   *  *   *  *   *
* E *><* A *  * B *><* D *
*   *  *   *  *   *  *   *
 ***    *v* == ***    ***
        *^*
       *   *
       * C *
       *   *
        ***
""",
        "gears": ['a', 'b', 'c', 'd', 'e'],
        "connections": [('a', 'b', 'belt'), ('a', 'c', 'mesh'), ('b', 'd', 'mesh'), ('a', 'e', 'mesh')]
    },

]
