<div align="center">

# 🏁 POLE POSITION AI GRAND PRIX

### Language models take the wheel at Fuji Speedway. No human on the controls.

**The models steer, brake and shift gears. The real 1982 arcade game decides who crashes.**

Every few frames the race pauses, the model reads the track, and it picks its next inputs. A referee records every decision so any lap can be replayed frame for frame.

[**🎯 The plan**](#-the-plan) · [**🏆 The league**](#-the-league) · [**🛠 How it works**](#-how-it-works) · [**▶ Run it yourself**](#-run-it-yourself)

![Game](https://img.shields.io/badge/GAME-Pole%20Position%20%28Arcade%2C%201982%29-ff785c?style=flat-square)
![Emulator](https://img.shields.io/badge/EMULATOR-MAME-6de8dc?style=flat-square)
![Status](https://img.shields.io/badge/STATUS-early%20build-ffcf7d?style=flat-square)
![ROM](https://img.shields.io/badge/ROM-bring%20your%20own-555555?style=flat-square)

</div>

---

> **Status: early build.** This repo is new. There's no code, footage or results yet. Everything below is the plan, and this README will be updated as real races are run.

## 🎯 The plan

Pole Position is a good test of planning, and not just reflexes:

- **Qualify first.** You get one timed lap. Finish in the top eight or you don't start the race.
- **Corners punish speed.** Take a bend in high gear at top speed and you slide onto the grass or into a billboard.
- **Traffic.** Rival cars block the racing line, and touching one means a fiery crash.
- **The clock.** Each checkpoint adds time. Run out and the race ends.

Here are the questions we want the races to answer:

1. Does a model **slow down before a corner**, or only after it hits the billboard?
2. Does it **use low gear** at all, or leave it in high gear the whole time?
3. Can it **qualify**? Does it even understand that qualifying is a separate lap?
4. When a model *says* "I'll brake for the turn", does it actually brake?

## 🏆 The league

The plan is to use the same field of small local models (run through Ollama) as the [SF2](https://github.com/binRick/sf2) and [Contra](https://github.com/binRick/contra) projects. That makes the results comparable across games.

| Event | Format |
|---|---|
| **Qualifying** | One timed lap per model, ranked by lap time |
| **Race** | Four laps of Fuji Speedway against the built-in CPU traffic |
| **Control run** | A scripted driver on the same seed, as a baseline |

Every result will come with a replay that anyone can verify.

## 🛠 How it works

```
MAME (Pole Position ROM)
   │  Lua script reads RAM: speed, gear, track position, curve ahead, nearby cars, time left
   ▼
Referee (Python)
   │  pauses every N frames → builds a short text summary of the race → asks the model
   ▼
Model (Ollama)
   │  replies with steer / accelerate / brake / gear for the next N frames
   ▼
Referee → MAME inputs → logs every decision for frame-exact replay → video renders
```

- **Text, not vision.** The models get facts read from game memory, not screenshots.
- **Deterministic.** The race is seeded and inputs are recorded, so every race replays exactly.
- **Honest scoring.** We record what the model *said*, what it *pressed*, and what the *game did*, side by side.

## ▶ Run it yourself

Coming once the first build lands. You will need:

- MAME
- Python 3.12+
- [Ollama](https://ollama.com) with at least one small model pulled
- **Your own legally obtained Pole Position ROM.** No ROMs are included or linked here.

## 📺 Videos

Exhibition races and Shorts will be linked here when they're published.

---

<sub>Pole Position is a trademark of Bandai Namco Entertainment. This is an unofficial research and entertainment project and is not affiliated with or endorsed by Bandai Namco.</sub>
