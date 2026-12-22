from aoc_utilities import get_instructions
from pathlib import Path


def parse_instructions(data):
    for row in data:
        base, val = row.split(': ')
        if 'Seed' in base:
            seed = val
        if 'start' in base:
            start = int(val)
        if 'length' in base:
            length = int(val)
    return seed, start, length


def step(string, n):
    return string + string[n-1:2*n-1][::-1]


def triangle(n):
    return n * (n + 1) // 2


def find_step_for_position(position, seed):
    mod = len(seed)
    low = 1
    high = position
    while low < high:
        middle = (low + high) // 2
        if triangle(middle) + mod >= position:
            high = middle
        else:
            low = middle + 1
    return low


def get_char(position, seed):
    mod = len(seed)
    while position > mod:
        step = find_step_for_position(position, seed)
        # starts at end of previous step + 1 location
        start = mod + triangle(step-1) + 1
        # at step n you are going from start to 2n - 1 in the string
        # then backing off the position you are asking for gets you the
        # character in the backtrace you want
        position = start + (2 * step - 1) - position 

    return seed[position - 1]


def get_answer(data, part2=False):
    seed, start, length = parse_instructions(data)
    print(seed, start, length)
    string = seed
    index = 0
    while(len(string)) < (start + length):
        index += 1
        string = step(string, index)
    print(string[start-1:start-1+length])
    start = start + 100000000000000
    password = ''
    for pos in range(start, start + length):
        password += get_char(pos, seed)
    print(password)


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''Seed: abcde
# Password start: 60
# Password length: 8'''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
