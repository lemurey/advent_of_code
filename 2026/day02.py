from aoc_utilities import get_instructions
from pathlib import Path

DEBUG = False


def cycle(word, char):
    prev, rest = word.split(char)
    return 1 + len(prev), rest + prev + char


def reset(d):
    new = {}
    for k, v in d.items():
        if v == 0:
            continue
        new[k] = v
    return new


def lengths(word):
    out = {}
    for i, char in enumerate(word, start=1):
        out[char] = i
    return out


def longest(program, word):
    counts = {}
    for char in program:
        if char not in counts:
            counts[char] = 0
        counts[char] += 1
    distance = 0
    new = ''
    while counts:
        for k, v in sorted(lengths(word).items(), key=lambda x: x[1], reverse=True):
            if k in counts:
                counts[k] -= 1
                travel, word = cycle(word, k)
                distance += travel
                new += k
                break
        counts = reset(counts)

    if DEBUG:
        print(new)

    return distance


def get_answer(data, part2=False):
    program = data[0]
    word = 'oygbvr'

    if part2:
        return longest(program, word)

    distance = 0
    for char in program:
        travel, word = cycle(word, char)
        distance += travel
        if DEBUG:
            print(distance, char)
    return distance


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)
    # inputs = ['roygbvroygbvroygbv']
    print(get_answer(inputs, part2=False))
    print(get_answer(inputs, part2=True))
