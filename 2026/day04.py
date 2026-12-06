from aoc_utilities import get_instructions
from pathlib import Path

from itertools import permutations, combinations_with_replacement, batched, zip_longest


def check_match(original, check, filtered):
    mult = 1
    while (len(check) * mult) < len(original):
        mult += 1
    test = check * mult
    return len(filtered) == len([a for a, b in zip(original, test) if a == b])


def instruction_count(barcode):
    filtered = ''.join(barcode.replace('?', ''))
    letter_set = ''.join(set(filtered))
    # if all ? or only one letter only need a single instruction
    if len(letter_set) <= 1:
        return 1
    # if an ordering of the filtered digits work only need those that many instructions
    for opt in permutations(letter_set):
        if check_match(barcode, ''.join(opt), filtered):
            return len(''.join(opt))
    # add subsets of filtered digits with reorderings till something matches
    perm_length = 1
    while True:
        for opt in combinations_with_replacement(letter_set, perm_length):
            base = letter_set + ''.join(opt)
            for opt2 in permutations(base):
                test = ''.join(opt2)
                if check_match(barcode, test, filtered):
                    return len(test)
        perm_length += 1


def find_sequences(barcode):
    '''
    for part2 can't brute force it like part 1, so let's find patterns
    the way the printing works you repeat the pattern over and over again
    as long as your print matches non? characters it's okay.
    So if you take batches of size n of the original barcode and
    then make groups out of just the first letter of those, 
    so for a barcode r?b???r?b, check size 3
    (r?b, ???, r?b), the first letter of each batch: r?, second letter ?, third b?
    so a pattern of r?b will match the barcode
    so you need to zip together the batches, but if the barcode isn't an even
    multiple of the checking length, pad it with ?s, this is what zip_longest does
    '''
    for length in range(1, len(barcode)):
        # take subsets of the barcode of size length
        for batch in zip_longest(*batched(barcode, length), fillvalue='?'):
            chars = set(batch)
            chars.discard('?')
            if len(chars) > 1:
                break
        else:
            return length
    # if subsetting didn't work, then the barcode is the pattern
    return len(barcode)


def get_answer(data, part2=False):
    vals = 0
    if part2:
        data = ''.join(data)
        return find_sequences(data)
    for i, barcode in enumerate(data):
        vals += instruction_count(barcode)
    return vals


if __name__ == '__main__':
    p = Path(__file__).absolute()
    year = p.parent.stem
    day = int(p.stem.split('y')[1])
    inputs = get_instructions(year, day)

#     inputs = '''rgbrgbrgbr
# ?rv
# o??v???y
# ??bg?v??
# ??b?????
# ???'''.split('\n')

#     inputs = '''rro??
# ?g
# ?g???
# ??r?????
# ??g?
# ??
# yy?v?o
# ???v
# b?g??
# ?y??v?or
# ????r?o
# ??
# ?????
# ?r??v?r'''.split('\n')

    print(get_answer(inputs, part2=False))
    print(get_answer(inputs, part2=True))
