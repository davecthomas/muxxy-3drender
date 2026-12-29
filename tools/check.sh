#!/bin/bash
# check.sh   says what is missing before a long render starts
cd "$(dirname "$0")/.." || exit 1; bad=0; no() { echo "MISSING: $1"; bad=1; }
[ -x "$BLENDER" ] || no "Blender at $BLENDER (set BLENDER in config.mk)"; for c in ffmpeg ffprobe python3; do command -v $c >/dev/null || no "$c"; done
[ -x "$BLENDER" ] && { v=$("$BLENDER" --version | head -1); case "$v" in "Blender 5.3"*) ;; *) echo "NOTE: this is $v. The film was made with Blender 5.3.1, and other versions may look different or fail.";; esac; }
for n in $(seq -w 0 20); do [ $n = 14 ] || [ -s assets/audio/narration/$n.wav ] || no "assets/audio/narration/$n.wav"; done
for f in assets/fonts/Cinzel-Bold.ttf assets/logo/muxxy-wordmark.svg data/modules.json data/layout.json data/merged.txt data/timeline.json data/words.json; do [ -s $f ] || no $f; done
[ "$(ls assets/textures/caustics | wc -l)" -ge 292 ] || no "rippling light pictures in assets/textures/caustics (run: make sea)"
for i in 261002 482167 484187 578490 797762; do [ -s assets/audio/sfx/$i/preview.mp3 ] || no "assets/audio/sfx/$i/preview.mp3"; done
free=$(df -k . | tail -1 | awk '{print int($4/1048576)}'); [ "$free" -ge 25 ] || echo "NOTE: only $free GB free. The final needs about 10 GB for frames."
python3 tools/free_memory.py note
[ $bad = 0 ] && echo "Everything is in place."; exit $bad
