from aoc_utilities import get_instructions
from pathlib import Path


def parse_grid(data):
    grid = {}
    for j, row in enumerate(data):
        for i, val in enumerate(row):
            grid[i + j*1j] = val
    return grid


def print_grid(grid):
    out = ''
    max_y = max(int(x.imag) for x in grid)
    max_x = max(int(x.real) for x in grid)
    for j in range(max_y + 1):
        for i in range(max_x + 1):
            out += grid[i + j*1j]
        out += '\n'
    return out


def save(p1, p2, p3, p4):
    out = []
    for p in (p1, p2, p3, p4):
        out.append((int(p.real), int(p.imag)))
    return tuple(sorted(out))


def check(grid, p):
    if p not in grid:
        return False
    if grid[p] != '#':
        return False
    return True


def check_square(grid, loc1, loc2, r=False):
    seen = [loc1, loc2]
    if r:
        dx = int(loc2.real - loc1.real)
        dy = int(loc2.imag - loc1.imag)
        c1 = (loc1.real - dy) + (loc1.imag + dx)*1j
        c2 = (loc2.real - dy) + (loc2.imag + dx)*1j
    else:
        d = int(abs(loc1.real - loc2.real))
        c1 = loc1 + d*1j
        c2 = c1 + d
    if check(grid, c1):
        seen.append(c1)
    if check(grid, c2):    
        seen.append(c2)
    if len(seen) == 4:
        return save(*seen)
    return None


def check_grid(grid):
    max_y = max(int(x.imag) for x in grid)
    max_x = max(int(x.real) for x in grid)
    squares = set()
    for j in range(max_y + 1):
        p1 = None
        trees = []
        for i in range(max_x + 1):
            cp = i + j*1j
            if grid[cp] == '#':
                trees.append(cp)
        for i, p1 in enumerate(trees):
            for p2 in trees[i:]:
                if p1 == p2:
                    continue
                square = check_square(grid, p1, p2)
                if square is not None:
                    squares.add(square)
    return squares


def get_pairs(grid):
    max_y = max(int(x.imag) for x in grid)
    max_x = max(int(x.real) for x in grid)
    for j in range(max_y + 1):
        for i in range(max_x + 1):
            cp = i + j*1j
            if grid[cp] == '#':
                for i2 in range(i + 1, max_x + 1):
                    for j2 in range(j, max_y + 1):
                        cp2 = i2 + j2*1j
                        if grid[cp2] == '#':
                            yield cp, cp2


def check_grid_2(grid):
    count = 0
    # iterate over pairs of squares from the top
    for p1, p2 in get_pairs(grid):
        square = check_square(grid, p1, p2, r=True)
        if square is not None:
            count += 1
    return count


def get_answer(data, part2=False):
    grid = parse_grid(data)
    t = check_grid(grid)
    print(len(t))
    t = check_grid_2(grid)
    print(t)



if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''#######
# #######
# #######
# #######
# #######
# #######
# #######'''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
