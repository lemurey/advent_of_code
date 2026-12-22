from aoc_utilities import get_instructions
from pathlib import Path


def parse_instructions(data):
    locs = {}
    known = set()
    for row in data:
        if ' at ' in row:
            name, loc = row.split(' at ')
            name = name.split()[0]
            x, y = loc.split(',')
            x = int(x)
            y = int(y)
            locs[name] = (x, y)
            known.add(name)
        elif ' between ' in row:
            name, loc = row.split(' between ')
            name = name.split()[0]
            l, r = loc.split(' and ')
            locs[name] = (l, r)
        else:
            name, rest = row.split(' is ')
            delta, ref = rest.split(' from ')
            dx, dy = delta.split(',')
            dx = int(dx.lstrip('+'))
            dy = int(dy.lstrip('+'))
            locs[name] = (ref, (dx, dy))

    return locs, known


def mid(l, r):
    ml = min(l[0], r[0]) + abs(l[0] - r[0])//2
    mr = min(l[1], r[1]) + abs(l[1] - r[1])//2
    return ml, mr


def find(locs, known):
    to_find = ['SHOVEL']
    count = 0
    while len(to_find) > 0:
        count += 1
        new_find =[]
        seen = set()
        for entry in to_find:
            if entry in known:
                continue
            if entry in seen:
                continue
            seen.add(entry)
            l, r = locs[entry]
            if isinstance(r, tuple):
                if l in known:
                    locs[entry] = (locs[l][0] + r[0], locs[l][1] + r[1])
                    known.add(entry)
                else:
                    new_find.append(l)
                    new_find.append(entry)
            else:
                if (l in known) and (r in known):
                    locs[entry] = mid(locs[l], locs[r])
                    known.add(entry)
                else:
                    new_find.append(l)
                    new_find.append(r)
                    new_find.append(entry)
        to_find = new_find[:]
        # print(to_find)
        if count % 10 == 0:
            print(count, len(to_find))


def get_answer(data, part2=False):
    locs, known = parse_instructions(data)
    find(locs, known)
    print(locs['SHOVEL'])


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y__orig')[1])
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
