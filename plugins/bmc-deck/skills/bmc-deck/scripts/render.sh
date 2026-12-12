#!/bin/bash
# Build a deck and render a contact sheet.
#   render.sh build.py            whole deck, 3 across, sheet.png
#   render.sh build.py 4 9        slides 4 to 9 only, larger
# Writes deck.pptx, deck.pdf and sheet.png into the current folder.
# Needs python-pptx, Pillow, cairosvg for svg_art(), LibreOffice (soffice) and poppler (pdftoppm).
set -e
python3 "$1"
rm -f deck.pdf s-*.png
SOFFICE=$(command -v soffice || echo /Applications/LibreOffice.app/Contents/MacOS/soffice)
TIMEOUT=$(command -v timeout || command -v gtimeout || true)
${TIMEOUT:+$TIMEOUT 300} "$SOFFICE" --headless --norestore \
  -env:UserInstallation=file:///tmp/lo_profile_bmc --convert-to pdf deck.pptx >/dev/null 2>&1
if [ -n "$2" ]; then pdftoppm -png -r 75 -f "$2" -l "$3" deck.pdf s 2>/dev/null
else pdftoppm -png -r 50 deck.pdf s 2>/dev/null; fi
python3 - <<'P'
from PIL import Image; import glob
fs = sorted(glob.glob("s-*.png")); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; c = 3 if len(ims) > 4 else len(ims); r = (len(ims) + c - 1) // c
S = Image.new("RGB", (c * (w + 6), r * (h + 6)), (128, 128, 128))
for i, im in enumerate(ims): S.paste(im, ((i % c) * (w + 6), (i // c) * (h + 6)))
S.save("sheet.png"); print(len(ims), "slides rendered to sheet.png")
P
