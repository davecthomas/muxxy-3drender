# The Muxxy film. "make film" renders everything that is missing and builds film/muxxy-film.mp4.
include config.mk
SHELL := /bin/bash
OUT := build/$(WIDTH)w-$(FPS)fps
CITY := scenes/muxxy-city.blend
# Blender brings its own Python with numpy, so rendering needs nothing else installed. -B keeps it from writing cache files into Blender.app, which would break its signature.
BPY := $(firstword $(wildcard $(dir $(BLENDER))../Resources/*/python/bin/python3*))
# The Python that has faster-whisper, for "make timing" and "make voice". The copy in vendor/ is used when it is there.
SPEECH ?= $(firstword $(wildcard vendor/speech-tools/bin/python) python3)
# The installed ffmpeg is used when there is one. If not, the copy in vendor/ is.
export PATH := $(PATH):$(CURDIR)/vendor/ffmpeg/bin
export BPY BLENDER WIDTH FPS SAMPLES QUALITY DEVICE GUIDE PATCH CRF DISSOLVE OUT CITY
.PHONY: help check film frames section still room room-list room-back redo status soundtrack video sofar script timing cues voice city sea octopus

help:            ## show these commands
	@grep -hE '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 14
check:           ## check that Blender and every file the film needs are here
	@tools/check.sh
film: check frames soundtrack video     ## render every missing frame, then build the finished film
frames: $(CITY)  ## render every missing frame, in the order set in config.mk
	@for n in $(ORDER); do tools/render_section.sh $$n || exit 1; done
section: $(CITY) ## render one section:  make section N=7
	@tools/render_section.sh $(N)
still: $(CITY)   ## test pictures from one section:  make still N=7 AT=12,14.5
	@tools/still.sh $(N) $(AT)
octopus:         ## test clip of the new soft octopus:  make octopus KIND=flesh  or  make octopus KIND=flesh TEST=skin
	@tools/octopus_test.sh $(or $(KIND),flesh) $(or $(TEST),move)
room:            ## list other programs that hold memory, then close all or some of them before a render
	@python3 tools/free_memory.py ask
room-list:       ## show what other programs are holding, and close nothing
	@python3 tools/free_memory.py list
room-back:       ## start again whatever make room closed
	@python3 tools/free_memory.py back
redo:            ## set one section's frames aside so it renders again:  make redo N=7
	@tools/redo.sh $(N)
status:          ## how much is rendered and how long is left
	@python3 tools/status.py
soundtrack:      ## mix the narration, sea, bubbles and other sounds for the whole film
	@$(BPY) -B audio/mix.py $(OUT)
video:           ## join the frames and the soundtrack into film/muxxy-film.mp4
	@python3 tools/film.py $(OUT)
sofar:           ## join what is rendered so far, with sound, into film/muxxy-film-so-far.mp4
	@$(BPY) -B audio/mix.py $(OUT) && SOFAR=1 python3 tools/film.py $(OUT) film/muxxy-film-so-far.mp4
script:          ## write docs/SCRIPT.md from the scene files
	@python3 tools/script_md.py
timing:          ## find when each word is spoken in sections that were recorded again:  make timing N="07 19"
	@$(SPEECH) audio/align.py $(N) && $(MAKE) cues
cues:            ## set the time of every on-screen moment from the spoken words, after cues.py changes
	@python3 muxxy_film/shots/cues.py && python3 tools/script_md.py
voice:           ## record sections again from data/script.tsv (needs Google Cloud):  make voice N="07 19"
	@$(SPEECH) audio/record.py $(N) && $(MAKE) timing N="$(N)"
city:            ## build the city again from the code
	@mkdir -p scenes
	$(BLENDER) -b -P muxxy_film/sets/build.py
$(CITY):
	@mkdir -p scenes
	$(BLENDER) -b -P muxxy_film/sets/build.py
sea:             ## make the rippling light pictures again
	$(BPY) -B muxxy_film/fx/caustics.py assets/textures/caustics 0 292      # the loop is 192 pictures, and the sea surface reads up to 100 past its end
