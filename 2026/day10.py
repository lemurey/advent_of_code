from aoc_utilities import get_instructions
from pathlib import Path
from day09 import neighbors
from collections import deque
from heapq import heappop, heappush


def parse_grid(data):
    robots = []
    grids = []

    y = 0
    grid = {}
    robot_locs = []
    for row in data:
        if row == '':
            robots.append(robot_locs)
            grids.append(grid)
            y = 0
            grid = {}
            robot_locs = []
            continue
        for x, val in enumerate(row):
            loc = x + y*1j
            if val == '@':
                robot_locs.append(loc)
                val = '.'
            grid[loc] = val
        y += 1
    if y != 0 and grid != {}:
        robots.append(robot_locs)
        grids.append(grid)
    return grids, robots


def move(grid, others, loc, d):
    new_pos = loc + d
    if new_pos not in grid:
        return False
    if grid[new_pos] == '#':
        return False
    if new_pos in others:
        print('robot collision')
        return False
    return new_pos


def search(r, others, grid):
    lookup = {1j: 'D', -1j: 'U', 1: 'R', -1: 'L'}
    instructions = []
    paths = []
    Q = deque([([], [])])
    c = 0
    while Q:
        cur_path, cur_instructions = Q.popleft()
        if len(cur_path) == 0:
            cur_loc = r
        else:
            cur_loc = cur_path[-1]

        # c += 1
        # if c % 1000000 == 0:
        #     print(f'\t at iteration {c}, {len(Q)}')
        #     print(print_grid(grid, others + [cur_path[-1]], cur_path))
        #     return 

        if grid[cur_loc] == 'S':
            return cur_path, cur_instructions

        for n in neighbors():
            check = move(grid, others, cur_loc, n)
            if check:
                if check in cur_path:
                    continue
                new_path = cur_path[:] + [check]
                new_instructions = cur_instructions[:] + [lookup[n]]
                Q.append((new_path, new_instructions))


def run_searches(robots, grid):
    paths = []
    instructions = []
    for i, r in enumerate(robots):
        others = []
        for index in range(i):
            others.append(paths[i-1][-1])
        for index in range(i+1, len(robots)):
            others.append(robots[index])
        p, i = search(r, others, grid)

        paths.append(p)
        instructions.append(i)
        
    return paths, instructions


def get_distances(grid):
    shelters = [k for k, v in grid.items() if v == 'S']
    # generate a dictionary of all possible valid moves
    move_dict = {}
    for p in grid:
        move_dict[p] = []
        for n in neighbors():
            new = p + n
            if new not in grid or grid[new] == '#':
                move_dict[p].append(p)
            else:
                move_dict[p].append(new)
    # find distance of every point to the shelters
    distances = {s: 0 for s in shelters}
    Q = deque(shelters)
    while Q:
        p = Q.popleft()
        for n in move_dict[p]:
            if n not in distances:
                distances[n] = distances[p] + 1
                Q.append(n)
    return distances, move_dict


def state_transitions(state, move_dict):
    for n in zip(*(move_dict[p] for p in state)):
        yield n


def heuristic(state, distances):
    return max(distances[x] for x in state)


def run_grouped_search(grid, robots, distances, move_dict):
    goal = tuple(k for k, v in grid.items() if v == 'S')
    start = tuple(robots)

    tie_breaker = 0
    best = {start: 0}
    heap = [(heuristic(start, distances), 0, tie_breaker, start)]

    while heap:
        _, d, _, state = heappop(heap)

        if state == goal:
            return d

        # don't follow inefficient paths
        # if d > best[state]:
        #     continue

        for next_state in state_transitions(state, move_dict):
            tie_breaker += 1
            next_d = d + 1
            # assume it takes less than a billion moves?
            if next_d >= best.get(next_state, 10**9):
                continue

            h = heuristic(next_state, distances)

            best[next_state] = next_d
            heappush(heap, (next_d + h, next_d, tie_breaker, next_state))
    return -1


def print_grid(grid, robots, path=None):
    out = ''
    max_x = max(int(i.real) for i in grid)
    max_y = max(int(i.imag) for i in grid)
    for y in range(max_y + 1):
        for x in range(max_x + 1):
            loc = x + y*1j
            if loc in robots:
                out += '@'
            elif path is not None and loc in path:
                out += '*'
            else:
                out += grid[loc]
        out += '\n'
    return out


def get_answer(data, part2=False):
    grids, robots = parse_grid(data)

    distances = []
    group_distances = []
    for r, g in zip(robots, grids):
        paths, instructions = run_searches(r, g)
        distances.append(sum(len(x) for x in paths))

        d_dict, m_dict = get_distances(g)
        g_distances = run_grouped_search(g, r, d_dict, m_dict)
        group_distances.append(g_distances)
        # print(g_distances)

    out1 = 1
    out2 = 1
    for d in distances:
        out1 *= d
    for d in group_distances:
        out2 *= d
    return out1, out2


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''###################
# #@#...#@....#@....#
# #.#.#.#.###.#.#####
# #...#.#.#.#.#.#...#
# #.#####.#.#.#.#.#.#
# #....S#...#S#...#S#
# ###################

# #########################
# #@..#.#@....#@..#.#@....#
# #.###.#.#####.#.#.#####.#
# #.....#.#...#.#.#.#.#...#
# #####.#.#.###.###.#.#.###
# #....S#....S#....S#....S#
# #########################

# #########################
# #@..#...#@....#.#@......#
# #.#.#.#.#.#####.#.#.#####
# #.#...#.#.#.....#.#.....#
# #.#######.#.###.#.#####.#
# #...#...#.#...#.#.#...#.#
# #.#.#.###.###.#.#.###.#.#
# #.#....S#.....#S#...#..S#
# #########################
# '''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
