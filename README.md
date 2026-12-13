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

**[We finished all three laps!](https://youtu.be/Otuko7BvSUk)** After five language models missed the cutoff, a small controller trained specifically for Fuji earned **third on the grid in 60.33 seconds**. After further training it completed the race in **185.78 seconds** with **one second left** and **43,400 points**. [See how the training worked](#training-at-fuji).

**Five-model result.** Gemma 3 4B posted **7,130**, beating Qwen by 760 and the no-steering script by 1,130. Nobody qualified. Gemma even edged out the best scripted shift test by 20 points.

**Original experiment.** Qwen3 4B scored 3,440 with long steering inputs and **6,370** with short taps and a rewritten prompt. The script scored 6,000. Neither model run qualified. Across all 238 decisions, Qwen chose gas every time.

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

The second prompt changed the wording, categorized small offsets as centered and asked for shorter explanations. We also shortened the steering pulse. These runs show the combined result. Isolating each change needs more trials.

### Five models at Fuji

One attempt per model, with the exact prompt and four-frame steering taps from Qwen's second run. The Qwen recording is reused. Each driver starts with the same observations. Once the controls differ, the cars encounter different situations. The emulator waits for each reply, so inference time costs no game time. All five runs have 119 decisions and use local Ollama models at temperature zero.

| Driver | Posted score | Gas | Brake | Coast | Shifts | Ollama digest prefix |
|---|---:|---:|---:|---:|---:|---|
| [gemma3:4b](tapes/gemma.jsonl) | 7,130 | 119 | 0 | 0 | 4 | `68ceab7e468a` |
| [qwen3:4b](tapes/tap.jsonl) | 6,370 | 119 | 0 | 0 | 1 | `359d7dd4bcda` |
| [granite3.3:2b](tapes/granite.jsonl) | 0 | 0 | 0 | 119 | 0 | `07bd1f170855` |
| [llama3.2:3b](tapes/llama.jsonl) | 0 | 2 | 117 | 0 | 1 | `a80c4f17acd5` |
| [smollm2:1.7b](tapes/smol.jsonl) | 0 | 0 | 119 | 0 | 0 | `cef4a1e09247` |

**How Gemma pulled ahead.** It stayed in low gear for the first 28 decisions. On decision 24 the near reading was just 6 pixels right, but the far reading was 52 pixels right. Gemma made five consecutive right taps at around 182 km/h. By its first upshift it led Qwen by 50 points. By decision 45 that lead was 700. Gemma hit zero twice and downshifted at the next decision both times. Both models chose gas 119 times.

| Decision | Gemma points | Qwen points | Difference |
|---|---:|---:|---:|
| 19 | 1,180 | 1,670 | −490 |
| 29 | 2,030 | 1,980 | +50 |
| 45 | 3,190 | 2,490 | +700 |
| Posted | 7,130 | 6,370 | +760 |

The first three rows use the score seen *before* the model chose its input. [stats.py](stats.py) lists the posted score and score at the cutoff separately. Its speed statistics use decision samples in km/h. A stop counts a transition from positive speed to zero during an interval. The `toward` column counts taps toward the near reading when it exceeds 8 pixels in either direction. This is a sensor agreement measure. A bend can call for steering away from that reading.

**Three ways to score zero.** Granite steered left and coasted for the whole countdown. SmolLM2 held the brake and kept the wheel straight. Their final 120 frames and audio have matching hashes. Llama reached 19 km/h, upshifted, braked on decisions 2–118, then selected gas on the last decision. Every one of its explanations was the literal text `/no_think` from the original prompt.

**A second test with identical inputs.** We sent each model the observations from Qwen's decisions 1, 19 and 22, first with the original prompt, then with just the literal `/no_think` removed. Ollama's `think` option stayed false. These [30 replies](tapes/probes.jsonl) never touched the controls. The board below shows the first prompt in each pair.

| Model | At rest on the grid | Right bend at 301 km/h | At rest after impact | Different controls on second prompt |
|---|---|---|---|---|
| Qwen | Left, gas, low | Left, gas, high | Left, gas, high | Recovery |
| Gemma | Straight, gas, low | Right, gas, high | Right, gas, low | None |
| Granite | Left, coast, low | Right, coast, high | Right, coast, low | Recovery |
| Llama | Right, gas, low | Right, brake, high | Right, brake, high | Start |
| SmolLM2 | Straight, brake, low | Right, brake, high | Right, brake, high | Start |

Four of 15 pairs differed on at least one control. None changed at the bend. Even the unchanged prompt produced a different Qwen turn from the original tape. The evidence supports exact replay of recorded decisions. A new inference can give a different answer, and these pairs alone cannot separate prompt effects from that variability.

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

## Training at Fuji

JP suggested better braking and shifting. The experiment started with five language models, then switched to a small feedback controller. The search changed steering gains, lane offsets, speed targets and shift thresholds. It never updated a language model. The training and replay use **one deterministic boot**, so these results say little about unfamiliar traffic.

| Selected replay | What changed | Cabinet lap time | Starting grid | Bonus |
|---|---|---:|---:|---:|
| [Points](tapes/racer/points.plan) | Aim off center to hold a line | Did not qualify | — | — |
| [Section training](tapes/racer/firstgrid.plan) | Keep several strong approaches to the next corner | 67.47 s | 7th | 400 |
| [Lap time](tapes/racer/fastest.plan) | Rank by the cabinet’s results screen | 61.33 s | 4th | 1,000 |
| [Refinement](tapes/racer/refined.plan) | Try 750 more changes to timing and control | 60.33 s | 3rd | 1,400 |

Each selected driver reads road edges and the speed display every six frames. It adjusts the steering pulse, changes gear and chooses gas, coast or brake. The fourth-place run applied three consecutive brake commands, just under 0.30 seconds. The game clock advances at a different rate from video playback. Lap times and grid positions above come directly from the results panel.

**The race.** Two runs use identical inputs through frame 3,239, including a crash right off the grid. The first keeps the final qualifying settings and posts 18,840. The second tries different settings over 333 section trials. It reaches the checkpoint with four on the clock, gets another 50 and posts 30,820. Both runs end before the finish. The original section search counted stops only after the shared launch. The replay records the whole start.

**A better start.** With a straight launch the car reached 156 km/h while the original was stopped. Two more runs with shorter training sections had scored 31,550 and 31,090 before the launch fix. Retraining with the fix got us to lap three. The clock went from 12 to 62 and then from 1 to 61. This [run](tapes/racer/launch.proof) posted **41,940**, including a 1,250-point passing bonus.

**Finishing the race.** A later run scored 43,180 but timed out within sight of the finish line. We moved the lane change earlier. The [final controller](tapes/racer/pass.plan) made both checkpoints and reached GOAL with **1 second remaining**. The [replay](tapes/racer/pass.proof) records the cabinet’s race time of 185.78 seconds. The score rose from 41,850 to 43,400 with 27 passes at 50 points each and 200 points for the remaining second. The number one on the high-score screen is the entry on that machine’s leaderboard.

### Reproduce the search

Set up the emulator as described below. Replay needs only the tracked [plans and proofs](tapes/racer) and your matching local core and ROM. Each proof includes the decision trace, checksums, lap time, starting position and a digest of the captured lead-in audio, all driven frames and their audio. An existing proof is never overwritten. The per-generation JSON files contain trial scores. A lap time of 9999 marks a missed cutoff. For a quick verification without writing any movie frames, use `uv run python champion.py pass --audit`.

```sh
# Cold-boot replays generate local captures for the edit.
for name in rookie points firstgrid fastest refined unchanged grandprix sprint precision launch final pass; do
    uv run python champion.py "$name" --verify
done
uv run python lights.py

# Optional retraining in a separate checkout with fresh build logs.
uv run python racer.py
uv run python racer.py --lane --seed 42 --generations 16 --log build/lane.jsonl
uv run python stages.py
uv run python pole.py
uv run python champion.py --select
uv run python refine.py
uv run python champion.py --select
uv run python grandprix.py
uv run python grandprix.py --select grandprix
for stage in sprint precision launch final pass; do
    uv run python grandprix.py "--$stage"
    uv run python grandprix.py --select "$stage"
done
```

The 11 tracked search logs cover 4,362 trials, including partial laps. The search runs up to five isolated emulator processes. The first two passes try 200 and 320 controllers. The next searches extend several candidate runs section by section, optimize the lap time, then train in traffic. The logs use exclusive creation. Run `champion.py NAME` once to record a new plan under an unused name, then add `--verify` on a fresh boot.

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
for tag in granite3.3:2b llama3.2:3b smollm2:1.7b gemma3:4b; do
    ollama pull "$tag"
    uv run python race.py "build/$tag.jsonl" --words --pulse 4 --model "$tag"
done
uv run python probes.py build/my-probes.jsonl
uv run python race.py build/my-coach.jsonl --words --pulse 4 --coach
for mode in brake delay recover gear both; do
    uv run python race.py "build/my-$mode.jsonl" --assist "$mode"
done
```

The fetch script downloads the current Apple Silicon nightly and preserves an existing core. The recordings use MAME 2003-Plus build `5c844d2`. A different nightly may have a different hash. Replay requires the exact ROM and core checksums in the first line of each tape. New recordings can use a compatible newer build. The original model tag was `qwen3:4b` (Ollama digest prefix `359d7dd4bcda`). Model answers can change between recordings.

## 📺 Videos

Watch on YouTube · [I Let an AI Drive Pole Position. It Never Hit the Brakes.](https://youtu.be/hYbHU6wNy4I)

| Video | Format | Story |
|---|---|---|
| [`grid`](https://youtu.be/KLjayIfzy-8) | 1920×1080 | Five models, paired replays and 30 shared-situation prompts |
| [`pit-stop`](https://youtu.be/ATeyvLzLnMg) | 1920×1080 | JP's request, including five controlled changes and a fresh Qwen run |
| [`hundred-lefts`](https://youtu.be/Pitv185Pr1k) | 1080×1920 | The driver follows orders and steers the wrong way 100 times |
| [`starting-line`](https://youtu.be/ioulJ5_VDGo) | 1080×1920 | Granite and Llama go head to head |
| [`qualifying`](https://youtu.be/MuO6wurYEcc) | 1920×1080 | From missing the cutoff to third on the grid |
| [`made-it`](https://youtu.be/YiwWnYG3u48) | 1080×1920 | The original arcade voice and three qualifying laps |
| [`traffic`](https://youtu.be/Otuko7BvSUk) | 1920×1080 | From a crash at the lights to finishing all three laps |
| `renders/story.mp4` | 1920×1080 | Building the controller, reading the road and comparing results |
| `renders/duel.mp4` | 1920×1080 | Both Qwen drives from start to results, side by side with run 2 audio |
| `renders/wrong-way.mp4` | 1080×1920 | Why did it turn left on a straight? |
| `renders/turn-one.mp4` | 1080×1920 | Can it beat the script that never steers? |

The panel shows telemetry **at the decision**, held until the next response. The game HUD keeps moving. The narrated edits include captions, matching SRT files and marked freeze frames. [story.py](story.py) contains the edit list. Videos, ROMs, voice files and emulator binaries stay outside Git.

**Arcade audio.** The qualification film includes the cabinet’s “Prepare to qualify” call with the narrator silent. The game says this before a lap starts. The call itself is no indication of success. [cabinet_call.py](cabinet_call.py) captures the original pre-lap audio from the local ROM to `renders/prepare-to-qualify.wav`, outside Git.

Browse more AI gameplay on YouTube · [Racing](https://www.youtube.com/playlist?list=PLZGJ7iUqs-XQ) · [Fighting](https://www.youtube.com/playlist?list=PLEh0G2dScvOU) · [Arcade shooters](https://www.youtube.com/playlist?list=PLGvCeb0I07_s) · [Action and adventure](https://www.youtube.com/playlist?list=PLLQEu1RecEDE) · [Strategy and experiments](https://www.youtube.com/playlist?list=PLN40aVbOGUyE)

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

# Follow-ups have a separate Onyx voice cache and a light stereo modulation effect.
for name in granite llama smol gemma brake delay recover gear both coach; do
    uv run python race.py "tapes/$name.jsonl" --replay --capture "build/$name.npz"
done
uv run python episodes.py check
# Review the phonemes before generating the voice.
uv run python episodes.py speak
# Run the cold-boot replays and lights.py above before the last three cuts.
for name in grid pit-stop hundred-lefts starting-line qualifying made-it traffic; do
    uv run python episodes.py "$name"
done
uv run python cabinet_call.py
```

---

<sub>Pole Position is a trademark of Bandai Namco Entertainment. This is an unofficial research and entertainment project and is not affiliated with or endorsed by Bandai Namco.</sub>
