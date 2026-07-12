"""Pixel-perfect thumb loop: edit CELLS, render big, compare to the reference."""
import spritegen

# 14x14 cell transcription of the classic outlined like-icon reference.
# '#' = stroke (white on watch), '.' = empty.
CELLS = """
......##......
.....#..#.....
....#..#.#....
...#..#..#....
..#..#...#....
..#..#..####..
.##..#.#....#.
##..##.######.
#.#.#.#.....#.
#.#.#.######..
#.#.#.#.....#.
#.#.#.######..
##..#.#....#..
.####.######..
""".strip("\n")

grid = spritegen.parse(CELLS)
spritegen.write_png("preview/thumb_iter.png", spritegen.contact_sheet([("t", grid)], scale=24))
print("rendered")
