import argparse
from io import BytesIO

from omapoptimize.lib import simplifycolors

def main():
    parser = argparse.ArgumentParser(
        description="Remove unused colors from OMAP files."
    )

    _ = parser.add_argument("input_file", help="Path to the input OMAP file.")

    group = parser.add_mutually_exclusive_group(required=True)
    _ = group.add_argument(
        "output_file",
        nargs="?",
        help="Path to the output OMAP file (optional if --inplace is used).",
    )
    _ = group.add_argument(
        "--inplace", action="store_true", help="Modify the input file in place."
    )

    args = parser.parse_args()

    if args.inplace:
        args.output_file = args.input_file
        infile = BytesIO(open(args.input_file, "rb").read())
        outfile = open(args.input_file, "wb")
    else:
        infile = open(args.input_file, "rb")
        outfile = open(args.output_file, "wb")

    res = simplifycolors(infile, outfile)
    print(f"Removed {res} duplicate colors")
    outfile.close()


if __name__ == "__main__":
    main()
