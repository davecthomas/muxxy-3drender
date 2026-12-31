# Settings for the film. Change them here, or for one run on the command line:
#   make film WIDTH=1280 SAMPLES=8
# Each picture size and frame rate gets its own folder in build/, so a draft never mixes with the final.

# Where Blender is. The film was made with Blender 5.3.1.
BLENDER ?= /Applications/Blender.app/Contents/MacOS/Blender

# Picture width in pixels. The height follows at 16:9, so 1920 gives 1920 x 1080.
WIDTH ?= 1920
# Frames a second.
FPS ?= 24
# Light samples for each pixel. 8 is a fast draft, 16 is the final, 24 or more is slower and a little cleaner.
SAMPLES ?= 16
# JPEG quality of the frames, up to 100.
QUALITY ?= 98
# GPU or CPU. CPU is slower but needs no graphics memory.
DEVICE ?= GPU

# Which Muxxy swims through the film: new is the soft one with matte skin that the film uses (muxxy_film/characters/guide.py), first is his earlier model.
GUIDE ?= new
# A folder of finished frames to put the new Muxxy into. Only the part of each frame around him is drawn again, which takes half the time. Empty draws whole frames.
PATCH ?=

# Quality of the finished video. Lower is better and larger. 16 is close to the frames themselves.
CRF ?= 16
# Seconds each section dissolves into the next.
DISSOLVE ?= 0.5

# The order the sections render in. The film plays them in the order of data/timeline.json: 21, 0, 1, 22, 2 to 4, 20, then 5 to 19.
ORDER ?= 21 0 2 1 22 3 4 20 6 7 9 10 11 12 5 8 13 15 16 17 18 19
