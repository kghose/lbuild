"""Given the number of a part, find us what PyLDraw calls it."""

import sys

from ldraw.library.parts import technic


def main():
    for name, no in vars(technic).items():
        if not(name[0].isupper() and isinstance(no, str)):
            continue
        if no in sys.argv[1:]:
            print(f"{no} -> {name}")
