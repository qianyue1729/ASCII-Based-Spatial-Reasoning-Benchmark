#!/usr/bin/env python3
"""
ASCII Mechanism Data Generator

Scenario 8: ASCII Mechanism (mechanical transmission & causal chains)

Difficulties:
  1. simple_chain      - linear gear chains with 2-4 gears
  2. branched_system   - systems with multiple paths and branches
  3. complex_network   - complex networks with potential jams/conflicts

Tests understanding of rotation direction propagation and mechanical causality.
Focuses on parity checking and causal chain reasoning.

Generates 300 samples: 100 per difficulty.
"""

import json
import os
import random
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Set
from enum import Enum


class RotationDirection(Enum):
    CLOCKWISE = "clockwise"
    COUNTERCLOCKWISE = "counterclockwise"
    JAMMED = "jammed"
    NONE = "none"


class ConnectionType(Enum):
    GEAR_MESH = "mesh"      # Direct gear meshing (reverses direction)
    BELT = "belt"           # Belt connection (preserves direction)
    SHAFT = "shaft"         # Same shaft (preserves direction)


@dataclass
class MechanismConfig:
    max_gears: int = 8
    max_width: int = 25
    max_height: int = 10


class Gear:
    """Represents a gear in the mechanism."""
    
    def __init__(self, name: str, position: Tuple[int, int]):
        self.name = name
        self.position = position
        self.connections: List[Tuple['Gear', ConnectionType]] = []
        self.rotation: RotationDirection = RotationDirection.NONE
    
    def add_connection(self, other_gear: 'Gear', connection_type: ConnectionType):
        """Add a connection to another gear."""
        self.connections.append((other_gear, connection_type))
        other_gear.connections.append((self, connection_type))
    
    def get_connected_gears(self) -> List[Tuple['Gear', ConnectionType]]:
        """Get all connected gears and their connection types."""
        return self.connections


class MechanismSystem:
    """Represents a complete mechanical system."""
    
    def __init__(self, cfg: MechanismConfig):
        self.cfg = cfg
        self.gears: Dict[str, Gear] = {}
        self.drive_gear: Optional[str] = None
        self.drive_direction: RotationDirection = RotationDirection.NONE
    
    def add_gear(self, name: str, position: Tuple[int, int]):
        """Add a gear to the system."""
        gear = Gear(name, position)
        self.gears[name] = gear
    
    def connect_gears(self, gear1_name: str, gear2_name: str, connection_type: ConnectionType):
        """Connect two gears."""
        if gear1_name in self.gears and gear2_name in self.gears:
            gear1 = self.gears[gear1_name]
            gear2 = self.gears[gear2_name]
            gear1.add_connection(gear2, connection_type)
    
    def set_drive_gear(self, gear_name: str, direction: RotationDirection):
        """Set the driving gear and its rotation direction."""
        self.drive_gear = gear_name
        self.drive_direction = direction
    
    def propagate_rotation(self) -> Dict[str, RotationDirection]:
        """Propagate rotation through the system and detect jams."""
        if not self.drive_gear or self.drive_gear not in self.gears:
            return {name: RotationDirection.NONE for name in self.gears}
        
        # Initialize all gears as not rotating
        rotations = {name: RotationDirection.NONE for name in self.gears}
        
        # Set the drive gear
        rotations[self.drive_gear] = self.drive_direction
        
        # Use BFS to propagate rotation
        queue = [self.drive_gear]
        visited = set([self.drive_gear])
        
        while queue:
            current_name = queue.pop(0)
            current_gear = self.gears[current_name]
            current_rotation = rotations[current_name]
            
            if current_rotation == RotationDirection.JAMMED:
                continue
            
            for connected_gear, connection_type in current_gear.get_connected_gears():
                connected_name = connected_gear.name
                
                # Calculate expected rotation based on connection type
                if connection_type == ConnectionType.GEAR_MESH:
                    # Meshing gears rotate in opposite directions
                    if current_rotation == RotationDirection.CLOCKWISE:
                        expected_rotation = RotationDirection.COUNTERCLOCKWISE
                    elif current_rotation == RotationDirection.COUNTERCLOCKWISE:
                        expected_rotation = RotationDirection.CLOCKWISE
                    else:
                        expected_rotation = RotationDirection.NONE
                else:  # BELT or SHAFT
                    # Belt/shaft connections preserve direction
                    expected_rotation = current_rotation
                
                # Check for conflicts (jamming)
                if rotations[connected_name] != RotationDirection.NONE:
                    if rotations[connected_name] != expected_rotation:
                        # Conflict detected - system jams
                        rotations[connected_name] = RotationDirection.JAMMED
                        # Propagate jam backwards
                        self._propagate_jam(rotations, connected_name)
                else:
                    rotations[connected_name] = expected_rotation
                    if connected_name not in visited:
                        queue.append(connected_name)
                        visited.add(connected_name)
        
        return rotations
    
    def _propagate_jam(self, rotations: Dict[str, RotationDirection], jammed_gear: str):
        """Propagate jam through connected gears."""
        queue = [jammed_gear]
        while queue:
            current_name = queue.pop(0)
            current_gear = self.gears[current_name]
            
            for connected_gear, _ in current_gear.get_connected_gears():
                connected_name = connected_gear.name
                if rotations[connected_name] != RotationDirection.JAMMED:
                    rotations[connected_name] = RotationDirection.JAMMED
                    queue.append(connected_name)
    
    def to_ascii(self) -> List[str]:
        """Convert mechanism to ASCII representation."""
        if not self.gears:
            return ["No gears in system"]
        
        # Create a grid
        grid = [[' ' for _ in range(self.cfg.max_width)] for _ in range(self.cfg.max_height)]
        
        # Place gears
        for gear in self.gears.values():
            row, col = gear.position
            if 0 <= row < self.cfg.max_height and 0 <= col < self.cfg.max_width - 2:
                # Draw gear as (X)
                if col > 0:
                    grid[row][col-1] = '('
                grid[row][col] = gear.name
                if col < self.cfg.max_width - 1:
                    grid[row][col+1] = ')'
        
        # Draw connections
        for gear in self.gears.values():
            for connected_gear, connection_type in gear.connections:
                # Only draw each connection once (from lexicographically smaller name)
                if gear.name < connected_gear.name:
                    self._draw_connection(grid, gear, connected_gear, connection_type)
        
        # Convert grid to strings
        lines = []
        for row in grid:
            line = ''.join(row).rstrip()
            if line:  # Only include non-empty lines
                lines.append(line)
        
        return lines if lines else ["Empty mechanism"]
    
    def _draw_connection(self, grid: List[List[str]], gear1: Gear, gear2: Gear, connection_type: ConnectionType):
        """Draw connection between two gears."""
        r1, c1 = gear1.position
        r2, c2 = gear2.position
        
        # Simple connection drawing
        if connection_type == ConnectionType.GEAR_MESH:
            # Draw meshing symbol
            if c2 > c1:  # gear2 is to the right
                if c1 + 2 < self.cfg.max_width:
                    grid[r1][c1 + 2] = '>'
                if c2 - 1 >= 0:
                    grid[r2][c2 - 1] = '<'
            else:  # gear2 is to the left
                if c1 - 1 >= 0:
                    grid[r1][c1 - 1] = '<'
                if c2 + 2 < self.cfg.max_width:
                    grid[r2][c2 + 2] = '>'
        
        elif connection_type == ConnectionType.BELT:
            # Draw belt connection
            if r1 == r2:  # Same row
                start_c = min(c1, c2) + 2
                end_c = max(c1, c2) - 1
                for c in range(start_c, end_c):
                    if 0 <= c < self.cfg.max_width:
                        grid[r1][c] = '-'
        
        # For SHAFT connections, we don't draw anything special


class ASCIIMechanismGenerator:
    """Generates ASCII mechanism puzzles."""
    
    def __init__(self, cfg: MechanismConfig = MechanismConfig()):
        self.cfg = cfg
    
    # ---------- Difficulty 1: Simple Chain ----------
    
    def _generate_simple_chain(self, sample_id: int) -> Dict:
        """Generate simple linear gear chain."""
        system = MechanismSystem(self.cfg)
        
        # Create 3-4 gears in a line
        num_gears = random.randint(3, 4)
        gear_names = [chr(ord('A') + i) for i in range(num_gears)]
        
        # Place gears horizontally
        for i, name in enumerate(gear_names):
            system.add_gear(name, (2, 3 + i * 4))
        
        # Connect adjacent gears with mesh connections
        for i in range(len(gear_names) - 1):
            system.connect_gears(gear_names[i], gear_names[i + 1], ConnectionType.GEAR_MESH)
        
        # Set drive gear (first gear)
        drive_direction = random.choice([RotationDirection.CLOCKWISE, RotationDirection.COUNTERCLOCKWISE])
        system.set_drive_gear(gear_names[0], drive_direction)
        
        # Calculate final rotations
        rotations = system.propagate_rotation()
        
        # Ask about the last gear
        last_gear = gear_names[-1]
        final_rotation = rotations[last_gear]
        
        drive_dir_text = "clockwise" if drive_direction == RotationDirection.CLOCKWISE else "counterclockwise"
        
        if final_rotation == RotationDirection.CLOCKWISE:
            answer = "clockwise"
        elif final_rotation == RotationDirection.COUNTERCLOCKWISE:
            answer = "counterclockwise"
        elif final_rotation == RotationDirection.JAMMED:
            answer = "jammed"
        else:
            answer = "not rotating"
        
        question = (
            f"In this gear system, if gear {gear_names[0]} rotates {drive_dir_text}, "
            f"in which direction will gear {last_gear} rotate? "
            f"Answer with 'clockwise', 'counterclockwise', 'jammed', or 'not rotating'."
        )
        
        return {
            "id": f"ascii_mechanism_{sample_id:03d}",
            "difficulty": 1,
            "mechanism_ascii": system.to_ascii(),
            "questions": [{
                "type": "rotation_propagation",
                "question": question,
                "answer": answer,
                "meta": {
                    "drive_gear": gear_names[0],
                    "drive_direction": drive_dir_text,
                    "target_gear": last_gear,
                    "all_rotations": {name: rot.value for name, rot in rotations.items()}
                }
            }]
        }
    
    # ---------- Difficulty 2: Branched System ----------
    
    def _generate_branched_system(self, sample_id: int) -> Dict:
        """Generate system with branches and multiple paths."""
        system = MechanismSystem(self.cfg)
        
        # Create a Y-shaped system
        # A drives B, B connects to both C and D
        system.add_gear('A', (2, 2))
        system.add_gear('B', (2, 6))
        system.add_gear('C', (1, 10))
        system.add_gear('D', (3, 10))
        
        # Connect with mesh
        system.connect_gears('A', 'B', ConnectionType.GEAR_MESH)
        system.connect_gears('B', 'C', ConnectionType.GEAR_MESH)
        system.connect_gears('B', 'D', ConnectionType.GEAR_MESH)
        
        # Set drive gear
        drive_direction = random.choice([RotationDirection.CLOCKWISE, RotationDirection.COUNTERCLOCKWISE])
        system.set_drive_gear('A', drive_direction)
        
        # Calculate rotations
        rotations = system.propagate_rotation()
        
        # Ask about both end gears
        c_rotation = rotations['C']
        d_rotation = rotations['D']
        
        drive_dir_text = "clockwise" if drive_direction == RotationDirection.CLOCKWISE else "counterclockwise"
        
        # Check if C and D rotate in same direction
        if c_rotation == d_rotation and c_rotation != RotationDirection.NONE:
            answer = "same direction"
        elif c_rotation != d_rotation and c_rotation != RotationDirection.NONE and d_rotation != RotationDirection.NONE:
            answer = "opposite directions"
        else:
            answer = "at least one not rotating"
        
        question = (
            f"In this branched gear system, if gear A rotates {drive_dir_text}, "
            f"do gears C and D rotate in the same direction or opposite directions? "
            f"Answer with 'same direction', 'opposite directions', or 'at least one not rotating'."
        )
        
        return {
            "id": f"ascii_mechanism_{sample_id:03d}",
            "difficulty": 2,
            "mechanism_ascii": system.to_ascii(),
            "questions": [{
                "type": "branch_analysis",
                "question": question,
                "answer": answer,
                "meta": {
                    "drive_gear": "A",
                    "drive_direction": drive_dir_text,
                    "all_rotations": {name: rot.value for name, rot in rotations.items()}
                }
            }]
        }
    
    # ---------- Difficulty 3: Complex Network ----------
    
    def _generate_complex_network(self, sample_id: int) -> Dict:
        """Generate complex network with potential conflicts."""
        system = MechanismSystem(self.cfg)
        
        # Create a system that might jam
        # A connects to B and C, B connects to D, C connects to D (potential conflict)
        system.add_gear('A', (2, 2))
        system.add_gear('B', (1, 6))
        system.add_gear('C', (3, 6))
        system.add_gear('D', (2, 10))
        
        # Connect with mesh (this creates a potential jam)
        system.connect_gears('A', 'B', ConnectionType.GEAR_MESH)
        system.connect_gears('A', 'C', ConnectionType.GEAR_MESH)
        system.connect_gears('B', 'D', ConnectionType.GEAR_MESH)
        system.connect_gears('C', 'D', ConnectionType.GEAR_MESH)
        
        # Set drive gear
        drive_direction = random.choice([RotationDirection.CLOCKWISE, RotationDirection.COUNTERCLOCKWISE])
        system.set_drive_gear('A', drive_direction)
        
        # Calculate rotations
        rotations = system.propagate_rotation()
        
        # Check if system jams
        has_jam = any(rot == RotationDirection.JAMMED for rot in rotations.values())
        
        drive_dir_text = "clockwise" if drive_direction == RotationDirection.CLOCKWISE else "counterclockwise"
        
        if has_jam:
            answer = "jams"
        else:
            answer = "works normally"
        
        question = (
            f"In this gear network, if you try to rotate gear A {drive_dir_text}, "
            f"what happens to the system? Does it work normally or does it jam due to conflicts? "
            f"Answer with 'works normally' or 'jams'."
        )
        
        return {
            "id": f"ascii_mechanism_{sample_id:03d}",
            "difficulty": 3,
            "mechanism_ascii": system.to_ascii(),
            "questions": [{
                "type": "jam_detection",
                "question": question,
                "answer": answer,
                "meta": {
                    "drive_gear": "A",
                    "drive_direction": drive_dir_text,
                    "has_jam": has_jam,
                    "all_rotations": {name: rot.value for name, rot in rotations.items()}
                }
            }]
        }
    
    # ---------- Dataset Generation ----------
    
    def generate_dataset(self, per_difficulty: int = 100) -> List[Dict]:
        samples = []
        sample_id = 1
        
        # Difficulty 1: Simple chain
        for _ in range(per_difficulty):
            samples.append(self._generate_simple_chain(sample_id))
            sample_id += 1
        
        # Difficulty 2: Branched system
        for _ in range(per_difficulty):
            samples.append(self._generate_branched_system(sample_id))
            sample_id += 1
        
        # Difficulty 3: Complex network
        for _ in range(per_difficulty):
            samples.append(self._generate_complex_network(sample_id))
            sample_id += 1
        
        return samples
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = "../../data/ascii_mechanism") -> str:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "ascii_mechanism_dataset.json")
        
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
    gen = ASCIIMechanismGenerator()
    
    # Preview samples
    for d in [1, 2, 3]:
        if d == 1:
            sample = gen._generate_simple_chain(d)
        elif d == 2:
            sample = gen._generate_branched_system(d)
        else:
            sample = gen._generate_complex_network(d)
        
        print(f"=== Difficulty {d} sample ===")
        print("Mechanism:")
        for line in sample["mechanism_ascii"]:
            print(line)
        print("Questions:")
        for q in sample["questions"]:
            print(f"Q: {q['question']}")
            print(f"A: {q['answer']}")
        print()
    
    print("Generating full dataset (300 samples)...")
    ds = gen.generate_dataset(per_difficulty=100)
    gen.save_dataset(ds)
