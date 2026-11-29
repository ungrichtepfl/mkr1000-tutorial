# Building the PDFs

Needs `bash`, `sed`, [pandoc](https://pandoc.org), `pdflatex` (from a
TeX Live installation), `inkscape` and `fc-match` (fontconfig); d2 and
schemdraw only when you change a diagram (see below). Tested with pandoc
3.6, TeX Live 2026, d2 0.8.1 and schemdraw 0.23.

```sh
./build-pdf.sh                      # all courses
./build-pdf.sh mkr1000-rtos-course  # one course
```

Each `<name>.md` becomes `<name>.pdf` in this folder.

Diagrams live in `diagrams/`:

- `*.d2`: block diagrams and flows ([d2](https://d2lang.com)).
- `*.py`: circuit schematics ([schemdraw](https://schemdraw.readthedocs.io),
  Python). Each script writes the SVG path given as its first argument.

The build renders each source to `diagrams/*.svg` (committed, shown by
Markdown viewers) and then to `diagrams/build/*.pdf` (used in the PDF, not
committed). A source is only rendered again when it is newer than its SVG,
so you need d2 or schemdraw only when you change a diagram. For schemdraw,
use a venv and point the build at it:

```sh
python3 -m venv ~/.venvs/schemdraw && ~/.venvs/schemdraw/bin/pip install schemdraw
SCHEMDRAW_PYTHON=~/.venvs/schemdraw/bin/python ./build-pdf.sh
```

`breakable-code.lua` lets long inline code wrap in the PDF.
