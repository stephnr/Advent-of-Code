# Advent of Code

![](https://img.shields.io/badge/Advent_of_Code-Website-green)

## New days

`scripts/aoc.py <year> [day ...]` scaffolds `YYYY/DD` (Go boilerplate with `partOne` / `partTwo`), saves the puzzle text to `README.md`, the first example block to `inputs/0.txt` and your input to `inputs/1.txt`. It reads the session cookie from `~/.config/aoc/session`. Re-run it after solving Part 1 to pull in the Part 2 text; it never overwrites `main.go`.

```sh
python3 scripts/aoc.py 2026 3   # once day 3 unlocks
cd 2026/03 && go run .
```
