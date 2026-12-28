#!/bin/bash
# redo.sh N   sets a section's frames aside in build/old, so "make film" renders it again
cd "$(dirname "$0")/.." || exit 1; [ -n "$1" ] || { echo "Say which section: make redo N=7"; exit 1; }
n=$(printf %02d "$1"); o=build/old/$n-$(date +%Y%m%d-%H%M%S); mkdir -p "$o"; find "$OUT/frames" -name "${n}_*.jpg" -exec mv {} "$o/" \;; rm -f "$OUT/done/$1"; echo "section $1 will render again. Its old frames are in $o"
