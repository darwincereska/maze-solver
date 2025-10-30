import pygame
from maze import Maze
from bot import DFSBot, BFSBot, AStarBot, DijkstraBot, GreedyBranchingBot
import time
import threading
from collections import deque

class Game:
    def __init__(self, cols=20, rows=20, cell_size=30):
        pygame.init()
        self.cols, self.rows = cols, rows
        self.cell_size = cell_size
        self.width = cols * cell_size
        self.height = rows * cell_size
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Maze Solver Comparison")
        self.clock = pygame.time.Clock()

        self.maze = Maze(cols, rows)
        self.maze.generate()
        
        self.maze_surface = pygame.Surface((self.width, self.height))
        self._cache_maze_surface()

        self.start = (0, 0)
        self.end = (cols - 1, rows - 1)

        self.algorithms = ["Greedy Branch", "DFS", "BFS", "A*", "Dijkstra"]
        self.current_index = 0
        self.current_run = self.algorithms[0]
        
        print("Solving all algorithms instantly...")
        self.results = {}
        self.results["Greedy Branch"] = GreedyBranchingBot.solve_instant(self.maze, self.start, self.end, beam_width=100)
        self.results["DFS"] = DFSBot.solve_instant(self.maze, self.start, self.end)
        self.results["BFS"] = BFSBot.solve_instant(self.maze, self.start, self.end)
        self.results["A*"] = AStarBot.solve_instant(self.maze, self.start, self.end)
        self.results["Dijkstra"] = DijkstraBot.solve_instant(self.maze, self.start, self.end)
        
        print("\n=== ALGORITHM PERFORMANCE ===")
        for name in self.algorithms:
            r = self.results[name]
            print(f"{name:15} | Time: {r['solve_time']*1000:6.2f}ms | Nodes: {r['nodes_explored']:5} | Path: {r['path_length']:3}")
        print()
        
        self.replay_index = 0
        self.show_solution = False
        self.wait_start = None
        self.visited_cells = set()
        self.paths_lock = threading.Lock()
        self.running = True
        
        self.branch_colors = [
            (255, 50, 50),
            (50, 255, 50),
            (100, 149, 237),
            (255, 105, 180),
            (255, 215, 0),
            (50, 255, 50),
        ]
        
        self.algo_colors = {
            "Greedy Branch": self.branch_colors,
            "DFS": [(0, 0, 255)],
            "BFS": [(255, 165, 0)],
            "A*": [(50, 205, 50)],
            "Dijkstra": [(0, 255, 255)]
        }
        
        self.update_thread = threading.Thread(target=self._update_paths_thread, daemon=True)
        self.update_thread.start()

    def _update_paths_thread(self):
        while self.running:
            if not self.show_solution:
                result = self.results[self.current_run]
                history = result['exploration_history']
                
                if self.replay_index < len(history):
                    steps_per_frame = max(5, len(history) // 300)
                    
                    with self.paths_lock:
                        for _ in range(steps_per_frame):
                            if self.replay_index >= len(history):
                                break
                            x, y, path, color_id = history[self.replay_index]
                            self.visited_cells.add(((x, y), color_id))
                            self.replay_index += 1
                    
                    time.sleep(0.016)
                elif not self.show_solution:
                    self.show_solution = True
                    self.wait_start = time.time()
                    with self.paths_lock:
                        self.visited_cells.clear()
            else:
                time.sleep(0.01)

    def _cache_maze_surface(self):
        self.maze_surface = pygame.Surface((self.width, self.height))
        self.maze_surface.fill((30, 30, 30))
        for x in range(self.cols):
            for y in range(self.rows):
                cell = self.maze.grid[x][y]
                cx, cy = x * self.cell_size, y * self.cell_size
                if cell.walls["N"]:
                    pygame.draw.line(self.maze_surface, (255, 255, 255), (cx, cy), (cx + self.cell_size, cy), 2)
                if cell.walls["S"]:
                    pygame.draw.line(self.maze_surface, (255, 255, 255), (cx, cy + self.cell_size),
                                     (cx + self.cell_size, cy + self.cell_size), 2)
                if cell.walls["E"]:
                    pygame.draw.line(self.maze_surface, (255, 255, 255), (cx + self.cell_size, cy),
                                     (cx + self.cell_size, cy + self.cell_size), 2)
                if cell.walls["W"]:
                    pygame.draw.line(self.maze_surface, (255, 255, 255), (cx, cy), (cx, cy + self.cell_size), 2)
        pygame.draw.rect(self.maze_surface, (0, 255, 0), (4, 4, self.cell_size - 8, self.cell_size - 8))
        pygame.draw.rect(self.maze_surface, (255, 0, 0),
                         ((self.cols - 1) * self.cell_size + 4, (self.rows - 1) * self.cell_size + 4,
                          self.cell_size - 8, self.cell_size - 8))

    def draw_maze(self):
        self.screen.blit(self.maze_surface, (0, 0))

    def draw_paths(self):
        colors = self.algo_colors[self.current_run]
        half_cell = self.cell_size // 2
        
        with self.paths_lock:
            visited_copy = set(self.visited_cells)
        
        for (x, y), color_id in visited_copy:
            color = colors[color_id % len(colors)]
            px = x * self.cell_size + half_cell
            py = y * self.cell_size + half_cell
            pygame.draw.circle(self.screen, color, (px, py), 2)

    def draw_solution(self):
        result = self.results[self.current_run]
        solution_path = result['solution_path']
        if len(solution_path) > 1:
            half_cell = self.cell_size // 2
            points = [(x * self.cell_size + half_cell, y * self.cell_size + half_cell) for x, y in solution_path]
            pygame.draw.lines(self.screen, (255, 255, 0), False, points, 4)
    
    def draw_metrics(self):
        result = self.results[self.current_run]
        try:
            import pygame.freetype
            pygame.freetype.init()
            font = pygame.freetype.SysFont(None, 20)
            metrics_text = f"{self.current_run} | {result['solve_time']*1000:.2f}ms | {result['nodes_explored']} nodes | Path: {result['path_length']}"
            text_surface, rect = font.render(metrics_text, (255, 255, 255))
            pygame.draw.rect(self.screen, (0, 0, 0), (5, 5, text_surface.get_width() + 10, 30))
            self.screen.blit(text_surface, (10, 10))
        except:
            pass

    def next_algorithm(self):
        self.current_index = (self.current_index + 1) % len(self.algorithms)
        self.current_run = self.algorithms[self.current_index]
        self.show_solution = False
        self.replay_index = 0
        with self.paths_lock:
            self.visited_cells.clear()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            self.draw_maze()
            self.draw_paths()
            
            if self.show_solution:
                self.draw_solution()
                if self.wait_start and time.time() - self.wait_start > 1.5:
                    self.next_algorithm()
            
            self.draw_metrics()
            
            pygame.display.flip()
            self.clock.tick(60)

        self.running = False
        self.update_thread.join(timeout=1.0)
        pygame.quit()


if __name__ == "__main__":
    Game(100, 80, 10).run()

