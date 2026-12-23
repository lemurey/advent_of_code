from aoc_utilities import get_instructions
from pathlib import Path
from collections import deque

'''
I was heavily inspired by this:
https://aoc.winslowjosiah.com/solutions/2026/day/9/
I didn't know about UnionFind, it is pretty cool and it basically
did the part I couldn't figure out for part2, my original part1 solution
was basically a non-class implementation of the exact same idea presented
in the linked write up, I even reused some functions
One thing I did that I liked in my original part 1 is I just kept updating
until the grid never changed, since I had the print_grid function I could use
that to do the checking, I would just see if the string was identical before
and after each repair sweep
'''


class UnionFind:
    def __init__(self, items=None):
        self.parent = {}
        self.size = {}
        if items is None:
            items = []
        for item in items:
            self.add(item)

    def __contains__(self, item):
        return item in self.parent

    def add(self, item):
        if item in self:
            return
        self.parent[item] = item
        self.size[item] = 1

    def find(self, item):
        if item not in self:
            raise ValueError(f'{item} not present')

        # recursively collapse the path
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])

        return self.parent[item]

    def union(self, item1, item2):
        self.add(item1)
        self.add(item2)
        r1 = self.find(item1)        
        r2 = self.find(item2)
        # if already the same, no need to do anything else
        if r1 == r2:
            return

        # we want the bigger item to be the parent
        if self.size[r1] < self.size[r2]:
            r1, r2, = r2, r1

        self.parent[r2] = r1
        self.size[r1] += self.size[r2]
        del self.size[r2]

    @property
    def set_sizes(self):
        return list(self.size.values())
    

class GridSolver:
    def __init__(self, grid):
        self.grid = grid
        self.connected = {}
        self.undecided = {}
        self.pending = deque()
        self.segments = UnionFind()
        self.connections = {
            'F': (1, 1j),
            '7': (1j, -1),  
            'L': (-1j, 1),
            'J': (-1j, -1), 
            '|': (1j, -1j), 
            '-': (1, -1), 
        }

        for p, type in self.grid.items():
            if type == '#':
                continue
            # not connected to anything
            self.connected[p] = set()
            # every valid neighbor is a potential connection
            temp = set()
            for n in neighbors():
                if self.grid.get(p + n, '#') != '#':
                    temp.add(p + n)
            self.undecided[p] = temp
            # still unsure of every point
            self.pending.append(p)
            # every point starts as it's own segment
            self.segments.add(p)

        # initialize points we know are connections
        for p, t in self.grid.items():
            if t not in self.connections:
                continue
            valid = set()
            for d in self.connections[t]:
                valid.add(p + d)
            self.set_edges(p, lambda n: n in valid)
        
    def set_edge(self, a, b, connect):
        # a and b are now decided
        self.undecided[b].remove(a)
        self.undecided[a].remove(b)
        # if we are connecting them do so, also merge their segments
        if connect:
            self.connected[a].add(b)
            self.connected[b].add(a)
            self.segments.union(a, b)
        # but we still don't know if they are correct
        self.pending.extend((a, b))

        for p in (a, b):
            edges = self.connected[p]
            if len(edges) != 2:
                continue
            # print(p, edges)
            self.grid[p] = get_type(edges, p)

    def set_edges(self, p, func):
        checks = list(self.undecided[p])
        for n in checks:
            self.set_edge(p, n, func(n))

    def repair(self):
        while self.pending:
            cur = self.pending.popleft()
            num_edges = len(self.connected[cur])
            num_undecided = len(self.undecided[cur])
            if num_edges + num_undecided < 2:
                raise ValueError(f"{cur} ({self.grid[cur]}) has too few potential edges\n{self.connected[cur]}, {self.undecided[cur]}")
            # if it has two connected edges, don't do anything
            if num_edges == 2:
                self.set_edges(cur, lambda _ : False)
            elif num_edges + num_undecided == 2:
                self.set_edges(cur, lambda _ : True)

    def prevent_premature_loops(self):
        # if there is already a single loop, then we are done
        if len(self.segments.set_sizes) == 1:
            return False

        updated = False
        checks = list(self.connected.keys())
        for p in checks:
            ns = list(self.undecided[p])
            for n in ns:
                # if both points are in the same segment, then connecting them
                # closes the loop, so force them not to be connected
                if self.segments.find(p) == self.segments.find(n):
                    self.set_edge(p, n, False)
                    updated = True
        return updated

def parse_grid(data):
    grid = {}
    for y, row in enumerate(data):
        for x, val in enumerate(row):
            grid[x + y*1j] = val
    return grid 


def neighbors():
    for n in (1j, -1j, 1, -1):
        yield n


def get_type(checks, p):
    types = {
        (1j, 1): 'F', 
        (1j, -1): '7',
        (-1j, 1): 'L',
        (-1j, -1): 'J',
        (-1j, 1j): '|',
        (-1, 1): '-',
        (1, 1j): 'F', 
        (-1, 1j): '7',
        (1, -1j): 'L',
        (-1, -1j): 'J',
        (1j, -1j): '|',
        (1, -1): '-',
    }
    key = tuple(n-p for n in checks)
    return types[key]


def print_grid(grid):
    out = ''
    max_x = max(int(i.real) for i in grid)
    max_y = max(int(i.imag) for i in grid)
    for y in range(max_y + 1):
        for x in range(max_x + 1):
            out += grid[x + y*1j]
        out += '\n'
    return out


def score_grid(grid):
    vals = {
        '|': 2,
        '-': 3,
        'F': 5,
        '7': 7,
        'L': 11,
        'J': 13,
        '#': 0,
        '.': 0,
    }
    score = 0
    for p in grid:
        factor = 1 + (int(p.real) * 1000) + int(p.imag)
        score += factor * vals[grid[p]]
    return score


def get_answer(data, part2=False):
    grid = parse_grid(data)
    gs = GridSolver(grid)
    gs.repair()
    if part2:
        while gs.prevent_premature_loops():
            gs.repair()
    # print(print_grid(gs.grid))
    return score_grid(gs.grid)


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''...#..
# ......
# F...F.
# L..7..
# ......
# ...#..'''.split('\n')

#     inputs = '''..........
# .|.F..|...
# ..|....-..
# ...L.F-..J
# L...#...-.
# .....-...|
# ..7#L..|..
# |.........
# ..||..-.-.
# ..........'''.split('\n')

#     inputs = '''F-7#F7
# L.....
# F..JF.
# L..7..
# F.....
# L-J#LJ'''.split('\n')


    print(get_answer(inputs, part2=False))
    print(get_answer(inputs, part2=True))
