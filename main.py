#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "lxml>=6.0.4",
# ]
# ///
import argparse
import re
from io import BytesIO

from lxml import etree

OMAPNS = "http://openorienteering.org/apps/mapper/xml/v2"
NS = "{%s}" % OMAPNS
NSMAP = {None: OMAPNS}
ENCODING = "UTF-8"


def simplifycolors(infile, outfile):
    document = etree.parse(infile)
    root = document.getroot()

    def findmainsection(name):
        if (res := root.find(NS + name)) is None:
            res = root.find(NS + "barrier").find(NS + name)
        return res

    colorsection = findmainsection("colors")

    currentcolor = ""
    subs = {"-1": "-1"}
    i = -1

    amount = 0
    name = ""
    for color in colorsection.findall(NS + "color"):
        contents = etree.tostring(color).decode(ENCODING)
        priority = color.get("priority")
        cleaned = contents.replace(priority, "", 1)
        if cleaned != currentcolor:
            if amount > 1:
                print(f"Removed {amount}\t duplicates of {name}")
                amount = 0
            name = color.get("name")
            i += 1
            currentcolor = cleaned
            subs[priority] = str(i)
            color.set("priority", str(i))
        else:
            subs[priority] = str(i)
            colorsection.remove(color)
            amount += 1

    colorsection.set("count", str(len(set(subs.values())) - 1))

    colorscontent = etree.tostring(colorsection).decode(ENCODING)

    def colreplacefun(c):
        return f'spotcolor="{subs[c.group(1)]}"'

    colorsfixed = re.sub(r"spotcolor=\"(\d+?)\"", colreplacefun, colorscontent)

    newcolors = etree.fromstring(colorsfixed)
    for color in colorsection:
        colorsection.remove(color)
    for color in newcolors:
        colorsection.append(color)

    symbolsection = findmainsection("symbols")
    symbolscontent = etree.tostring(symbolsection).decode(ENCODING)

    def symreplacefun(c):
        return f'{c.group(1) if c.group(1) else ""}color="{subs[c.group(2)]}"'

    symbolsfixed = re.sub(
        r"(inner_|outer_)?color=\"(\d+?)\"", symreplacefun, symbolscontent
    )

    newsymbols = etree.fromstring(symbolsfixed)
    for symbol in symbolsection:
        symbolsection.remove(symbol)
    for symbol in newsymbols:
        symbolsection.append(symbol)

    document.write(outfile, xml_declaration=True, pretty_print=False, encoding=ENCODING)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Remove unused colors from OMAP files."
    )

    parser.add_argument("input_file", help="Path to the input OMAP file.")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "output_file",
        nargs="?",
        help="Path to the output OMAP file (optional if --inplace is used).",
    )
    group.add_argument(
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

    simplifycolors(infile, outfile)
