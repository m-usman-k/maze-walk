import random
from collections import deque


def distances(grid, start):
    """Steps from start to every cell that can be reached."""
    dist, queue = {start: 0}, deque([start])
    while queue:
        r, c = queue.popleft()
        for cell in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            inside = 0 <= cell[0] < len(grid) and 0 <= cell[1] < len(grid)
            if inside and grid[cell[0]][cell[1]] != "#" and cell not in dist:
                dist[cell] = dist[r, c] + 1
                queue.append(cell)
    return dist


def mark(grid, start, dist):
    goal = max(dist, key=dist.get)
    grid[start[0]][start[1]], grid[goal[0]][goal[1]] = "S", "G"
    return grid, start, goal, dist[goal]


def open_maze(n, seed):
    """Random walls on 35 percent of the cells, with a goal that is far enough away."""
    rng = random.Random(seed)
    while True:
        grid = [["#" if rng.random() < 0.35 else "." for _ in range(n)] for _ in range(n)]
        free = [(r, c) for r in range(n) for c in range(n) if grid[r][c] == "."]
        start = rng.choice(free)
        dist = distances(grid, start)
        if max(dist.values()) >= n * 1.4:
            return mark(grid, start, dist)


def labyrinth(n, seed):
    """Corridors one cell wide, carved with a depth-first walk. n must be odd."""
    rng = random.Random(seed)
    grid = [["#"] * n for _ in range(n)]
    grid[1][1] = "."
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        options = []
        for dr, dc in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            a, b = r + dr, c + dc
            if 0 < a < n - 1 and 0 < b < n - 1 and grid[a][b] == "#":
                options.append((a, b, r + dr // 2, c + dc // 2))
        if not options:
            stack.pop()
            continue
        a, b, wall_r, wall_c = rng.choice(options)
        grid[wall_r][wall_c] = grid[a][b] = "."
        stack.append((a, b))
    return mark(grid, (1, 1), distances(grid, (1, 1)))


def check(grid, start, goal, path):
    """Return how many steps are right and why it stopped. Any correct route counts."""
    if not path or path[0] != start:
        return 0, "start"
    for i, (r, c) in enumerate(path):
        if not (0 <= r < len(grid) and 0 <= c < len(grid)) or grid[r][c] == "#":
            return i, "wall"
        if i and abs(r - path[i - 1][0]) + abs(c - path[i - 1][1]) != 1:
            return i, "jump"
    return len(path) - 1, "ok" if path[-1] == goal else "short"
