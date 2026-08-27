# What is this?
This is a simple script to clean the colortable of `.omap` files from duplicates.
# How do I run it?
Just do `uv run omapoptimize-cli INFILE.omap OUTFILE.omap`, or use the `--inplace` option to modify the input file directly. This option can cause data loss, so backup the original file first.
If you want the gui just execute `uv run omapoptimize-gui`. Tkinter must be installed on your python distribution.
