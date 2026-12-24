from aoc_utilities import get_instructions
from pathlib import Path
from day09 import print_grid, neighbors
from collections import deque
from heapq import heappop, heappush


def parse_instructions(data):
    rooms = {}
    label = None
    for row in data:
        if ':' in row:
            if label is not None:
                rooms[label] = parse_room(rows)
            label = row.split('"')[1]
            rows = []
            continue
        if row == '':
            continue
        rows.append(row)
    rooms[label] = parse_room(rows)
    # get the rooms size
    size = max(int(k.real) for k in rooms[label][0])
    return rooms, size


def parse_room(room):
    r_grid = {}
    m_grid = {}
    r_rows = []
    m_rows = []
    for row in room:
        if '#' in row or '.' in row:
            m_rows.append(row)
        else:
            r_rows.append(row)
    for y, row in enumerate(m_rows):
        for x, val in enumerate(row):
            m_grid[x + y*1j] = val
    for y, row in enumerate(r_rows):
        for x, val in enumerate(row):
            r_grid[x + y*1j] = val

    return m_grid, r_grid


def mundane_move(loc, grid):
    if loc not in grid:
        return False
    if grid[loc] == '#':
        return False
    return 1


def valid_move(loc, d, facing, grid, transitions):
    if transitions is None:
        return mundane_move(loc + d, grid)
    lookup = {
        1j: 'bottom',
        -1j: 'top',
        1: 'right',
        -1: 'left'
    }
    if loc + d not in grid:
        return False
    return transitions[grid[loc]].get((facing, lookup[d]), False)


def search(start, end, grid, size, transitions=None):
    # doors are in the middle of each room
    doors = {
        'right': size + (size // 2) * 1j,
        'top': (size // 2), 
        'left': 0 + (size // 2) * 1j,
        'bottom': (size // 2) + size * 1j,
    }
    # lookup for converting my grid steps to the names
    lookup = {
        1j: 'top',
        -1j: 'bottom',
        -1: 'right',
        1: 'left'
    }

    visted = set()
    tie_breaker = 0
    # path = [grid[doors[start]], start, doors[start]]
    Q = [(0, tie_breaker, doors[start], start)]
    
    while Q:
        d, _, pos, facing = heappop(Q)

        if (pos, facing) in visted:
            continue
        visted.add((pos, facing))

        '''
        if you are at the door we can exit
        but, we have to move again to exit
        this was a really tricky bug for me to find
        '''
        if doors[end] == pos:
            if transitions is None:
                return d + 1
            step_size = transitions[grid[pos]].get((facing, end), False)
            if step_size:
                return d + step_size

        for n in neighbors():
            tie_breaker += 1
            step_size = valid_move(pos, n, facing, grid, transitions)
            if step_size:
                # new_path = path + [(grid[pos], grid[pos + n], facing, lookup[n], pos, pos + n, step_size)]
                heappush(Q, (d + step_size, tie_breaker, pos + n, lookup[n]))#, new_path))

    return -1


def get_costs(grids, size, prev_costs=None):
    costs = {}
    for label, grid in grids.items():
        costs[label] = {}
        for start in ('top', 'left', 'bottom', 'right'):
            for end in ('top', 'left', 'bottom', 'right'):
                if start == end:
                    continue
                cost = search(start, end, grid, size, prev_costs)
                if cost == -1:
                    continue
                costs[label][start, end] = cost
    return costs


def get_answer(data, part2=False):
    r, size = parse_instructions(data)
    # split the rooms into mundane and recursive
    m_rooms = {k: v[0] for k, v in r.items()}
    r_rooms = {k: v[1] for k, v in r.items()}

    # get mundane costs
    costs = get_costs(m_rooms, size)

    # recurse 9 times getting the costs
    for rooms in [r_rooms] * 9:
        costs = get_costs(rooms, size, costs)

    return costs['T']['left', 'right'] - 1


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''Room "T":

# 92tt9
# 2929t
# TTt2T
# ttt29
# 99t9t

# ##.##
# ##..#
# ..#..
# #...#
# ##.##


# Room "t":

# t9tt9
# 9t2tt
# t9t9t
# tt22t
# 9tt29

# ##.##
# ##..#
# ..#..
# #..##
# ##.##


# Room "9":

# 92229
# ttt9t
# t2ttt
# t9t29
# 9tt9t

# ##.##
# ###.#
# ..#..
# #.###
# ##.##


# Room "2":

# 92299
# 222t2
# 222t2
# 9t222
# 29229

# ##.##
# #..##
# ..#..
# ##..#
# ##.##'''.split('\n')


    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
