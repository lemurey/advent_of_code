from aoc_utilities import get_instructions
from pathlib import Path

from itertools import product


class Microwave:
    def __init__(self):
        self.value = 0
            
    def push(self, button):
        if button.startswith('b'):
            self.bksp()
        elif button.startswith('o'):
            self.oct()
        elif button.startswith('*'):
            input_val = int(button.lstrip('*'))
            self.multA(input_val)
        elif button.startswith('/'):
            input_val = int(button.lstrip('/'))
            self.divA(input_val)
        elif '->' in button:
            self.A_to_B(button)
        else:
            self.A(button)

    def A(self, value):
        if self.value == 0:
            self.value = int(value)
        else:
            self.value = int(f'{self.value}{value}')

    def multA(self, value):
        self.value = self.value * value

    def divA(self, value):
        self.value = self.value // value

    def A_to_B(self, input):
        a, b = input.split('->')
        self.value = int(str(self.value).replace(a, b))

    def oct(self):
        if self.value == 0:
            return
        self.value = int(oct(self.value).lstrip('0o'))

    def bksp(self):
        temp = str(self.value)[:-1]
        if temp == '':
            self.value = 0
        else:
            self.value = int(temp)

    def reset(self):
        self.value = 0


def part1(data, buttons):
    m = Microwave()
    vals = set()
    for pushes in range(1, 4):
        print(pushes)
        for seq in product(buttons, repeat=pushes):
            for push in seq:
                m.push(push)
            vals.add(m.value)
            m.reset()
    print(sorted(vals))
    return sum(vals)


def push(value, button):
    if button.startswith('b'):
        return value // 10
    elif button.startswith('o'):
        if value == 0:
            return 0
        return int(oct(value).lstrip('0o'))
    elif button.startswith('*'):
        return value * int(button.lstrip('*'))
    elif button.startswith('/'):
        return value // int(button.lstrip('/'))
    elif '->' in button:
        a, b = button.split('->')
        return int(str(value).replace(a, b))
    else:
        if value == 0:
            return int(button)
        return int(f'{value}{button}')


def p2(data, buttons):
    m = Microwave()
    vals = {0}
    prev = 0
    push_num = 0
    while len(vals) > prev:
        prev = len(vals)
        for val, button in product(vals, buttons):
            new = push(val, button)
            if new <= 9999:
                vals.add(new)
    return sum(vals)


def get_answer(data, part2=False):
    buttons = [x.strip('[]') for x in data[0].split()]
    if part2:
        return p2(data, buttons)
    return part1(data, buttons)


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

    # inputs = '''[9] [*9] [/2] [1->9] [oct] [bksp]'''.split('\n')

    print(get_answer(inputs, part2=False))
    print(get_answer(inputs, part2=True))
