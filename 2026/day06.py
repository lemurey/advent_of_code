from aoc_utilities import get_instructions
from pathlib import Path


class LightGrid:
    def __init__(self, connections):
        self.connections = connections
        self.make_counts()
        self.in_grid = set()
        # get a first side
        start = next(iter(self.corners))
        side = self.track(start)
        self.rows = [side]
        self.in_grid.update(side)

        # build out the rest of the grid
        for index in range(1, len(side) - 1):
            new = self.build_row(index)
            self.in_grid.update(new)
            self.rows.append(new)

        # build last row
        cur = self.rows[-1][0]
        for check in self.connections[cur]:
            if check in self.corners:
                start = check
        side = self.track(start)
        self.rows.append(side)
        self.in_grid.update(side)

        for k in self.connections:
            if k not in self.in_grid:
                raise ValueError('there is a connected node that did not end up in the grid')

    def make_counts(self):
        edges = set()
        corners = set()
        middles = set()
        for k in self.connections:
            if len(self.connections[k]) == 2:
                corners.add(k)
            elif len(self.connections[k]) == 3:
                edges.add(k)
            else:
                middles.add(k)
        self.edges = edges
        self.corners = corners
        self.middles = middles

    def track(self, start):
        current = start
        seen = {current}
        row = [current]
        while True:
            for check in self.connections[current]:
                if check in seen:
                    continue
                if check in self.corners:
                    row.append(check)
                    return row
                if check in self.edges:
                    row.append(check)
                    seen.add(check)
                    current = check
                    break

    def gen_candidates(self, start, matches):
        for c1 in self.connections[start]:
            if c1 in self.in_grid:
                continue
            for c2 in self.connections[c1]:
                if c2 in matches:
                    yield c1

    def build_row(self, index):
        current = self.rows[index - 1][0]
        matches = set(self.rows[index - 1])

        # get start of next row, a node not already in the grid but with a
        # neighbor in matches
        for check in self.gen_candidates(current, matches):
            start = check

        current = start
        seen = {current}
        row = [current]

        count = 0
        while True:
            count += 1
            for check in self.gen_candidates(current, matches):
                # always looking to add new values
                if check in self.in_grid:
                    continue
                # no back tracking
                if check in seen:
                    continue
                # if we are at a corner or edge we are done
                if (check in self.corners) or (check in self.edges):
                    row.append(check)
                    return row
                row.append(check)
                seen.add(check)
                current = check
                break

    def get_index(self, id_num):
        for i, row in enumerate(self.rows):
            for j, val in enumerate(row):
                if val == id_num:
                    return i, j

    def rotate(self):
        r = zip(*self.rows[::-1])
        self.rows = [list(x) for x in r]

    def flip(self):
        self.rows = [x[::-1] for x in self.rows]

    def __str__(self):
        out = ''
        for row in self.rows:
            out += ('--'.join(str(x) for x in row))
            out += '\n'
            if row != self.rows[-1]:
                out += ('|  '*len(row))
                out += '\n'
        return out


def parse_instructions(data):
    connections = {}
    for row in data:
        base, rest = row.split('-')
        base = int(base)
        if base not in connections:
            connections[base] = set()
        for other in rest.split(','):
            other = int(other)
            if other not in connections:
                connections[other] = {base}
            else:
                connections[other].add(base)
            connections[base].add(other)
    return connections


def check_locs(grid):
    l1 = (47, 30)
    l2 = (29, 59)
    l3 = (56, 35)

    loc1 = grid.get_index(1)
    loc2 = grid.get_index(2)
    loc3 = grid.get_index(3)

    for x_offset in range(57):
        if (loc1[0] + x_offset) == l1[0]:
            break
    for y_offset in range(60):
        if (loc1[1] + y_offset) == l1[1]:
            break

    for l, t in zip((loc1, loc2, loc3), (l1, l2, l3)):
        if (l[0] + x_offset, l[1] + y_offset) != t:
            break
    else:
        return x_offset, y_offset
    return (-1, -1)


def get_options(grid):
    for _ in range(4):
        yield grid
        grid.flip()
        yield grid
        grid.flip()
        grid.rotate()


def get_answer(data, part2=False):
    connections = parse_instructions(data)
    grid = LightGrid(connections)
    # get the middle value of the middle row
    size = len(grid.rows)
    print(grid.rows[size // 2][size // 2])

    for g in get_options(grid):
        xo, yo = check_locs(grid)
        if (xo, yo) != (-1, -1):
            x, y = grid.get_index(2026)
            print(x + xo, y+yo)


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''7-8
# 6-9,8
# 1-4,6
# 5-7,6,2
# 9-2,4
# 3-1
# 8-3'''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
