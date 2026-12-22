from aoc_utilities import get_instructions
from pathlib import Path
from itertools import combinations


def linked_pos(p1, p2, offsets, dx=0, dy=0):
    '''
    if we know the difference between two points, link in both directions
    '''
    offsets[p1, p2] = (dx, dy)
    offsets[p2, p1] = (-dx, -dy)


def parse_instructions(data):
    locs = {}
    links = {}
    midpoints = []
    for row in data:
        if ' at ' in row:
            # for a defined position put it in locations dictionary
            name, loc = row.split(' at ')
            name = name.split()[0]
            x, y = loc.split(',')
            x = int(x)
            y = int(y)
            locs[name] = (x, y)
        elif ' between ' in row:
            # for a midpoint but it in the midpoints list
            name, loc = row.split(' between ')
            name = name.split()[0]
            l, r = loc.split(' and ')
            midpoints.append((name, l, r))
        else:
            # relative updates get put in the links dictionary
            name, rest = row.split(' is ')
            delta, ref = rest.split(' from ')
            dx, dy = delta.split(',')
            dx = int(dx.lstrip('+'))
            dy = int(dy.lstrip('+'))
            linked_pos(ref, name, links, dx, dy)

    return locs, links, midpoints


def check_mipoints(mids1, mids2, offsets):
    name1, l1, r1 = mids1
    name2, l2, r2 = mids2
    # if the l/r are the same (regardless of order) then named points
    # are at the same location, link them
    if sorted((l1, r1)) == sorted((l2, r2)):
        linked_pos(name1, name2, offsets)

    # if the names are the same we can link matches in the left/right with 0 offset
    # so if a is between b and c, and a is also between b and d, we know c==d
    if name1 == name2: 
        if l1 == l2: 
            linked_pos(r1, r2, offsets)
        if l1 == r2:
            linked_pos(r1, l2, offsets)
        if r1 == l2:
            linked_pos(r2, l1, offsets)
        if r1 == r2:
            linked_pos(l1, l2, offsets)

    # if we know where the left or rights are (and they are common), 
    # we can calculate the distance bewteen the points
    # if we know a is between c and d and b is between e and f
    # we can calculate distance between a and b if we know where the other
    # points are
    if (
            ((l1, l2) in offsets) and 
            ((r1, r2) in offsets) and
            (offsets[l1, l2] == offsets[r1, r2])
       ):
        dx, dy = offsets[l1, l2]
        linked_pos(name1, name2, offsets, dx, dy)
    if (
            ((l1, r2) in offsets) and
            ((r1, l2) in offsets) and
            (offsets[l1, r2] == offsets[r1, l2])
       ):
        dx, dy = offsets[l1, r2]
        linked_pos(name1, name2, offsets, dx, dy)


def calc_mids(locs, p, l, r):
    # get midpoint if we know where l and r are at
    if (l in locs) and (r in locs):
        lx, ly = locs[l]
        rx, ry = locs[r]
        mx = min(lx, rx) + abs(lx - rx)/2
        my = min(ly, ry) + abs(ly - ry)/2
        locs[p] = (mx, my)
    # if we know l and m get r
    if (p in locs) and (l in locs):
        lx, ly = locs[l]
        mx, my = locs[p]
        rx = mx + (mx - lx)
        ry = my + (my - ly)
        locs[r] = (rx, ry)
    # if we know r and m get l
    if (p in locs) and (r in locs):
        rx, ry = locs[r]
        mx, my = locs[p]
        lx = mx + (mx - rx)
        ly = my + (my - ry)
        locs[l] = (lx, ly)
    return locs


def find(locs, links, midpoints, to_find):
    count = 0
    prev_len = 0
    while len(to_find) > 0:
        keys = set(k for k in locs)
        count += 1
        # update all positions
        for name1, name2 in links:
            if name1 in locs:
                x1, y1 = locs[name1]
                dx, dy = links[name1, name2]
                locs[name2] = ((x1 + dx), (y1 + dy))
        # evaluate possible known midpoints
        for name, l, r in midpoints:
            locs = calc_mids(locs, name, l ,r)
        # if you found one of the entries, stop looking for it
        new_find = []
        for entry in to_find:
            if entry not in locs:
                new_find.append(entry)
        to_find = new_find[:]
        
        new_keys = set(k for k in locs)
        if count % 10000 == 0:
            cur = len(locs)
            print(count, len(to_find), len(locs))
            if cur == prev_len:
                return
            prev_len = cur


def get_answer(data, part2=False):
    locs, links, midpoints = parse_instructions(data)

    # go through all combos of midpoints and reduce if possible
    for m1, m2 in combinations(midpoints, 2):
        check_mipoints(m1, m2, links)

    to_find = ['SHOVEL', 'X']

    find(locs, links, midpoints, to_find)
    print(locs['SHOVEL'])
    print(locs['X'])



if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''A is at 10606,13707
# B is +17,-161 from A
# C is -91,+60 from D
# E is at 10379,13888
# G is +0,-0 from H
# SHOVEL is between F and C
# F is at 9960,13817
# D is between E and B'''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
