
import json
import os
import random
import sys
from typing import List, Tuple, Dict, Any, Optional
from collections import deque

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
from utils import Sampler

class MazeGenerator:
    def __init__(self):
        self.sampler = Sampler()
        
    def generate_maze(self, width: int, height: int) -> List[List[str]]:
        """
        Generate a perfect maze using Recursive Backtracking.
        width and height are grid cells (odd numbers preferred for walls).
        """
        # Ensure dimensions are odd to allow for walls surrounding cells
        if width % 2 == 0: width += 1
        if height % 2 == 0: height += 1
        
        # Initialize grid with walls
        maze = [['#' for _ in range(width)] for _ in range(height)]
        
        # Recursive Backtracking
        # Start at (1,1)
        stack = [(1, 1)]
        maze[1][1] = ' '
        
        while stack:
            cx, cy = stack[-1]
            
            # Find unvisited neighbors (step 2 to jump over wall)
            neighbors = []
            for dx, dy in [(0, -2), (0, 2), (-2, 0), (2, 0)]:
                nx, ny = cx + dx, cy + dy
                if 1 <= nx < width - 1 and 1 <= ny < height - 1:
                    if maze[ny][nx] == '#':
                        neighbors.append((nx, ny))
            
            if neighbors:
                nx, ny = random.choice(neighbors)
                # Carve wall between current and neighbor
                wx, wy = cx + (nx - cx) // 2, cy + (ny - cy) // 2
                maze[wy][wx] = ' '
                maze[ny][nx] = ' '
                stack.append((nx, ny))
            else:
                stack.pop()
                
        return maze

    def solve_maze(self, maze: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """BFS to find shortest path."""
        h, w = len(maze), len(maze[0])
        queue = deque([(start, [start])])
        visited = set([start])
        
        while queue:
            (cx, cy), path = queue.popleft()
            
            if (cx, cy) == end:
                return path
            
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = cx + dx, cy + dy
                
                if 0 <= nx < w and 0 <= ny < h and maze[ny][nx] != '#' and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append(((nx, ny), path + [(nx, ny)]))
                    
        return None

    def render_ascii(self, maze: List[List[str]]) -> str:
        return "\n".join("".join(row) for row in maze)

    def _generate_sample(self, sample_id: int, target_diff: int) -> Dict:
        # Determine size based on difficulty
        # Level 1: 5x5 to 9x9
        # Level 2: 11x11 to 15x15
        # Level 3: 17x17 to 21x21
        
        if target_diff == 1:
            w = random.choice([5, 7, 9])
            h = random.choice([5, 7, 9])
        elif target_diff == 2:
            w = random.choice([11, 13, 15])
            h = random.choice([11, 13, 15])
        else:
            w = random.choice([17, 19, 21])
            h = random.choice([17, 19, 21])
            
        maze = self.generate_maze(w, h)
        
        # Set Start and End
        # Usually top-left (1,1) to bottom-right (w-2, h-2)
        start = (1, 1)
        end = (w - 2, h - 2)
        
        # Randomly decide if reachable or not (50/50)
        is_reachable = random.choice([True, False])
        
        # Find the solution path first
        path = self.solve_maze(maze, start, end)
        
        if not path:
            # Should not happen with perfect maze algo, but fallback
            is_reachable = False
        
        if not is_reachable and path:
            # We need to block the path
            # Don't block start or end
            if len(path) > 2:
                # Pick a random point on the path to block
                # To make it tricky, maybe pick a point in the middle
                # Blocking one point in a perfect maze cuts connectivity completely
                block_idx = random.randint(1, len(path) - 2)
                bx, by = path[block_idx]
                maze[by][bx] = '#'
                
                # Verify it's actually blocked (in case of cycles if we didn't use perfect maze algo, 
                # but Recursive Backtracking is tree-structured, so one cut is enough. 
                # Verify anyway to be safe.)
                if self.solve_maze(maze, start, end):
                    # If still reachable (rare/impossible for tree), force valid
                    is_reachable = True
        
        # Mark S and E
        maze[start[1]][start[0]] = 'S'
        maze[end[1]][end[0]] = 'E'
        
        ascii_maze = self.render_ascii(maze)
        
        return {
            "id": f"maze_{sample_id:03d}",
            "difficulty": target_diff,
            "width": w,
            "height": h,
            "ascii_maze": ascii_maze,
            "questions": [
                {
                    "type": "reachability",
                    "question": "Is there a valid path from 'S' (Start) to 'E' (End) without passing through walls ('#')? Answer Yes or No.",
                    "answer": "Yes" if is_reachable else "No",
                    "meta": {
                        "reachable": is_reachable,
                        "path_length": len(path) if path and is_reachable else -1
                    }
                }
            ]
        }

    def generate_dataset(self, count_per_level: int = 100) -> List[Dict]:
        samples = []
        total_id = 1
        seen_hashes = set()
        
        for diff in [1, 2, 3]:
            print(f"Generating Maze Difficulty {diff} ({count_per_level} samples)...")
            count = 0
            attempts = 0
            while count < count_per_level:
                attempts += 1
                if attempts > count_per_level * 10:
                    print(f"Warning: Difficulty {diff} struggling to find unique samples.")
                
                s = self._generate_sample(total_id, diff)
                
                # Hash using ASCII maze string to ensure uniqueness
                maze_hash = hash(s['ascii_maze'])
                
                if maze_hash in seen_hashes:
                    continue
                    
                seen_hashes.add(maze_hash)
                samples.append(s)
                total_id += 1
                count += 1
                
        return samples

    def _extract_ascii_lines(self, sample):
        maze = sample.get("ascii_maze", sample.get("maze_ascii", ""))
        if isinstance(maze, str):
            return maze.split("\n")
        return maze
    
    def _render_images(self, dataset, out_dir):
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "utils"))
            from render_utils import ASCIIImageRenderer
            images_dir = os.path.join(out_dir, "images")
            os.makedirs(images_dir, exist_ok=True)
            renderer = ASCIIImageRenderer()
            for i, sample in enumerate(dataset):
                img = renderer.render_lines(self._extract_ascii_lines(sample))
                img.save(os.path.join(images_dir, f"{sample['id']}.png"))
                if (i + 1) % 50 == 0:
                    print(f"  Rendered: {i + 1}/{len(dataset)} images")
            print(f"✓ All images saved to: {images_dir}")
        except Exception as e:
            print(f"Warning: Failed to render images: {e}")
    
    def save_dataset(self, dataset: List[Dict], out_dir: str = None):
        if out_dir is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            out_dir = os.path.join(base_dir, "data", "maze_pathfinding")
            
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "maze_pathfinding_dataset.json")
        
        with open(out_path, 'w') as f:
            json.dump(dataset, f, indent=2)
        print(f"Saved {len(dataset)} samples to {out_path}")
        print("\n=== Rendering ASCII images ===")
        self._render_images(dataset, out_dir)

if __name__ == "__main__":
    gen = MazeGenerator()
    ds = gen.generate_dataset(100)
    gen.save_dataset(ds)

