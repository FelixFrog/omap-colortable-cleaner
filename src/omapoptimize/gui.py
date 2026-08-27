import tkinter as tk
from io import BytesIO
from tkinter import filedialog, messagebox

from omapoptimize.lib import simplifycolors


def main():
    root = tk.Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select what file to remove duplicate colors from"
    )

    if not file_path:
            return

    try:
        infile = BytesIO(open(file_path, "rb").read())
        outfile = open(file_path, "wb")
        res = simplifycolors(infile, outfile)
        outfile.close()
        _ = messagebox.showinfo("Done", f"Removed {res} duplicate colors")
    except Exception as e:
        _ = messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    main()
