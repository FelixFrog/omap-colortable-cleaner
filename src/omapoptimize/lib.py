import re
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
    total = 0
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
            total += 1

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

    return total
