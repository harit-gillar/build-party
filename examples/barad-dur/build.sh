#!/bin/bash
# Rebuilds the plan PDF into out/plan.pdf and checks the QR codes. Run: ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
T=../../tools
[ -x "$T/html2pdf" ] || "$T/build-tools.sh"
mkdir -p out
python3 -I tower.py                                   # the elevation drawings -> assets/
python3 -I gen.py                                     # the six pages -> plan.html
"$T/html2pdf" "$PWD/plan.html" "$PWD/out/plan.pdf"    # one PDF page per sheet
"$T/pdfinfo" out/plan.pdf
"$T/pdf2png" out/plan.pdf out/pg 1.6                  # page previews -> out/pg-N.png
"$T/qrread" out/pg-3.png out/pg-4.png out/pg-5.png out/pg-6.png
