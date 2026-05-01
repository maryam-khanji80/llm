import argparse
import numpy
import sys
from .parser.parser import parse_args

def main():
    args = parse_args()

    print(args.input)
    print(args.output)

if __name__== "__main__":
    try:
        main()
    except Exception as e:
        print(e)
        sys.exit(1)