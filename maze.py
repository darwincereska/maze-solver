import random

DIRS = {
    "N": (0, -1),
    "S": (0, 1),
    "E": (1, 0),
    "W": (-1, 0)
}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.walls = {"N": True, "S": True, "E": True, "W": True}
        self.visited = False


class Maze:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.grid = [[Cell(x, y) for y in range(rows)] for x in range(cols)]

    def get_neighbors(self, cell):
        neighbors = []
        for direction, (dx, dy) in DIRS.items():
            nx, ny = cell.x + dx, cell.y + dy
            if 0 <= nx < self.cols and 0 <= ny < self.rows:
                neighbor = self.grid[nx][ny]
                if not neighbor.visited:
                    neighbors.append((direction, neighbor))
        return neighbors

    def generate(self):
        stack = []
        current = self.grid[0][0]
        current.visited = True

        while True:
            neighbors = self.get_neighbors(current)
            if neighbors:
                direction, next_cell = random.choice(neighbors)
                current.walls[direction] = False
                next_cell.walls[OPPOSITE[direction]] = False
                stack.append(current)
                next_cell.visited = True
                current = next_cell
            elif stack:
                current = stack.pop()
            else:
                break

