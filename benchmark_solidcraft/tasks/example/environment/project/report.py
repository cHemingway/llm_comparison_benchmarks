"""Print how many minutes a meeting room was booked.

Usage: python3 report.py START-END [START-END ...]
"""

import sys

from intervals import total_covered


def parse(arg):
    start, end = arg.split("-")
    return int(start), int(end)


def main(argv):
    print(total_covered([parse(a) for a in argv]))


if __name__ == "__main__":
    main(sys.argv[1:])
