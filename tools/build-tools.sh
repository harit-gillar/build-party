#!/bin/bash
# Compiles every Swift tool in this folder. Run: ./build-tools.sh
set -euo pipefail
cd "$(dirname "$0")"
for f in *.swift; do swiftc -O "$f" -o "${f%.swift}" && echo "built ${f%.swift}"; done
