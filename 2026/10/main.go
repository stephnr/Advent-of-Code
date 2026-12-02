package main

import "fmt"

// https://adventofcode.com/2026/day/10
// Puzzle text: ./README.md

func partOne(lines []string) int {
	answer := 0

	for _, line := range lines {
		_ = line
	}

	return answer
}

func partTwo(lines []string) int {
	answer := 0

	for _, line := range lines {
		_ = line
	}

	return answer
}

func run(filepath string, second bool) int {
	lines := ReadFile(filepath)

	if second {
		return partTwo(lines)
	}

	return partOne(lines)
}

func main() {
	fmt.Println("Part 1 (example):", run("./inputs/0.txt", false))
	// fmt.Println("Part 1:", run("./inputs/1.txt", false))
	// fmt.Println("Part 2 (example):", run("./inputs/0.txt", true))
	// fmt.Println("Part 2:", run("./inputs/1.txt", true))
}
