#!/usr/bin/env python3
"""
ASCII Circuit/Flowchart Data Generator

Scenario 5: ASCII Circuit/Flowchart (logical flow connectivity)

Difficulties:
  1. path_tracing     - simple linear and branching paths
  2. circuit_break    - disconnection analysis
  3. loop_detection   - feedback loops and cycle detection

Generates 300 samples: 100 per difficulty.
"""

import json
import os
import random
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set


Coord = Tuple[int, int]  # (row, col)


@dataclass
class CircuitConfig:
    width: int = 20
    height: int = 15


class FlowchartNode:
    """Represents a node in the flowchart."""
    
    def __init__(self, name: str, node_type: str, position: Coord):
        self.name = name
        self.node_type = node_type  # 'start', 'end', 'process', 'decision'
        self.position = position
        self.connections: List[str] = []  # Connected node names
        self.conditions: Dict[str, str] = {}  # For decision nodes: condition -> target


class ASCIIFlowchart:
    """Generates and manages ASCII flowcharts."""
    
    def __init__(self, cfg: CircuitConfig):
        self.cfg = cfg
        self.nodes: Dict[str, FlowchartNode] = {}
        self.grid = [[' ' for _ in range(cfg.width)] for _ in range(cfg.height)]
    
    def add_node(self, name: str, node_type: str, position: Coord):
        """Add a node to the flowchart."""
        node = FlowchartNode(name, node_type, position)
        self.nodes[name] = node
        self._draw_node(node)
    
    def add_connection(self, from_node: str, to_node: str, condition: Optional[str] = None):
        """Add a connection between nodes."""
        if from_node in self.nodes:
            self.nodes[from_node].connections.append(to_node)
            if condition:
                self.nodes[from_node].conditions[condition] = to_node
    
    def _draw_node(self, node: FlowchartNode):
        """Draw a node on the grid."""
        r, c = node.position
        
        if node.node_type == 'start':
            self._draw_text(r, c, '[Start]')
        elif node.node_type == 'end':
            self._draw_text(r, c, f'[{node.name}]')
        elif node.node_type == 'process':
            self._draw_text(r, c, f'[{node.name}]')
        elif node.node_type == 'decision':
            self._draw_text(r, c, f'<{node.name}?>')
    
    def _draw_text(self, row: int, col: int, text: str):
        """Draw text at specified position."""
        for i, char in enumerate(text):
            if 0 <= row < self.cfg.height and 0 <= col + i < self.cfg.width:
                self.grid[row][col + i] = char
    
    def _draw_line(self, start: Coord, end: Coord, direction: str = 'auto'):
        """Draw a line between two points."""
        r1, c1 = start
        r2, c2 = end
        
        if direction == 'vertical' or (direction == 'auto' and c1 == c2):
            # Vertical line
            for r in range(min(r1, r2) + 1, max(r1, r2)):
                if 0 <= r < self.cfg.height and 0 <= c1 < self.cfg.width:
                    self.grid[r][c1] = '|'
        elif direction == 'horizontal' or (direction == 'auto' and r1 == r2):
            # Horizontal line
            for c in range(min(c1, c2) + 1, max(c1, c2)):
                if 0 <= r1 < self.cfg.height and 0 <= c < self.cfg.width:
                    self.grid[r1][c] = '-'
        
        # Draw arrow at end
        if r2 > r1:  # Downward
            if 0 <= r2 < self.cfg.height and 0 <= c2 < self.cfg.width:
                self.grid[r2][c2] = 'v'
        elif r2 < r1:  # Upward
            if 0 <= r2 < self.cfg.height and 0 <= c2 < self.cfg.width:
                self.grid[r2][c2] = '^'
        elif c2 > c1:  # Rightward
            if 0 <= r2 < self.cfg.height and 0 <= c2 < self.cfg.width:
                self.grid[r2][c2] = '>'
        elif c2 < c1:  # Leftward
            if 0 <= r2 < self.cfg.height and 0 <= c2 < self.cfg.width:
                self.grid[r2][c2] = '<'
    
    def draw_connections(self):
        """Draw all connections between nodes."""
        for node_name, node in self.nodes.items():
            for target_name in node.connections:
                if target_name in self.nodes:
                    target = self.nodes[target_name]
                    
                    # Simple connection drawing (can be enhanced)
                    start_r, start_c = node.position
                    end_r, end_c = target.position
                    
                    # Adjust for node size
                    if node.node_type == 'decision':
                        start_r += 1
                        start_c += len(f'<{node.name}?>') // 2
                    else:
                        start_r += 1
                        start_c += len(f'[{node.name}]') // 2
                    
                    end_c += len(f'[{target.name}]') // 2
                    
                    self._draw_line((start_r, start_c), (end_r - 1, end_c))
    
    def to_ascii(self) -> List[str]:
        """Convert flowchart to ASCII representation."""
        return [''.join(row).rstrip() for row in self.grid]
    
    def find_path(self, start: str, condition_values: Dict[str, bool]) -> List[str]:
        """Find path through flowchart given condition values."""
        path = []
        current = start
        visited = set()
        
        while current and current not in visited:
            visited.add(current)
            path.append(current)
            
            if current not in self.nodes:
                break
            
            node = self.nodes[current]
            
            if node.node_type == 'end':
                break
            elif node.node_type == 'decision':
                # Check conditions
                next_node = None
                for condition, target in node.conditions.items():
                    if condition in condition_values:
                        if condition_values[condition]:
                            if condition.lower() in ['yes', 'true', '1']:
                                next_node = target
                        else:
                            if condition.lower() in ['no', 'false', '0']:
                                next_node = target
                
                if not next_node and node.connections:
                    next_node = node.connections[0]
                
                current = next_node
            else:
                # Process or start node
                current = node.connections[0] if node.connections else None
        
        return path
    
    def has_cycle(self) -> bool:
        """Check if flowchart has cycles."""
        visited = set()
        rec_stack = set()
        
        def dfs(node_name: str) -> bool:
            if node_name in rec_stack:
                return True
            if node_name in visited:
                return False
            
            visited.add(node_name)
            rec_stack.add(node_name)
            
            if node_name in self.nodes:
                for neighbor in self.nodes[node_name].connections:
                    if dfs(neighbor):
                        return True
            
            rec_stack.remove(node_name)
            return False
        
        for node_name in self.nodes:
            if node_name not in visited:
                if dfs(node_name):
                    return True
        
        return False
    
    def is_reachable(self, start: str, target: str, broken_connections: Set[Tuple[str, str]] = None) -> bool:
        """Check if target is reachable from start, optionally with broken connections."""
        if broken_connections is None:
            broken_connections = set()
        
        visited = set()
        queue = [start]
        
        while queue:
            current = queue.pop(0)
            if current == target:
                return True
            
            if current in visited or current not in self.nodes:
                continue
            
            visited.add(current)
            
            for neighbor in self.nodes[current].connections:
                if (current, neighbor) not in broken_connections:
                    queue.append(neighbor)
        
        return False


class ASCIICircuitGenerator:
    """Generates ASCII circuit/flowchart puzzles."""
    
    def __init__(self, cfg: CircuitConfig = CircuitConfig()):
        self.cfg = cfg
    
    # ---------- Difficulty 1: Path Tracing ----------
    
    def _generate_path_tracing(self, sample_id: int) -> Dict:
        """Generate simple path tracing task."""
        flowchart = ASCIIFlowchart(self.cfg)
        
        # Create simple branching flowchart
        flowchart.add_node('Start', 'start', (1, 5))
        flowchart.add_node('Check', 'decision', (3, 4))
        flowchart.add_node('EndA', 'end', (5, 1))
        flowchart.add_node('EndB', 'end', (5, 8))
        
        # Add connections
        flowchart.add_connection('Start', 'Check')
        flowchart.add_connection('Check', 'EndA', 'no')
        flowchart.add_connection('Check', 'EndB', 'yes')
        
        flowchart.nodes['Check'].conditions = {'no': 'EndA', 'yes': 'EndB'}
        
        flowchart.draw_connections()
        
        # Generate question
        condition_value = random.choice([True, False])
        condition_text = "True" if condition_value else "False"
        expected_end = "EndB" if condition_value else "EndA"
        
        question = (
            f"In this flowchart, if the condition at 'Check' evaluates to {condition_text}, "
            f"which end node will be reached? Answer with the node name (e.g., 'EndA' or 'EndB')."
        )
        
        return {
            "id": f"ascii_circuit_{sample_id:03d}",
            "difficulty": 1,
            "flowchart": flowchart.to_ascii(),
            "questions": [{
                "type": "path_tracing",
                "question": question,
                "answer": expected_end,
                "meta": {
                    "condition_value": condition_value,
                    "expected_path": flowchart.find_path('Start', {'Check': condition_value})
                }
            }]
        }
    
    # ---------- Difficulty 2: Circuit Break ----------
    
    def _generate_circuit_break(self, sample_id: int) -> Dict:
        """Generate circuit break analysis task."""
        flowchart = ASCIIFlowchart(self.cfg)
        
        # Create flowchart with multiple paths
        flowchart.add_node('Start', 'start', (1, 5))
        flowchart.add_node('Process1', 'process', (3, 2))
        flowchart.add_node('Process2', 'process', (3, 8))
        flowchart.add_node('Merge', 'process', (5, 5))
        flowchart.add_node('End', 'end', (7, 5))
        
        # Add connections
        flowchart.add_connection('Start', 'Process1')
        flowchart.add_connection('Start', 'Process2')
        flowchart.add_connection('Process1', 'Merge')
        flowchart.add_connection('Process2', 'Merge')
        flowchart.add_connection('Merge', 'End')
        
        flowchart.draw_connections()
        
        # Choose a connection to break
        break_options = [('Process1', 'Merge'), ('Process2', 'Merge'), ('Merge', 'End')]
        broken_connection = random.choice(break_options)
        
        # Check if End is still reachable
        still_reachable = flowchart.is_reachable('Start', 'End', {broken_connection})
        
        question = (
            f"If the connection between '{broken_connection[0]}' and '{broken_connection[1]}' "
            f"is broken, can you still reach the 'End' node from 'Start'? "
            f"Answer 'yes' or 'no'."
        )
        
        return {
            "id": f"ascii_circuit_{sample_id:03d}",
            "difficulty": 2,
            "flowchart": flowchart.to_ascii(),
            "questions": [{
                "type": "circuit_break",
                "question": question,
                "answer": "yes" if still_reachable else "no",
                "meta": {
                    "broken_connection": broken_connection,
                    "still_reachable": still_reachable
                }
            }]
        }
    
    # ---------- Difficulty 3: Loop Detection ----------
    
    def _generate_loop_detection(self, sample_id: int) -> Dict:
        """Generate loop detection task."""
        flowchart = ASCIIFlowchart(self.cfg)
        
        # Create flowchart with potential loop
        has_loop = random.choice([True, False])
        
        flowchart.add_node('Start', 'start', (1, 5))
        flowchart.add_node('Process1', 'process', (3, 5))
        flowchart.add_node('Check', 'decision', (5, 4))
        flowchart.add_node('Process2', 'process', (7, 2))
        flowchart.add_node('End', 'end', (9, 5))
        
        # Add basic connections
        flowchart.add_connection('Start', 'Process1')
        flowchart.add_connection('Process1', 'Check')
        flowchart.add_connection('Check', 'Process2', 'yes')
        flowchart.add_connection('Check', 'End', 'no')
        
        if has_loop:
            # Create feedback loop
            flowchart.add_connection('Process2', 'Process1')  # Loop back
        else:
            # No loop
            flowchart.add_connection('Process2', 'End')
        
        flowchart.nodes['Check'].conditions = {'yes': 'Process2', 'no': 'End'}
        
        flowchart.draw_connections()
        
        # Verify loop detection
        detected_loop = flowchart.has_cycle()
        
        question = (
            f"Does this flowchart contain a feedback loop (cycle)? "
            f"A loop exists if you can follow the arrows and return to a node you've already visited. "
            f"Answer 'yes' or 'no'."
        )
        
        return {
            "id": f"ascii_circuit_{sample_id:03d}",
            "difficulty": 3,
            "flowchart": flowchart.to_ascii(),
            "questions": [{
                "type": "loop_detection",
                "question": question,
                "answer": "yes" if detected_loop else "no",
                "meta": {
                    "has_loop": has_loop,
                    "detected_loop": detected_loop
                }
            }]
        }
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        sample_id = 1
        
        # Difficulty 1: Path tracing
        for _ in range(per_difficulty):
            samples.append(self._generate_path_tracing(sample_id))
            sample_id += 1
        
        # Difficulty 2: Circuit break
        for _ in range(per_difficulty):
            samples.append(self._generate_circuit_break(sample_id))
            sample_id += 1
        
        # Difficulty 3: Loop detection
        for _ in range(per_difficulty):
            samples.append(self._generate_loop_detection(sample_id))
            sample_id += 1
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/ascii_circuit") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_circuit_dataset.json")
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dataset, f, ensure_ascii=False, indent=2)
        
        print(f"Dataset saved to {path}")
        print(f"Total samples: {len(dataset)}")
        
        # Statistics
        diff_counts = {}
        qtype_counts = {}
        
        for sample in dataset:
            d = sample["difficulty"]
            diff_counts[d] = diff_counts.get(d, 0) + 1
            
            for q in sample["questions"]:
                t = q["type"]
                qtype_counts[t] = qtype_counts.get(t, 0) + 1
        
        print("\n=== Difficulty distribution ===")
        for d, c in sorted(diff_counts.items()):
            print(f"  {d}: {c}")
        
        print("=== Question type distribution ===")
        for t, c in qtype_counts.items():
            print(f"  {t}: {c}")
        
        return path


if __name__ == "__main__":
    gen = ASCIICircuitGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        if d == 1:
            sample = gen._generate_path_tracing(d)
        elif d == 2:
            sample = gen._generate_circuit_break(d)
        else:
            sample = gen._generate_loop_detection(d)
        
        print(f"=== Difficulty {d} sample ===")
        print("Flowchart:")
        for line in sample["flowchart"]:
            print(line)
        print("Q:", sample["questions"][0]["question"])
        print("A:", sample["questions"][0]["answer"])
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
