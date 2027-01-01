# The Muxxy film

A 3D film, made in Blender, that shows how [Muxxy](https://muxxy.web.app) works. Muxxy turns ideas into deployed code, and it is [open source](https://github.com/davecthomas/meta-harness). In the film, its architecture is a drowned city and its octopus is the guide.

The film runs 8 minutes 33 seconds, at 1920 x 1080 and 24 frames a second. The narration, with times and what happens on screen, is in [docs/SCRIPT.md](docs/SCRIPT.md).

This repo holds the code, the assets and the inputs. It leaves out the rendered frames, the soundtrack and the finished film, which the commands below make.

## What you need

So far, only a Mac with Apple silicon has rendered the film.

- [Blender 5.3.1](https://www.blender.org/download/). If it is not in Applications, set `BLENDER` in `config.mk` to where it is.
- `make` and `python3`. On a Mac, both come with Apple's command line tools: `xcode-select --install`.
- ffmpeg: `brew install ffmpeg`.
- About 25 GB of free disk space.

## Render it

```
make check      # says what is missing, if anything
make film       # renders every missing frame, then builds film/muxxy-film.mp4
make status     # how much is done, and how long is left
make sofar      # a full-size film of what is rendered so far, with sound
```

The first run also builds the city from code. A frame takes 7 to 11 seconds on an Apple M5, so the whole film takes a little over a day. You can stop `make film` with Ctrl-C at any time. Run it again and it continues from the last finished frame.

For a quick draft in its own folder:

```
make film WIDTH=640 SAMPLES=8 FPS=12
```

A render needs a lot of memory. On a Mac, you can close other programs first:

```
make room-list  # shows what other programs are holding, and closes nothing
make room       # shows the same list, then closes all of them or the ones you pick
make room-back  # starts them again after the render
```

`make room` can also stop Docker when it runs in Colima. Docker deletes a container that was started with `--rm` when it stops, so the script names any such container and makes you type `delete` first.

The settings for size, frame rate and quality are in `config.mk`. `make help` lists every command.

## What is where

| Folder | What is in it |
|---|---|
| `docs/` | the full script |
| `assets/` | the carving font, the Muxxy logo, the Talk with Muxxy button's picture, the rippling light pictures, the narration and the sound recordings |
| `data/` | the narration text, the time of each spoken word, the sound cues, and the Muxxy modules that became the small stones |
| `muxxy_film/` | the Python that runs inside Blender |
| `audio/` | the scripts that mix the sound, record the narration and time the words |
| `tools/` | the scripts behind the make commands |

Inside `muxxy_film/`:

| Folder | What it makes |
|---|---|
| `core/` | materials, meshes and lights that everything else uses |
| `sets/` | the city: its buildings, stones, aqueducts and cables |
| `characters/` | the octopus, his earlier model, and the other sea life |
| `props/` | the carved stones that move, and the names that light up |
| `fx/` | water, sunlight, the current, bubbles and ink |
| `shots/` | the cameras, the cues and what happens in each section |
| `render/` | the script that animates and renders a section |

Git ignores these folders, which the commands make as they need them:

| Folder | What is in it |
|---|---|
| `scenes/` | the finished city, as a Blender file |
| `build/` | rendered frames, the soundtrack and the render log |
| `film/` | the finished film |

## How it works

1. `assets/audio/narration` holds the narration, one file a section (`00.wav` is the opening), and `01b.wav`, a line added in the edit. `data/words.json` says when each word is spoken.
2. `make city` builds the city and saves `scenes/muxxy-city.blend`. The buildings come out the same each time. The weed, barnacles and rubble land in slightly different places.
3. `muxxy_film/render/animate.py` opens the city and renders one section. The spoken words set the time of every move that the guide, the camera and the stones make. Section 0 is on black and has its own script, `muxxy_film/shots/opening.py`.
4. `audio/mix.py` mixes the narration, the sea, the bubbles, the stone and the whales. Each bubble sound plays as the bubbles leave the guide on screen.
5. `tools/film.py` joins the sections with short dissolves, adds the sound and checks the frame count. It leaves out the frames listed in `data/edits.json`.

## Change something

| To change | Edit | Then run |
|---|---|---|
| What happens in a section | `muxxy_film/shots/opening.py` (section 0, on black), `acts.py` (section 1), `acts2.py` (2 to 13), `acts3.py` (15 to 19), `acts4.py` (20), `acts5.py` (21, the reef) or `acts6.py` (22, Talk with Muxxy) | `make still N=7 AT=12,14.5` to see single moments, then `make redo N=7` and `make film` |
| Camera positions, lenses and the guide's place | `muxxy_film/shots/film.py` | the same |
| Which words start which moment | `muxxy_film/shots/cues.py` | `make cues`, then the same |
| How the guide swims | `muxxy_film/characters/soft_octopus.py` and `guide.py` | `make redo` for each section, then `make film` |
| When the guide changes color | `muxxy_film/shots/moods.py` | `make redo N=7`, then `make film` |
| Buildings, aqueducts and cables | the files in `muxxy_film/sets/` | `make city`, `make redo` for each section, then `make film` |
| The words on one carved sign | its line in `muxxy_film/sets/build.py` or `wonders.py` | `blender -b scenes/muxxy-city.blend -P tools/recarve.py -- scenes/muxxy-city.blend "OLD" "NEW"`, then `make redo` for each section that shows it. A new city would move every plant |
| The narration | `data/script.tsv`, and the same words in `muxxy_film/shots/film.py` | `make voice N="7"`, `make redo N=7`, then `make film` |
| Leave frames out, or replace the end of a section's narration, without rendering | `data/edits.json` | `make script soundtrack video` |
| Sound levels | the levels at the top of `audio/mix.py` | `make soundtrack video` |
| Sounds placed by hand | `data/sound_cues.tsv` | `make soundtrack video` |

`make timing` and `make voice` also need the Python package `faster-whisper`. Set `SPEECH` to the Python that has it, for example `make timing SPEECH=.venv/bin/python`.

`make voice` uses Google's Text-to-Speech, so it needs the `gcloud` command, a signed-in account and a project with that API turned on. The recordings in this repo are the ones in the film, so you only need it for new words.

A section is as long as its recording. When the narration gets longer or shorter, everything after it moves too.

## The octopus

`muxxy_film/characters/soft_octopus.py` is the model of Muxxy in the film. `muxxy_film/characters/guide.py` fits him to the film's paths and timing. `make film GUIDE=first` renders the film with his earlier model, `octopus.py`. He has eight arms of 48 joints each, moved by the current. His skin is matte and finely grained, and it changes color. The model comes in these kinds:

| `KIND` | How the body moves |
|---|---|
| `muscle` | the muscles set every bend, and the skin follows exactly |
| `flesh` | the default, halfway between muscle and rubber: the arms trail in the water and still hold their line |
| `rubber` | the arms hang in moving water, and a thin skin lags behind them and ripples |
| `goo` | the rubber body, with the skin melted together again in every frame. It looks much the same from a distance and takes more than three times as long to render |

His own color is purple. `muxxy_film/shots/moods.py` lists when he changes color and when a pulse of light runs through his skin, each on the words of the narration. For camouflage, his skin takes on the material behind him: stone, sand or weed. Those materials are in `muxxy_film/characters/living_skin.py`, built the same way as the ones in the city. Rippling sunlight falls on him alone while he hides, so he always shows by light and shadow.

Blender's own collisions do not act on his arms, because his model moves them. `muxxy_film/characters/touch.py` makes the city solid for them. To check a section without drawing it:

```
GUIDE=new CLIP_CPU=1 blender -b scenes/muxxy-city.blend -P tools/touch_check.py -- build/check 64 1 24 999 12
```

It prints how often an arm is in stone, before and after contact, and how much the contact jolts him.

He can also go into finished frames that show his earlier model, which takes about half the time of a full render:

```
make section N=12 PATCH=build/first-muxxy/frames
```

Only the part of each frame around him is drawn again, and its edges are blended into the finished frame. The log gives a `SEAM` value for every frame: how much the two pictures differ along that edge, from 0 to 255. Render whole frames where the narration or the scenery has changed, and list them in `WHOLE` in `muxxy_film/render/patch.py`.

`make octopus` renders a 12-second swimming test. `make octopus TEST=skin` renders a 14-second camouflage test. A charge runs through him, then he takes on the colors of a stone wall. His skin comes up in grains like coarse sand. The skin is in `living_skin.py`. To try a firmness in between, set `FIRM` from 0 (rubber) to 1 (muscle). The clips go to `build/octopus`.

## If something goes wrong

- **Blender runs out of graphics memory.** Run `make room` to close other programs, or run `make film DEVICE=CPU`, which is slower.
- **macOS says Blender is damaged.** A file inside the app has changed, so its signature no longer matches. Delete the app and install it again. The scripts here never write into it.
- **A section fails.** The reason is near the end of `build/1920w-24fps/render.log`.

## Contributing

The final render has finished, so changes now come in as pull requests.

## License

The code and the film are under the [Apache License 2.0](LICENSE). The font and the sound recordings have their own licenses, listed in [CREDITS.md](CREDITS.md). One recording needs its credit shown with the film.
