#!/usr/bin/env bash
#
# Build each guide markdown as a PDF without modifying the source files.
# Pipeline: <guide>.md -> sed (normalise unicode, .svg -> .pdf images)
#           -> pandoc -> PDF
#
# Only pdflatex is available on this machine (no xelatex/lualatex), so the
# sed pass substitutes the unicode characters pdflatex's default fonts
# cannot render into ASCII / LaTeX-friendly equivalents.

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Guides: SRC_BASENAME : TITLE
declare -a GUIDES=(
    "mkr1000-baremetal-course:Bare-metal MKR1000: a self-guided course"
    "mkr1000-rtos-course:Adding an RTOS to your MKR1000: a self-guided course"
    "mkr1000-linux-yocto-course:Embedded Linux and Yocto: a self-guided course"
    "mkr1000-pcb-course:Designing your own MKR1000-class board: a self-guided course"
)

normalise() {
    sed \
        -e 's/\xe2\x80\x94/ -- /g' \
        -e 's/\xe2\x80\x93/ - /g' \
        -e 's/\xe2\x86\x92/->/g' \
        -e 's/\xe2\x86\x90/<-/g' \
        -e 's/\xc2\xb2/2/g' \
        -e 's/\xc2\xa0/ /g' \
        -e "s/\xe2\x80\x98/'/g" \
        -e "s/\xe2\x80\x99/'/g" \
        -e 's/\xe2\x80\x9c/"/g' \
        -e 's/\xe2\x80\x9d/"/g' \
        -e 's/\xe2\x80\xa6/.../g' \
        -e 's/\xc2\xb7/*/g' \
        -e 's/\xe2\x80\xa2/*/g' \
        -e 's/\xe2\x89\x88/~/g' \
        -e 's/\xc3\x97/x/g' \
        -e 's/\xc2\xb0/ deg /g' \
        -e 's/\xce\xa9/ Ohm/g' \
        -e 's/\xc2\xb5/u/g' \
        -e 's/\xe2\x94\x9c/+/g' \
        -e 's/\xe2\x94\x80/-/g' \
        -e 's/\xe2\x94\x82/|/g' \
        -e 's/\xe2\x94\x94/+/g' \
        -e 's/\xe2\x94\x8c/+/g' \
        -e 's/\xe2\x94\x90/+/g' \
        -e 's/\xe2\x94\xac/+/g' \
        -e 's/\xe2\x94\xb4/+/g' \
        -e 's/\xe2\x94\xbc/+/g' \
        -e 's#(diagrams/\([^)]*\)\.svg)#(diagrams/build/\1.pdf)#g' \
        "$1"
}

# Diagrams -> diagrams/*.svg (committed, shown by Markdown viewers)
#          -> diagrams/build/*.pdf (vector images for pdflatex).
#   *.d2  block diagrams and flows, rendered with d2
#   *.py  circuit schematics, schemdraw scripts that write the SVG path given
#         as their first argument; run with $SCHEMDRAW_PYTHON (default python3)
# d2 must measure text with the font that inkscape falls back to, because
# inkscape ignores the font d2 embeds in the SVG; otherwise text overflows
# its boxes in the PDF.
render_diagrams() {
    local dir="${HERE}/diagrams"
    local -a fonts=()
    if command -v fc-match >/dev/null; then
        fonts=(--font-regular "$(fc-match -f '%{file}' sans-serif)"
               --font-bold "$(fc-match -f '%{file}' sans-serif:bold)"
               --font-italic "$(fc-match -f '%{file}' sans-serif:italic)")
    fi
    mkdir -p "${dir}/build"
    local src svg pdf
    for src in "${dir}"/*.d2; do
        svg="${src%.d2}.svg"
        if [[ "${src}" -nt "${svg}" ]]; then
            d2 --layout elk "${fonts[@]}" "${src}" "${svg}" >/dev/null 2>&1
        fi
    done
    for src in "${dir}"/*.py; do
        [[ -e "${src}" ]] || continue
        svg="${src%.py}.svg"
        if [[ "${src}" -nt "${svg}" ]]; then
            "${SCHEMDRAW_PYTHON:-python3}" "${src}" "${svg}"
        fi
    done
    for svg in "${dir}"/*.svg; do
        pdf="${dir}/build/$(basename "${svg%.svg}").pdf"
        if [[ "${svg}" -nt "${pdf}" ]]; then
            inkscape "${svg}" --export-type=pdf --export-filename="${pdf}" 2>/dev/null
        fi
    done
}

build_one() {
    local base="$1"
    local title="$2"
    local src="${HERE}/${base}.md"
    local out="${HERE}/${base}.pdf"

    if [[ ! -f "${src}" ]]; then
        echo "skip: ${src} not found" >&2
        return
    fi

    normalise "${src}" \
    | pandoc \
        --from markdown-smart \
        --to pdf \
        --pdf-engine=pdflatex \
        --resource-path="${HERE}" \
        --lua-filter="${HERE}/breakable-code.lua" \
        -V 'header-includes=\usepackage{float}\floatplacement{figure}{H}' \
        --toc \
        --toc-depth=2 \
        --number-sections \
        -V geometry:margin=2cm \
        -V documentclass=article \
        -V linkcolor=blue \
        -V urlcolor=blue \
        -V toccolor=black \
        -V fontsize=11pt \
        --metadata title="${title}" \
        --metadata author="Christoph Ungricht" \
        -o "${out}"

    echo "Wrote ${out}"
}

render_diagrams

# If args given, build only those bases; otherwise build all.
if (( $# > 0 )); then
    for arg in "$@"; do
        for entry in "${GUIDES[@]}"; do
            base="${entry%%:*}"
            title="${entry#*:}"
            if [[ "${base}" == "${arg}" ]]; then
                build_one "${base}" "${title}"
            fi
        done
    done
else
    for entry in "${GUIDES[@]}"; do
        base="${entry%%:*}"
        title="${entry#*:}"
        build_one "${base}" "${title}"
    done
fi
