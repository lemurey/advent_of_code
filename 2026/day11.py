from aoc_utilities import get_instructions
from pathlib import Path

from operator import lt, gt


class Computer:
    def __init__(self, value=0, instructions=None):
        if instructions is None:
            instructions = []
        self.instructions = self.parse_instructions(instructions)
        self.acc = value

    def parse_instructions(self, instructions):
        output = []
        lookup = {
            ('add', False): self.add,
            ('add', True): self.add_conditional,
            ('sub', False): self.sub,
            ('sub', True): self.sub_conditional,
        }
        for row in instructions:
            _, base = row.split(' = ')
            op = None
            value = None
            conditional = False
            if '>' in row:
                conditional = True
                op = gt
                base, val = base.split(' > ')
                value = int(val)
                base, _ = base.split(' if ')

            if '<' in row:
                conditional = True
                op = lt
                base, val = base.split(' < ')
                value = int(val)
                base, _ = base.split(' if ')

            first, instr, last = base.split()
            if instr == '+':
                X = int(last)
                func = 'add'
            if instr == '-':
                X = int(first)
                func = 'sub'
            output.append((lookup[func, conditional], X, op, value))
        return output

    def add(self, X, op, value):
        self.acc = self.acc + X

    def sub(self, X, op, value):
        self.acc = X - self.acc

    def add_conditional(self, X, op, value):
        if op(self.acc, value):
            self.add(X, op, value)

    def sub_conditional(self, X, op, value):
        if op(self.acc, value):
            self.sub(X, op, value)

    def __call__(self):
        for func, X, op, value in self.instructions:
            func(X, op, value)

    def add_reversed(self, r, X):
        return range(r.start - X, r.stop - X)

    def sub_reversed(self, r, X):
        # have to mess with the edges because you are inverting the range
        return range(X - (r.stop - 1), X - r.start + 1)

    def split_range(self, r, op, value):
        if op == lt:
            mid = sorted([r.start, value, r.stop])[1]
            return range(r.start, mid), range(mid, r.stop)
        elif op == gt:
            mid = sorted([r.start, value + 1, r.stop])[1]
            return range(mid, r.stop), range(r.start, mid)
        else:
            return r, range(r.start, r.start)

    def merge_ranges(self, ranges):
        new = []
        for r in sorted(ranges, key=lambda x: x.start):
            # don't need to keep empty ranges around
            if not r:
                continue
            if new == []:
                new.append(r)
                continue
            # if this range start is less than current end ranges max
            # then we can extend that range
            # otherwise we just add the new range
            # this works becuase we know that this range start is greater
            # than any of the previous ones start, from the sorting
            if r.start <= new[-1].stop:
                new_end = max(new[-1].stop, r.stop)
                new[-1] = range(new[-1].start, new_end)
            else:
                new.append(r)
        return new
        
    def run_backwards(self, check_value):
        ranges = [range(check_value, check_value + 1)]

        for func, X, op, value in self.instructions[::-1]:
            next = []
            for r in ranges:
                # if the conditional isn't valid, nothing changes
                _, original = self.split_range(r, op, value)
                next.append(original)
                # get the correct update function
                if func in (self.add_conditional, self.add):
                    nf = self.add_reversed
                else:
                    nf = self.sub_reversed
                # undo the update for a valid conditonal range
                new, _ = self.split_range(nf(r, X), op, value)
                next.append(new)
            ranges = self.merge_ranges(next)

        return sum(len(r) for r in ranges)


def get_answer(data, part2=False):
    comp = Computer(2026, data)
    comp()
    print(comp.acc)
    return comp.run_backwards(2026)
    out = []


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''acc = acc + 48 if acc < 460
# acc = 1538 - acc
# acc = 2109 - acc if acc > 1055
# acc = acc + 513
# acc = acc + -8 if acc > 1554
# acc = 3937 - acc
# acc = 4773 - acc if acc > 2385
# acc = acc + 1 if acc > 2380
# acc = 4765 - acc if acc < 2382
# acc = acc + -1 if acc < 2384
# acc = 4769 - acc if acc < 2385
# acc = acc + -359'''.split('\n')

    print(get_answer(inputs, part2=False))
    # print(get_answer(inputs, part2=True))
