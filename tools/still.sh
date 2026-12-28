#!/bin/bash
# still.sh N t1,t2,...   renders single moments of a section, in seconds from its start, to build/stills
cd "$(dirname "$0")/.." || exit 1; [ -n "$2" ] || { echo "Say which section and when: make still N=7 AT=12,14.5"; exit 1; }
o=build/stills; mkdir -p $o; rm -f $o/$(printf %02d "$1")_*.jpg
ONLY=$2 QUAL=95 DEV=$DEVICE "$BLENDER" -b "$CITY" -P muxxy_film/render/animate.py -- $o "${STILL_WIDTH:-960}" "${STILL_SAMPLES:-8}" "$FPS" 999 "$1" 2>&1 | grep -E "^SCENE|Error|Traceback|FAILED"
ls $o/$(printf %02d "$1")_*.jpg
