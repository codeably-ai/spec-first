"""greet: print a greeting."""

import argparse


def greeting(name="world", shout=False):
    text = "Hello, %s." % name
    return text.upper()[:-1] + "!" if shout else text


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print a greeting.")
    parser.add_argument("name", nargs="?", default="world")
    parser.add_argument("--shout", action="store_true", help="print it in capitals")
    args = parser.parse_args(argv)
    print(greeting(args.name, args.shout))


if __name__ == "__main__":
    main()
