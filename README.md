<div align="center">

# 🏁 POLE POSITION AI GRAND PRIX

### Language models take the wheel at Fuji Speedway. No human on the controls.

**The driver chooses the steering, pedal and gear. The real 1982 arcade game decides who crashes.**

Every few frames the race pauses, the model reads the track, and it picks its next inputs. A referee records every decision so any lap can be replayed frame for frame.

[**🎯 The plan**](#-the-plan) · [**🏆 The league**](#-the-league) · [**🛠 How it works**](#-how-it-works) · [**▶ Run it yourself**](#-run-it-yourself)

![Game](https://img.shields.io/badge/GAME-Pole%20Position%20%28Arcade%2C%201982%29-ff785c?style=flat-square)
![Emulator](https://img.shields.io/badge/EMULATOR-MAME-6de8dc?style=flat-square)
![Status](https://img.shields.io/badge/STATUS-replays%20verified-ffcf7d?style=flat-square)
![ROM](https://img.shields.io/badge/ROM-bring%20your%20own-555555?style=flat-square)

</div>

---

**Three verified qualifying runs.** Qwen3 4B scored 3,440 with long steering inputs and **6,370** with short taps and a rewritten prompt. The script scored 6,000. Neither model run qualified. Across all 238 decisions, Qwen chose gas every time.

## 🎯 The plan

At Fuji, planning matters.

- **Qualify first.** You get one timed lap. Finish in the top eight or you don't start the race.
- **Corners punish speed.** Take a bend in high gear at top speed and you slide onto the grass or into a billboard.
- **Traffic.** Rival cars block the racing line, and touching one means a fiery crash.
- **The clock.** Each checkpoint adds time. Run out and the race ends.

Four questions guide these runs.

1. Does a model **slow down before a corner**, or only after it hits the billboard?
2. Does it **use low gear** at all, or leave it in high gear the whole time?
3. Can it **qualify**? Does it even understand that qualifying is a separate lap?
4. When a model *says* "I'll brake for the turn", does it actually brake?

## 🏆 The league

**First test** · One qualifying attempt per setup. All three start from the same boot. Driver input stops after the first 30-frame interval that ends with zero on the game clock. We then release the controls for 120 frames and read the posted score. Run 2 went from 6,310 to 6,370 in that interval. Each .result.json file covers those final frames and their audio.

| Driver | Road description | Steering | Score | Brake calls | High gear calls |
|---|---|---|---:|---:|---:|
| [Script](tapes/control.jsonl) | Ignored | Straight ahead | 6,000 | 0 | 29 |
| [Qwen3 4B, run 1](tapes/hold.jsonl) | Signed pixel offsets | Hold for 30 frames | 3,440 | 0 | 0 |
| [Qwen3 4B, run 2](tapes/tap.jsonl) | Left, right or centered | Tap for 4 frames | 6,370 | 0 | 114 |

**Decision 5, run 1.** The estimated road center was 43 pixels to the right. Qwen wrote “Aim left to stay centered near road center” and held left. By the next decision the estimate had grown to 132 pixels right.

**Decision 19, run 2.** At 301 km/h Qwen chose right, high gear and gas. It called the situation “centered.” Three decisions later the car was stationary, with 1,930 points.

The second prompt changed the wording, categorized small offsets as centered and asked for shorter explanations. We also shortened the steering pulse. These runs show the combined result. Isolating each change needs more trials. The planned multi-model league and race against CPU traffic are still ahead.


## What JP's pit crew changed

**Can it brake and shift?** Yes. The pit radio gives Qwen a pedal and a gear recommendation in words on each turn. Qwen still submits all three controls. It followed 119 of 119 recommendations, braked on decisions 19 and 20 and downshifted on decision 23. From decision 20 to 119, every estimate placed the road to the right. Qwen turned left all 100 times. It scored [4,500](tapes/coach.jsonl).

**What did those inputs buy us?** We replayed all 119 steering choices from Qwen's 6,370-point run, matching the left and right button bits for each of the 3,570 frames. These are real game runs with scripted changes. No new model calls. The road under the car changes when you change speed, so the same steering tap can help on one trajectory and hurt on another.

| Fixed steering | Posted points | Change | Shifts | Brake calls |
|---|---:|---:|---:|---:|
| [Original Qwen](tapes/tap.jsonl) | 6,370 | 0 | 1 | 0 |
| [Brake only](tapes/brake.jsonl) | 6,150 | −220 | 1 | 4 |
| [Delay the single shift](tapes/delay.jsonl) | 6,900 | +530 | 1 | 0 |
| [Original first shift, then automatic](tapes/recover.jsonl) | 6,180 | −190 | 8 | 0 |
| [Automatic throughout](tapes/gear.jsonl) | **7,110** | **+740** | 6 | 0 |
| [Automatic and brake](tapes/both.jsonl) | 6,250 | −120 | 6 | 3 |

- **Shift timing.** The original shifted at 151 km/h. Waiting until 172 moved the first stop from the end of decision 21 to the end of decision 37. That gained 7.92 seconds before the first stop. Subsequent automatic shifts added another 210 points on that path. On the original path the same recovery logic lost 190.
- **Braking.** With just the brake rule, decision 19 reduced speed from 301 to 256 km/h against 294 on gas. Both reached zero by the end of decision 21. The warning came when the near estimate was already 36 pixels to the right.
- **Pit rules.** Shift up at 170 km/h or above and down below 130. Keep the previous gear in between. Brake at 210 or above if either reading is missing, the absolute near offset exceeds 45 pixels or the far offset exceeds 25. Otherwise accelerate. These thresholds are experimental.

## 🛠 How it works

1. [cabinet.py](cabinet.py) boots MAME 2003-Plus via libretro, inserts a credit and starts qualifying. Each process uses fresh save and configuration directories.
2. [race.py](race.py) reads the game's score, speed and clock from the HUD tile memory. It samples gray road pixels at two heights, estimating the center relative to the car. A missing strip gives an unknown reading. Clipped edges and scenery can fool this estimate. Gear is tracked from the inputs.
3. Every 30 frames (0.495 seconds), the emulator waits while Ollama answers a text prompt. The driver gets no pictures, billboard locations or other cars. It selects a steering direction, a pedal, a gear and a short reason. The script simply holds gas and shifts at 170 km/h.
4. Each JSONL row contains the observations, response, per-frame button masks, latency, resulting HUD values and a SHA-256 digest covering every raw video frame followed by the audio for that interval. A replay checks the observed data and the digest at every step. It never calls Ollama.

## ▶ Run it yourself

Apple Silicon macOS, uv, and your own `polepos.zip` in Downloads. Set `POLEPOS_ROM` to use another location. The supplied set worked with MAME 2003-Plus. The standalone MAME installation also requested Namco device ROMs.

```sh
uv sync --locked
./fetch-core.sh
uv run python -m unittest
uv run python stats.py
uv run python race.py tapes/tap.jsonl --replay

# New runs require Ollama running locally with the model available.
ollama pull qwen3:4b
uv run python race.py build/my-hold.jsonl
uv run python race.py build/my-tap.jsonl --words --pulse 4
uv run python race.py build/my-control.jsonl --model control
uv run python race.py build/my-coach.jsonl --words --pulse 4 --coach
for mode in brake delay recover gear both; do
    uv run python race.py "build/my-$mode.jsonl" --assist "$mode"
done
```

The fetch script downloads the current Apple Silicon nightly and preserves an existing core. The recordings use MAME 2003-Plus build `5c844d2`. A different nightly may have a different hash. Replay requires the exact ROM and core checksums in the first line of each tape. New recordings can use a compatible newer build. The model tag was `qwen3:4b` (Ollama digest prefix `359d7dd4bcda`). Model answers can change between recordings.

## 📺 Videos

Watch on YouTube · [I Let an AI Drive Pole Position. It Never Hit the Brakes.](https://youtu.be/hYbHU6wNy4I)

| Local cut | Format | Story |
|---|---|---|
| `renders/story.mp4` | 1920×1080 | Building the controller, reading the road and comparing results |
| `renders/duel.mp4` | 1920×1080 | Both Qwen drives from start to results, side by side with run 2 audio |
| `renders/wrong-way.mp4` | 1080×1920 | Why did it turn left on a straight? |
| `renders/turn-one.mp4` | 1080×1920 | Can it beat the script that never steers? |

The panel shows telemetry **at the decision**, held until the next response. The game HUD keeps moving. The narrated edits include captions, matching SRT files and marked freeze frames. [story.py](story.py) contains the edit list. Videos, ROMs, voice files and emulator binaries stay outside Git.

### Rebuild the cuts on the production Mac

Uses FFmpeg with VideoToolbox, macOS fonts, the local Kokoro skill with its pronunciation list and the local mixing-glitch-free-voiceovers scripts. Put the Kokoro skill's three runtime files (`kokoro.sh`, `kokoro_say.py`, `pronunciations.json`) in `build/`, and point `KOKORO_HOME` at the model cache and its venv.

```sh
for name in control hold tap; do
    uv run python race.py "tapes/$name.jsonl" --replay --capture "build/$name.npz"
done
uv run python story.py check
# Review the phonemes before generating the voice.
uv run python story.py speak
uv run python render.py
```

---

<sub>Pole Position is a trademark of Bandai Namco Entertainment. This is an unofficial research and entertainment project and is not affiliated with or endorsed by Bandai Namco.</sub>
