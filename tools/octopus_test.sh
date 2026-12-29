#!/bin/bash
# octopus_test.sh KIND TEST   renders one test clip of the soft octopus to build/octopus. TEST is move (12 seconds) or skin (14 seconds)
# Finished frames are kept, so it picks up where it stopped. It starts again by itself if the graphics memory runs out.
cd "$(dirname "$0")/.." || exit 1; k=${1:-flesh}; t=${2:-move}
case $k in muscle|flesh|rubber|goo|old) ;; *) echo "KIND is muscle, flesh, rubber, goo or old"; exit 1;; esac
case $t in move) n=288; o=build/octopus/$k; x=;; skin) n=336; o=build/octopus/$k-skin; x=skin;; *) echo "TEST is move or skin"; exit 1;; esac
[ "$k$t" = oldskin ] && { echo "The old octopus has no changing skin"; exit 1; }
mkdir -p "$o"; count() { find "$o" -name '*.jpg' | wc -l | tr -d ' '; }
for try in 1 2 3 4 5; do
  "$BLENDER" -b -P tools/octopus_test.py -- "$o" "$k" 0 $((n-1)) 1 "${TEST_SIZE:-540}" "${TEST_SAMPLES:-10}" $x > "$o.log" 2>&1
  [ "$(count)" -ge $n ] && break; echo "Stopped at $(count) of $n frames, going on"; sleep 3
done
[ "$(count)" -ge $n ] || { echo "It did not finish. The reason is near the end of $o.log"; exit 1; }
ffmpeg -y -v error -framerate 24 -pattern_type glob -i "$o/*.jpg" -vf "scale=1080:1080:flags=lanczos" -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p -movflags +faststart "$o.mp4" && echo "$o.mp4"
