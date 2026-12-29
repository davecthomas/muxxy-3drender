#!/bin/bash
# render_section.sh N   renders the missing frames of one section. Safe to stop and run again: finished frames are kept.
cd "$(dirname "$0")/.." || exit 1; n=$1; [ -n "$n" ] || { echo "Say which section: make section N=7"; exit 1; }
F=$OUT/frames; L=$OUT/render.log; D=$OUT/done; mkdir -p "$F" "$D"; [ -e "$D/$n" ] && { echo "section $n is already rendered"; exit 0; }
awake=$(command -v caffeinate >/dev/null && echo "caffeinate -ims")      # keeps a Mac from sleeping while it renders
blend() { echo "RUN $n" >> "$L"
  if [ "$n" = 0 ]; then $awake "$BLENDER" -b --factory-startup -P muxxy_film/shots/opening.py -- "$F" "$WIDTH" 16 "$FPS" >> "$L" 2>&1; tail -n 40 "$L" | grep -q "^SCENE 0 done"; return; fi          # the opening is its own small scene
  QUAL=$QUALITY DEV=$DEVICE nice -n 5 $awake "$BLENDER" -b "$CITY" -P muxxy_film/render/animate.py -- "$F" "$WIDTH" "$SAMPLES" "$FPS" 999 "$n" >> "$L" 2>&1; tail -n 40 "$L" | grep -q "^SCENE $n done"; }
echo "$(date +%H:%M) rendering section $n"
for try in 1 2 3 4 5; do blend && ok=1 && break; echo "RESTART $n" >> "$L"; echo "$(date +%H:%M) section $n stopped early, going on from where it was"; sleep 5; done
[ "$ok" = 1 ] || { echo "section $n failed 5 times. The reason is near the end of $L"; exit 1; }
for try in 1 2 3; do            # now and then the denoiser leaves vertical streaks: find those frames and render them again
  k=$("$BPY" -B tools/streaks.py "$F" "$n" | tail -1); [ "$k" = 0 ] && break; echo "$(date +%H:%M) section $n: $k streaked frames, rendering them again"; blend
done
touch "$D/$n"; echo "$(date +%H:%M) section $n is done"
