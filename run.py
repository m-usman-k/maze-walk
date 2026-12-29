"""Ask a model to walk through mazes in plain text, one try each, no tools.

    python run.py open         5x5 to 30x30, random walls
    python run.py labyrinth    15x15 to 41x41, narrow corridors
    python run.py again        ask again about three failed mazes and keep the full answers
    python run.py report       print the saved scores
"""
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ask import ask
from mazes import check, labyrinth, open_maze

MODEL = "claude-haiku-5-5"
RESULTS = Path(__file__).parent / "results"
PER_SIZE = 8
AGAIN = ((31, 7), (41, 4), (41, 6))  # size and number of the labyrinths for "again"
SETS = {
    "open": (open_maze, (5, 10, 15, 20, 30)),
    "labyrinth": (labyrinth, (15, 21, 31, 41)),
}
PROMPT = """\
Here is a maze, {n} rows and {n} columns. # is a wall and . is free. Row 0 is at the top \
and column 0 is on the left. Go from S to G. You can only move up, down, left or right.

{maze}

S is at ({s[0]},{s[1]}) and G is at ({g[0]},{g[1]}). Think as long as you need. Then end with \
one last line that starts with PATH: and lists every cell of the path in order, like \
(0,0) (0,1), with S first and G last."""


def read_path(answer):
    _, found, tail = answer.rpartition("PATH:")
    if not found:
        return []
    return [(int(r), int(c)) for r, c in re.findall(r"\((\d+)\s*,\s*(\d+)\)", tail)]


def maze_prompt(n, grid, start, goal):
    return PROMPT.format(n=n, maze="\n".join(" ".join(row) for row in grid), s=start, g=goal)


def solve(make, n, k):
    grid, start, goal, shortest = make(n, n * 100 + k)
    prompt = maze_prompt(n, grid, start, goal)
    t0 = time.time()
    answer = ask(MODEL, prompt)
    path = read_path(answer)
    steps, result = check(grid, start, goal, path)
    return {"n": n, "k": k, "maze": ["".join(row) for row in grid], "s": start, "g": goal,
            "shortest": shortest, "path": path, "right_steps": steps, "result": result,
            "sec": round(time.time() - t0)}


def ask_again(job):
    n, k = job
    grid, start, goal, _ = labyrinth(n, n * 100 + k)
    return {"n": n, "k": k, "text": ask(MODEL, maze_prompt(n, grid, start, goal))}


def report(name):
    rows = json.loads((RESULTS / f"{name}.json").read_text())
    print(name)
    for n in SETS[name][1]:
        part = [r for r in rows if r["n"] == n]
        print(f"  {n:2} x {n:<2}  {sum(r['result'] == 'ok' for r in part)} of {len(part)}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "report":
        for name in SETS:
            report(name)
    elif mode == "again":
        with ThreadPoolExecutor(3) as pool:
            answers = list(pool.map(ask_again, AGAIN))
        (RESULTS / "asked_again.json").write_text(json.dumps(answers, indent=1))
        for answer in answers:
            print(f"{answer['n']} x {answer['n']}, maze {answer['k']}: {answer['text'][:200]}\n")
    elif mode in SETS:
        make, sizes = SETS[mode]
        jobs = [(n, k) for n in sizes for k in range(PER_SIZE)]
        with ThreadPoolExecutor(6) as pool:
            rows = list(pool.map(lambda job: solve(make, *job), jobs))
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{mode}.json").write_text(json.dumps(rows))
        report(mode)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
