import argparse
import numpy
import sys

from my_prj.src.parser.validate import call_funcjson, load_funcjson
from .parser.parser import parse_args

def main():
  args = parse_args()
  func = load_funcjson(args.functions_definition)
  func2 = call_funcjson(args.input)
  print(args.input)
  print(args.output)

if __name__== "__main__":
    try:
        main()
    except Exception as e:
        print(e)
        sys.exit(1)