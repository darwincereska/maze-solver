from collections import deque
import heapq
import time
from maze import DIRS

class DFSBot:
    """DFS branching bot with line trails."""
    def __init__(self, maze, x=0, y=0, path=None):
        self.maze = maze
        self.x = x
        self.y = y
        self.path = path or [(x, y)]
        self.visited = set(self.path)
        self.stack = [(x, y, self.path[:])]
        self.finished = False
        self.solution_path = []

    def step(self, end):
        """Move one step; returns new branch bots created at forks and whether this bot is dead."""
        if self.finished or not self.stack:
            return [], True

        new_bots = []

        x, y, path = self.stack.pop()
        self.x, self.y = x, y
        self.path = path

        cell = self.maze.grid[x][y]
        neighbors = []
        for dir, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.maze.cols and 0 <= ny < self.maze.rows:
                if not cell.walls[dir] and (nx, ny) not in self.visited:
                    neighbors.append((nx, ny))

        if (x, y) == end:
            self.solution_path = path
            self.finished = True
            return [], False

        if not neighbors:
            return [], True

        self.visited.update(neighbors)
        nx, ny = neighbors[0]
        self.stack.append((nx, ny, path + [(nx, ny)]))

        for nx, ny in neighbors[1:]:
            new_bot = DFSBot(self.maze, nx, ny, path + [(nx, ny)])
            new_bots.append(new_bot)

        return new_bots, False

    @staticmethod
    def solve_instant(maze, start, end):
        """Instant DFS solve with branching."""
        start_time = time.time()
        
        visited = set([start])
        stack = [(start[0], start[1], [start])]
        nodes_explored = 0
        exploration_history = []
        
        while stack:
            x, y, path = stack.pop()
            nodes_explored += 1
            exploration_history.append((x, y, path, 0))
            
            if (x, y) == end:
                solve_time = time.time() - start_time
                return {
                    'solution_path': path,
                    'exploration_history': exploration_history,
                    'nodes_explored': nodes_explored,
                    'solve_time': solve_time,
                    'path_length': len(path)
                }
            
            cell = maze.grid[x][y]
            for dir, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                    if not cell.walls[dir] and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        stack.append((nx, ny, path + [(nx, ny)]))
        
        return None


class BFSBot:
    """Single BFS bot with line trail."""
    def __init__(self, maze):
        self.maze = maze
        self.queue = deque([(0, 0, [(0, 0)])])
        self.visited = set([(0, 0)])
        self.finished = False
        self.solution_path = []
        self.trail = []
        self.x, self.y = 0, 0

    def step(self, end):
        if self.finished or not self.queue:
            return
        x, y, path = self.queue.popleft()
        if len(self.trail) > 0 or (x, y) != (0, 0):
            self.trail.append((self.x, self.y, x, y))
        self.x, self.y = x, y
        if (x, y) == end:
            self.solution_path = path
            self.finished = True
            return
        cell = self.maze.grid[x][y]
        for dir, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.maze.cols and 0 <= ny < self.maze.rows:
                if not cell.walls[dir] and (nx, ny) not in self.visited:
                    self.queue.append((nx, ny, path + [(nx, ny)]))
                    self.visited.add((nx, ny))

    @staticmethod
    def solve_instant(maze, start, end):
        """Instant BFS solve."""
        start_time = time.time()
        
        visited = set([start])
        queue = deque([(start[0], start[1], [start])])
        nodes_explored = 0
        exploration_history = []
        
        while queue:
            x, y, path = queue.popleft()
            nodes_explored += 1
            exploration_history.append((x, y, path, 0))
            
            if (x, y) == end:
                solve_time = time.time() - start_time
                return {
                    'solution_path': path,
                    'exploration_history': exploration_history,
                    'nodes_explored': nodes_explored,
                    'solve_time': solve_time,
                    'path_length': len(path)
                }
            
            cell = maze.grid[x][y]
            for dir, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                    if not cell.walls[dir] and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append((nx, ny, path + [(nx, ny)]))
        
        return None


class AStarBot:
    """A* pathfinding bot."""
    def __init__(self, maze):
        self.maze = maze
        self.open_set = [(0, 0, [(0, 0)], 0)]
        self.visited = set([(0, 0)])
        self.finished = False
        self.solution_path = []
        self.trail = []
        self.x, self.y = 0, 0

    def heuristic(self, x, y, end):
        return abs(x - end[0]) + abs(y - end[1])

    def step(self, end):
        if self.finished or not self.open_set:
            return
        self.open_set.sort(key=lambda item: item[3] + self.heuristic(item[0], item[1], end))
        x, y, path, cost = self.open_set.pop(0)
        if len(self.trail) > 0 or (x, y) != (0, 0):
            self.trail.append((self.x, self.y, x, y))
        self.x, self.y = x, y
        if (x, y) == end:
            self.solution_path = path
            self.finished = True
            return
        cell = self.maze.grid[x][y]
        for dir, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.maze.cols and 0 <= ny < self.maze.rows:
                if not cell.walls[dir] and (nx, ny) not in self.visited:
                    self.open_set.append((nx, ny, path + [(nx, ny)], cost + 1))
                    self.visited.add((nx, ny))

    @staticmethod
    def solve_instant(maze, start, end):
        """Instant A* solve."""
        start_time = time.time()
        
        def heuristic(x, y):
            return abs(x - end[0]) + abs(y - end[1])
        
        visited = set([start])
        priority_queue = [(heuristic(start[0], start[1]), 0, start[0], start[1], [start], 0)]
        nodes_explored = 0
        exploration_history = []
        
        while priority_queue:
            _, cost, x, y, path, _ = heapq.heappop(priority_queue)
            nodes_explored += 1
            exploration_history.append((x, y, path, 0))
            
            if (x, y) == end:
                solve_time = time.time() - start_time
                return {
                    'solution_path': path,
                    'exploration_history': exploration_history,
                    'nodes_explored': nodes_explored,
                    'solve_time': solve_time,
                    'path_length': len(path)
                }
            
            cell = maze.grid[x][y]
            for dir, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                    if not cell.walls[dir] and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        new_cost = cost + 1
                        priority = new_cost + heuristic(nx, ny)
                        heapq.heappush(priority_queue, (priority, new_cost, nx, ny, path + [(nx, ny)], 0))
        
        return None


class DijkstraBot:
    """Dijkstra's algorithm bot."""
    def __init__(self, maze):
        self.maze = maze
        self.queue = deque([(0, 0, [(0, 0)], 0)])
        self.visited = set([(0, 0)])
        self.finished = False
        self.solution_path = []
        self.trail = []
        self.x, self.y = 0, 0

    def step(self, end):
        if self.finished or not self.queue:
            return
        x, y, path, cost = self.queue.popleft()
        if len(self.trail) > 0 or (x, y) != (0, 0):
            self.trail.append((self.x, self.y, x, y))
        self.x, self.y = x, y
        if (x, y) == end:
            self.solution_path = path
            self.finished = True
            return
        cell = self.maze.grid[x][y]
        for dir, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.maze.cols and 0 <= ny < self.maze.rows:
                if not cell.walls[dir] and (nx, ny) not in self.visited:
                    self.queue.append((nx, ny, path + [(nx, ny)], cost + 1))
                    self.visited.add((nx, ny))

    @staticmethod
    def solve_instant(maze, start, end):
        """Instant Dijkstra solve."""
        start_time = time.time()
        
        visited = set([start])
        priority_queue = [(0, 0, start[0], start[1], [start])]
        nodes_explored = 0
        exploration_history = []
        
        while priority_queue:
            cost, _, x, y, path = heapq.heappop(priority_queue)
            nodes_explored += 1
            exploration_history.append((x, y, path, 0))
            
            if (x, y) == end:
                solve_time = time.time() - start_time
                return {
                    'solution_path': path,
                    'exploration_history': exploration_history,
                    'nodes_explored': nodes_explored,
                    'solve_time': solve_time,
                    'path_length': len(path)
                }
            
            cell = maze.grid[x][y]
            for dir, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                    if not cell.walls[dir] and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        new_cost = cost + 1
                        heapq.heappush(priority_queue, (new_cost, nodes_explored, nx, ny, path + [(nx, ny)]))
        
        return None


class GreedyBranchingBot:
    def __init__(self, maze, x=0, y=0, path=None, shared_visited=None, color_id=0):
        self.maze = maze
        self.x = x
        self.y = y
        self.path = path or [(x, y)]
        self.shared_visited = shared_visited if shared_visited is not None else set(self.path)
        self.stack = [(x, y, self.path[:])]
        self.finished = False
        self.solution_path = []
        self.color_id = color_id

    def heuristic(self, x, y, end):
        return abs(x - end[0]) + abs(y - end[1])

    def step(self, end):
        if self.finished or not self.stack:
            return [], True

        new_bots = []

        x, y, path = self.stack.pop()
        self.x, self.y = x, y
        self.path = path

        if (x, y) == end:
            self.solution_path = path
            self.finished = True
            return [], False

        cell = self.maze.grid[x][y]
        neighbors = []
        for dir, (dx, dy) in DIRS.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.maze.cols and 0 <= ny < self.maze.rows:
                if not cell.walls[dir] and (nx, ny) not in self.shared_visited:
                    neighbors.append((nx, ny, self.heuristic(nx, ny, end)))

        if not neighbors:
            return [], True

        neighbors.sort(key=lambda n: n[2])
        
        for i, (nx, ny, _) in enumerate(neighbors):
            self.shared_visited.add((nx, ny))
            new_path = path + [(nx, ny)]
            if i == 0:
                self.stack.append((nx, ny, new_path))
            else:
                new_bot = GreedyBranchingBot(
                    self.maze, nx, ny, new_path, 
                    self.shared_visited, 
                    (self.color_id + i) % 6
                )
                new_bots.append(new_bot)

        return new_bots, False

    @staticmethod
    def solve_instant(maze, start, end, beam_width=100):
        start_time = time.time()
        
        visited = set([start])
        priority_queue = [(0, 0, start[0], start[1], [start], 0)]
        nodes_explored = 0
        exploration_history = []
        prune_threshold = beam_width * 2
        
        def heuristic(x, y):
            return abs(x - end[0]) + abs(y - end[1])
        
        while priority_queue:
            _, _, x, y, path, color_id = heapq.heappop(priority_queue)
            nodes_explored += 1
            
            exploration_history.append((x, y, path, color_id))
            
            if (x, y) == end:
                solve_time = time.time() - start_time
                return {
                    'solution_path': path,
                    'exploration_history': exploration_history,
                    'nodes_explored': nodes_explored,
                    'solve_time': solve_time,
                    'path_length': len(path)
                }
            
            cell = maze.grid[x][y]
            neighbors = []
            for dir, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if 0 <= nx < maze.cols and 0 <= ny < maze.rows:
                    if not cell.walls[dir] and (nx, ny) not in visited:
                        h = heuristic(nx, ny)
                        neighbors.append((h, nx, ny))
            
            neighbors.sort()
            
            for i, (h, nx, ny) in enumerate(neighbors):
                visited.add((nx, ny))
                new_path = path + [(nx, ny)]
                new_color = (color_id + i) % 6
                heapq.heappush(priority_queue, (h, nodes_explored + i, nx, ny, new_path, new_color))
            
            if len(priority_queue) > prune_threshold:
                priority_queue = heapq.nsmallest(beam_width, priority_queue)
                heapq.heapify(priority_queue)
        
        return None

