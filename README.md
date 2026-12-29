# maze-walk

Can a small language model find its way through a maze in plain text? No tools and no code, just one try per maze. The model is Claude Haiku 5.5. Any correct route from S to G counts, it does not have to be the shortest.

Open mazes, with random walls on 35% of the cells:

| Size | Solved |
|---|---|
| 5 x 5 | 8 of 8 |
| 10 x 10 | 8 of 8 |
| 15 x 15 | 8 of 8 |
| 20 x 20 | 7 of 8 |
| 30 x 30 | 7 of 8 |

That was too easy, so I made real labyrinths with corridors one cell wide:

| Size | Solved |
|---|---|
| 15 x 15 | 8 of 8 |
| 21 x 21 | 6 of 8 |
| 31 x 31 | 1 of 8 |
| 41 x 41 | 0 of 8 |

On the big ones it mostly gives no route at all. I asked again about three of them, and each time it said that it could not finish. Those answers are in `results/asked_again.json`. The answers change from run to run: when I repeated this later, it gave a route for the 31 x 31 one, but it was wrong, and still gave up on the other two. A normal breadth-first search solves all of these in a few milliseconds.

It is a small test with a small model.

## Run it

Plain Python, nothing to install.

```
python run.py report        # my saved results
python run.py open          # ask again
python run.py labyrinth
python run.py again         # the three failed ones, full answers
```

Asking again needs the [Claude Code](https://claude.com/claude-code) command line and uses your own account. The mazes come from fixed seeds, so you get the same ones. `results/` has every maze with the route the model gave.
