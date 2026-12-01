from aoc_utilities import get_instructions
from pathlib import Path


def parse_data(data):
    output = []
    for row in data:
        output.append(int(row))
    return output


def get_answer(data, part2=False):
    inputs = parse_data(data)
    counts = {}
    for val in inputs:
        if val not in counts:
            counts[val] = 0
        counts[val] += 1
    output = 1
    for i, (k, v) in enumerate(sorted(counts.items(), key=lambda x: x[1], reverse=True)):
        if i > 2:
            break
        output *= k
    print(output)
    part2 = 1
    for i, (k, v) in enumerate(sorted(counts.items(), key=lambda x: x[1])):
        if i > 2:
            break
        part2 *= k
    return part2


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)
    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
