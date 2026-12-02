#!/usr/bin/env python3
"""Scaffold Advent of Code days: Go boilerplate, puzzle text, example and real input.

Usage:
    scripts/aoc.py 2026            # every day of 2026 (1-12 from 2025 on, 1-25 before)
    scripts/aoc.py 2026 3          # just day 3
    scripts/aoc.py 2026 3 4 5      # several days

Safe to re-run: main.go is never overwritten; README.md is refreshed (so the
Part 2 text appears once Part 1 is solved); inputs are only filled when empty.
Needs the session cookie in ~/.config/aoc/session.
"""

import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COOKIE_FILE = Path.home() / ".config" / "aoc" / "session"
USER_AGENT = "aoc-scaffold (personal script, python urllib)"

GO_MOD = "module main\n\ngo 1.21.4\n"

UTILS_GO = """package main

import (
	"bufio"
	"log"
	"os"
)

func ReadFile(filepath string) []string {
	lines := make([]string, 0)

	file, err := os.Open(filepath)
	if err != nil {
		log.Fatal(err)
	}
	defer file.Close()

	scanner := bufio.NewScanner(file)
	scanner.Buffer(make([]byte, 0, 64*1024), 1024*1024)

	for scanner.Scan() {
		lines = append(lines, scanner.Text())
	}

	if err := scanner.Err(); err != nil {
		log.Fatal(err)
	}

	return lines
}

func ReadInput(filepath string) <-chan string {
	lines := ReadFile(filepath)

	// Convert it to a channel
	out := make(chan string, len(lines))
	defer close(out)

	for _, line := range lines {
		out <- line
	}

	return out
}
"""

MAIN_GO = """package main

import "fmt"

// https://adventofcode.com/{year}/day/{day}
// Puzzle text: ./README.md

func partOne(lines []string) int {{
	answer := 0

	for _, line := range lines {{
		_ = line
	}}

	return answer
}}

func partTwo(lines []string) int {{
	answer := 0

	for _, line := range lines {{
		_ = line
	}}

	return answer
}}

func run(filepath string, second bool) int {{
	lines := ReadFile(filepath)

	if second {{
		return partTwo(lines)
	}}

	return partOne(lines)
}}

func main() {{
	fmt.Println("Part 1 (example):", run("./inputs/0.txt", false))
	// fmt.Println("Part 1:", run("./inputs/1.txt", false))
	// fmt.Println("Part 2 (example):", run("./inputs/0.txt", true))
	// fmt.Println("Part 2:", run("./inputs/1.txt", true))
}}
"""

LAUNCH_JSON = """{
  // Use IntelliSense to learn about possible attributes.
  // Hover to view descriptions of existing attributes.
  // For more information, visit: https://go.microsoft.com/fwlink/?linkid=830387
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Launch Package",
      "type": "go",
      "request": "launch",
      "mode": "auto",
      "program": "${fileDirname}"
    }
  ]
}"""


class PuzzleParser(HTMLParser):
    """Turns <article class="day-desc"> blocks into Markdown and grabs <pre><code> blocks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.articles = []  # markdown per part
        self.examples = []  # raw text of each <pre><code>
        self.in_article = False
        self.depth = 0
        self.buf = []
        self.in_pre = False
        self.pre_buf = []
        self.href = None
        self.list_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "day-desc" in (attrs.get("class") or ""):
            self.in_article, self.depth, self.buf = True, 0, []
            return
        if not self.in_article:
            return
        if tag == "article":
            self.depth += 1
        if self.in_pre:
            return
        if tag == "h2":
            self.buf.append("## ")
        elif tag == "pre":
            self.in_pre, self.pre_buf = True, []
        elif tag == "code":
            self.buf.append("`")
        elif tag == "em":
            self.buf.append("**")
        elif tag == "a":
            self.href = attrs.get("href")
            self.buf.append("[")
        elif tag in ("ul", "ol"):
            self.list_depth += 1
            self.buf.append("\n")
        elif tag == "li":
            self.buf.append("  " * (self.list_depth - 1) + "- ")
        elif tag == "br":
            self.buf.append("  \n")

    def handle_endtag(self, tag):
        if not self.in_article:
            return
        if tag == "article":
            if self.depth:
                self.depth -= 1
                return
            self.in_article = False
            text = "".join(self.buf)
            while "\n\n\n" in text:
                text = text.replace("\n\n\n", "\n\n")
            # `<code><em>x</em></code>` -> **`x`** so the bold renders
            text = re.sub(r"`\*\*(.*?)\*\*`", r"**`\1`**", text)
            self.articles.append(text.strip())
            return
        if self.in_pre:
            if tag == "pre":
                self.in_pre = False
                raw = "".join(self.pre_buf)
                self.examples.append(raw)
                self.buf.append("\n```\n" + raw.rstrip("\n") + "\n```\n\n")
            return
        if tag == "h2":
            self.buf.append("\n\n")
        elif tag == "p":
            self.buf.append("\n\n")
        elif tag == "code":
            self.buf.append("`")
        elif tag == "em":
            self.buf.append("**")
        elif tag == "a":
            href = self.href or ""
            if href.startswith("/"):
                href = "https://adventofcode.com" + href
            self.buf.append(f"]({href})")
            self.href = None
        elif tag in ("ul", "ol"):
            self.list_depth -= 1
            self.buf.append("\n")
        elif tag == "li":
            self.buf.append("\n")

    def handle_data(self, data):
        if not self.in_article:
            return
        if self.in_pre:
            self.pre_buf.append(data)
        else:
            self.buf.append(data)


def fetch(url, cookie):
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Cookie": f"session={cookie}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None  # not unlocked yet
        raise


def write_if_missing(path, content, overwrite_empty=False):
    if path.exists() and (not overwrite_empty or path.stat().st_size > 0):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return True


def scaffold(year, day, cookie):
    folder = ROOT / str(year) / f"{day:02d}"
    write_if_missing(folder / "go.mod", GO_MOD)
    write_if_missing(folder / "utils.go", UTILS_GO)
    write_if_missing(folder / "main.go", MAIN_GO.format(year=year, day=day))
    write_if_missing(folder / ".vscode" / "launch.json", LAUNCH_JSON)
    write_if_missing(folder / "inputs" / "0.txt", "")
    write_if_missing(folder / "inputs" / "1.txt", "")

    page = fetch(f"https://adventofcode.com/{year}/day/{day}", cookie)
    if page is None:
        print(f"{year}/{day:02d}: scaffolded (puzzle not unlocked yet)")
        return

    parser = PuzzleParser()
    parser.feed(page)
    if not parser.articles:
        print(f"{year}/{day:02d}: page had no puzzle text - is the session cookie valid?")
        return

    url = f"https://adventofcode.com/{year}/day/{day}"
    readme = f"<!-- Generated by scripts/aoc.py from {url} -->\n\n" + "\n\n---\n\n".join(parser.articles) + "\n"
    (folder / "README.md").write_text(readme)

    notes = [f"{len(parser.articles)} part(s) of puzzle text"]
    if parser.examples and write_if_missing(folder / "inputs" / "0.txt", parser.examples[0], overwrite_empty=True):
        notes.append("example -> 0.txt (first code block; double-check it)")

    if (folder / "inputs" / "1.txt").stat().st_size == 0:
        puzzle_input = fetch(f"{url}/input", cookie)
        if puzzle_input:
            (folder / "inputs" / "1.txt").write_text(puzzle_input)
            notes.append("input -> 1.txt")

    print(f"{year}/{day:02d}: " + ", ".join(notes))


def main(argv):
    if not argv or not argv[0].isdigit():
        print(__doc__)
        return 1
    year = int(argv[0])
    days = [int(d) for d in argv[1:]] or list(range(1, (13 if year >= 2025 else 26)))
    cookie = COOKIE_FILE.read_text().strip()
    for day in days:
        scaffold(year, day, cookie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
