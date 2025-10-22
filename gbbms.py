import heapq
from typing import List, Tuple, Set, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import random

class Direction(Enum):
    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)

@dataclass
class Position:
    x: int
    y: int
    
    def __hash__(self) -> int:
        return hash((self.x, self.y))
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return False
        return self.x == other.x and self.y == other.y

class Maze:
    
    def __init__(self, width: int, height: int) -> None:
        self.width: int = width
        self.height: int = height
        self.walls: List[List[Set[Direction]]] = [[set() for _ in range(width)] for _ in range(height)]
    
    def add_wall(self, x: int, y: int, direction: Direction) -> None:
        if self.is_valid_position(x, y):
            self.walls[y][x].add(direction)
    
    def has_wall(self, x: int, y: int, direction: Direction) -> bool:
        if not self.is_valid_position(x, y):
            return True
        return direction in self.walls[y][x]
    
    def is_valid_position(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

class GBBMS:
    
    def __init__(self, maze: Maze, beam_width: int = 100) -> None:
        self.maze: Maze = maze
        self.visited: Set[Position] = set()
        self.nodes_explored: int = 0
        self.beam_width: int = beam_width
    
    def heuristic(self, current: Position, goal: Position) -> int:
        return abs(current.x - goal.x) + abs(current.y - goal.y)
    
    def get_valid_neighbors(self, pos: Position) -> List[Position]:
        neighbors: List[Position] = []
        
        for direction in Direction:
            dx, dy = direction.value
            new_x: int = pos.x + dx
            new_y: int = pos.y + dy
            new_pos: Position = Position(new_x, new_y)
            
            if (self.maze.is_valid_position(new_x, new_y) and 
                not self.maze.has_wall(pos.x, pos.y, direction) and
                new_pos not in self.visited):
                neighbors.append(new_pos)
        
        return neighbors
    
    def solve(self, start: Position, goal: Position) -> Optional[List[Position]]:
        self.visited.clear()
        self.nodes_explored = 0
        
        parents: Dict[Position, Optional[Position]] = {start: None}
        
        priority_queue: List[Tuple[int, int, Position]] = [
            (self.heuristic(start, goal), 0, start)
        ]
        self.visited.add(start)
        
        prune_threshold = self.beam_width * 2
        
        while priority_queue:
            priority, _, current_pos = heapq.heappop(priority_queue)
            self.nodes_explored += 1
            
            if current_pos == goal:
                path: List[Position] = []
                current: Optional[Position] = current_pos
                while current is not None:
                    path.append(current)
                    current = parents[current]
                path.reverse()
                return path
            
            neighbors: List[Position] = self.get_valid_neighbors(current_pos)
            
            neighbors.sort(key=lambda pos: self.heuristic(pos, goal))
            
            for i, neighbor in enumerate(neighbors):
                self.visited.add(neighbor)
                parents[neighbor] = current_pos
                priority_val: int = self.heuristic(neighbor, goal)
                tie_breaker: int = self.nodes_explored + i
                
                heapq.heappush(priority_queue, (priority_val, tie_breaker, neighbor))
            
            if len(priority_queue) > prune_threshold:
                priority_queue = heapq.nsmallest(self.beam_width, priority_queue)
                heapq.heapify(priority_queue)
        
        return None
    
    def get_stats(self) -> Dict[str, int]:
        return {
            'nodes_explored': self.nodes_explored,
            'visited_cells': len(self.visited)
        }

def create_complex_maze() -> Maze:
    maze: Maze = Maze(25, 25)
    
    for x in range(25):
        maze.add_wall(x, 0, Direction.NORTH)
        maze.add_wall(x, 24, Direction.SOUTH)
    for y in range(25):
        maze.add_wall(0, y, Direction.WEST)
        maze.add_wall(24, y, Direction.EAST)
    
    for y in range(1, 24):
        if y not in [5, 10, 15, 20]:
            maze.add_wall(5, y, Direction.EAST)
            maze.add_wall(6, y, Direction.WEST)
            
        if y not in [3, 8, 13, 18]:
            maze.add_wall(10, y, Direction.EAST)
            maze.add_wall(11, y, Direction.WEST)
            
        if y not in [7, 12, 17, 22]:
            maze.add_wall(15, y, Direction.EAST)
            maze.add_wall(16, y, Direction.WEST)
            
        if y not in [2, 9, 14, 19]:
            maze.add_wall(20, y, Direction.EAST)
            maze.add_wall(21, y, Direction.WEST)
    
    for x in range(1, 24):
        if x not in [5, 10, 15, 20]:
            maze.add_wall(x, 5, Direction.SOUTH)
            maze.add_wall(x, 6, Direction.NORTH)
            
        if x not in [3, 8, 13, 18]:
            maze.add_wall(x, 10, Direction.SOUTH)
            maze.add_wall(x, 11, Direction.NORTH)
            
        if x not in [7, 12, 17, 22]:
            maze.add_wall(x, 15, Direction.SOUTH)
            maze.add_wall(x, 16, Direction.NORTH)
            
        if x not in [2, 9, 14, 19]:
            maze.add_wall(x, 20, Direction.SOUTH)
            maze.add_wall(x, 21, Direction.NORTH)
    
    obstacles = [
        (3, 3), (7, 3), (12, 3), (17, 3), (22, 3),
        (2, 7), (8, 7), (13, 7), (18, 7), (23, 7),
        (4, 12), (9, 12), (14, 12), (19, 12), (24, 12),
        (1, 17), (6, 17), (11, 17), (16, 17), (21, 17),
        (3, 22), (8, 22), (13, 22), (18, 22), (23, 22),
        (1, 1), (23, 1), (1, 23), (23, 23),
        (12, 1), (12, 23), (1, 12), (23, 12),
    ]
    
    for x, y in obstacles:
        if maze.is_valid_position(x, y):
            directions = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
            num_walls = random.randint(1, 3)
            for direction in random.sample(directions, num_walls):
                maze.add_wall(x, y, direction)
    
    return maze

def create_huge_maze() -> Maze:
    maze: Maze = Maze(50, 50)
    
    for x in range(50):
        maze.add_wall(x, 0, Direction.NORTH)
        maze.add_wall(x, 49, Direction.SOUTH)
    for y in range(50):
        maze.add_wall(0, y, Direction.WEST)
        maze.add_wall(49, y, Direction.EAST)
    
    for i in range(5, 45, 10):
        for y in range(1, 49):
            if y % 5 != 0:
                maze.add_wall(i, y, Direction.EAST)
                maze.add_wall(i + 1, y, Direction.WEST)
    
    for i in range(5, 45, 10):
        for x in range(1, 49):
            if x % 5 != 0:
                maze.add_wall(x, i, Direction.SOUTH)
                maze.add_wall(x, i + 1, Direction.NORTH)
    
    random.seed(42)
    for _ in range(200):
        x, y = random.randint(1, 48), random.randint(1, 48)
        direction = random.choice(list(Direction))
        maze.add_wall(x, y, direction)
    
    return maze

def visualize_path(maze: Maze, path: Optional[List[Position]], start: Position, goal: Position) -> None:
    if not path:
        print("No path to visualize!")
        return
    
    grid = [['.' for _ in range(maze.width)] for _ in range(maze.height)]
    
    for y in range(maze.height):
        for x in range(maze.width):
            wall_count = len(maze.walls[y][x])
            if wall_count >= 3:
                grid[y][x] = '#'
    
    path_positions = set((pos.x, pos.y) for pos in path)
    for y in range(maze.height):
        for x in range(maze.width):
            if (x, y) in path_positions:
                if x == start.x and y == start.y:
                    grid[y][x] = 'S'
                elif x == goal.x and y == goal.y:
                    grid[y][x] = 'G'
                else:
                    grid[y][x] = '*'
    
    max_display = 30
    if maze.width <= max_display and maze.height <= max_display:
        for row in grid:
            print(''.join(row))
    else:
        print(f"Maze too big to display ({maze.width}x{maze.height})")
        print(f"Path found from ({start.x},{start.y}) to ({goal.x},{goal.y})")

def main() -> None:
    print("GBBMS: Greedy Beam Branch Maze Search")
    print("=" * 50)
    
    test_cases = [
        ("Complex 25x25 Maze", create_complex_maze, Position(0, 0), Position(24, 24)),
        ("Huge 50x50 Maze", create_huge_maze, Position(0, 0), Position(49, 49)),
    ]
    
    for name, maze_creator, start, goal in test_cases:
        print(f"\nTesting: {name}")
        print("-" * 30)
        
        maze: Maze = maze_creator()
        solver: GBBMS = GBBMS(maze)
        
        print(f"Maze size: {maze.width}x{maze.height}")
        print(f"Solving from ({start.x},{start.y}) to ({goal.x},{goal.y})")
        
        import time
        start_time = time.time()
        solution: Optional[List[Position]] = solver.solve(start, goal)
        solve_time = time.time() - start_time
        
        if solution:
            print("Solution found!")
            print(f"Path length: {len(solution)} steps")
            
            stats: Dict[str, int] = solver.get_stats()
            print(f"Nodes explored: {stats['nodes_explored']}")
            print(f"Visited cells: {stats['visited_cells']}")
            print(f"Solve time: {solve_time:.4f} seconds")
            print(f"Efficiency: {len(solution)}/{stats['nodes_explored']} = {len(solution)/stats['nodes_explored']:.3f}")
            
            if maze.width <= 25:
                print("\nPath visualization:")
                visualize_path(maze, solution, start, goal)
        else:
            print("No solution found!")

if __name__ == "__main__":
    main()
