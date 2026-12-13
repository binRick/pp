"""Edit decisions. Each shot is (tape, start in seconds, heading, narration, optional held decision)."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BUILD = Path("build")
VOICE = BUILD / "voice"
LONG = [
    (
        "hold",
        11.1,
        "THE FIRST CRASH",
        "My language model explained|how to stay in the middle of the road.|Watch where it actually put the car.",
    ),
    (
        "control",
        0,
        "CAN IT QUALIFY?",
        "J P suggested Pole Position.|One lap of Fuji Speedway,|in the original arcade game.|Could a language model qualify?",
    ),
    (
        "control",
        5.5,
        "NO STEERING",
        "First, a control run.|This little script floors it, shifts up,|and never touches the wheel.|There's the first corner.",
    ),
    (
        "control",
        -1,
        "THE TARGET",
        "Even after that crash, the game puts you back on the track.|Doing absolutely nothing with the wheel|still earns six thousand points.",
    ),
    (
        "tap",
        0,
        "BUILDING THE DRIVER",
        "So how do you give a chatbot a steering wheel?|I connected Python to the emulator.|Every thirty frames, the whole game stops.",
    ),
    (
        "tap",
        4,
        "READING THE ROAD",
        "Speed and score come from the game's memory.|To find the road, I look for gray pavement|in two strips of the picture.",
    ),
    (
        "tap",
        7,
        "READING THE ROAD",
        "One strip tells me where the road is now.|The other looks up the track.|Both become text for Kwen, a local language model.",
        16,
    ),
    (
        "hold",
        0,
        "THREE CONTROLS",
        "Kwen picks a direction, a pedal, and a gear.|It also has to explain the choice.|The replay cuts out the wait for each answer.",
    ),
    (
        "hold",
        0,
        "THE WRONG WAY",
        "Look at decision five.|The middle of the road is forty three pixels to the right.|Kwen says it's aiming for the center.|It turns left.",
        5,
    ),
    (
        "hold",
        8.7,
        "STUCK ON THE GRASS",
        "Now the road is way off to the right.|Kwen keeps choosing straight ahead.|Pretty soon, something gets in the way.",
    ),
    (
        "tap",
        0,
        "TAKE TWO",
        "For the second run, I spelled out left and right.|I also turned a thirty frame yank on the wheel|into a four frame tap.",
    ),
    (
        "tap",
        5.8,
        "THE FIRST BEND",
        "Same model, same starting line.|This time it finds high gear.|Watch the speed as we get to the bend.",
    ),
    (
        "tap",
        8,
        "DECISION 19",
        "There. Three hundred and one kilometers an hour.|It picks right, into the turn.|But look at the pedal. Gas.",
        19,
    ),
    (
        "tap",
        8.9,
        "TOO LATE",
        "Four frames of steering.|Then the input lets go.|The car ends up exactly where the script did.",
    ),
    (
        "tap",
        30.5,
        "A BLIND SPOT",
        "There's a catch.|The text describes the pavement,|but leaves out every billboard.|Kwen has no idea what it's about to hit.",
    ),
    (
        "hold",
        -1,
        "RUN 01   /   3,440",
        "In the first run, Kwen never once shifted up.|It finished with three thousand|four hundred and forty points.",
    ),
    (
        "tap",
        42,
        "THE COMEBACK",
        "In the second, it spent almost the entire run in high gear.|The target is six thousand.|Keep an eye on the score.",
    ),
    (
        "tap",
        -1,
        "BEAT THE SCRIPT?",
        "Two ticks left on the clock.|It sneaks past the script.|And the game adds another sixty points|after the clock hits zero.",
    ),
    (
        "tap",
        8.1,
        "6,370 POINTS",
        "Six thousand three hundred and seventy.|That's a win by three hundred and seventy points.|Still no qualifying lap.",
    ),
    (
        "tap",
        6.6,
        "THE MISSING INPUT",
        "Across both runs, Kwen chose the gas pedal|two hundred and thirty eight times.|Next challenge?|Get it to brake. Just once.",
    ),
]
WRONG = [
    (
        "hold",
        11,
        "IT SAID WHAT?",
        "I gave a language model|the wheel in Pole Position.|Here's why you should always|check the replay.",
    ),
    (
        "hold",
        0,
        "THE SETUP",
        "Every half second,|I pause the game|and tell Kwen where the road is.|It tells me which way to steer.",
    ),
    (
        "hold",
        0,
        "DECISION 05",
        "The road is forty three|pixels to the right.|Its plan? Stay centered.|Its move? Left.",
        5,
    ),
    (
        "hold",
        9.6,
        "WATCH THE SIGN",
        "Now it wants to keep|going straight.|That's a very optimistic way|to approach a billboard.",
    ),
    (
        "tap",
        2,
        "FOUR FRAME TAPS",
        "So I gave it shorter|steering taps and spelled out|the directions.|Same driver. Much better start.",
    ),
    (
        "tap",
        8.4,
        "SAME PROBLEM?",
        "This time it turned|the right way.|At three hundred kilometers an hour.|Still on the gas.",
    ),
]
TURN = [
    (
        "control",
        7.4,
        "NO STEERING",
        "Can a chatbot beat|a driver who never turns?|Here's what it has to beat.",
    ),
    (
        "control",
        -1,
        "6,000 POINTS",
        "Full gas, automatic shifts,|zero steering.|Somehow that gets|six thousand points in Pole Position.",
    ),
    (
        "tap",
        0,
        "GIVE IT THE WHEEL",
        "Now Kwen gets the speed|and two estimates of|where the road is. Just text.|It picks the gear,|the pedal, and the steering.",
    ),
    (
        "tap",
        7.5,
        "TURN ONE",
        "It can only tap the wheel|for four frames at a time.|Here's the first real test.",
    ),
    (
        "tap",
        40,
        "FULL THROTTLE",
        "It crashed at the same corner|as the script.|And it never once picked the brakes.|But watch the score.",
    ),
    (
        "tap",
        -1,
        "CAN IT CATCH UP?",
        "Six thousand to beat.|It goes past with two ticks left,|and the game gives it|another sixty points at the end.",
    ),
    ("tap", 7, "6,370 POINTS", "Kwen wins by three hundred|and seventy.|It still didn't qualify."),
]
CUTS = {"story": LONG, "wrong-way": WRONG, "turn-one": TURN}


def clip(text):
    return VOICE / (hashlib.sha256(text.replace("|", " ").encode()).hexdigest()[:16] + ".wav")


def prepare(action, voice="am_puck", speed=1.05, effect=None):
    VOICE.mkdir(parents=True, exist_ok=True)
    lines = [s[3].replace("|", " ") for cut in CUTS.values() for s in cut if s[3] and not clip(s[3]).exists()]
    if not lines:
        return
    if action == "check":
        (BUILD / "lines.txt").write_text("\n".join(lines))
        subprocess.run(["bash", "build/kokoro.sh", "check", "-f", "build/lines.txt"], check=True)
        return
    jobs = [[str((BUILD / clip(t).name).resolve()), t] for t in lines]
    (BUILD / "job.json").write_text(json.dumps({"voice": voice, "speed": speed, "lines": jobs}))
    subprocess.run(["bash", "build/kokoro.sh", "speak", "build/job.json"], check=True)
    tails = Path.home() / ".claude/skills/mixing-glitch-free-voiceovers/vo_tails.py"
    for path, text in jobs:
        subprocess.run([sys.executable, tails, "trim", path, clip(text)], check=True)
        if effect:
            effect(clip(text))
            subprocess.run([sys.executable, tails, "trim", clip(text), clip(text)], check=True)
    subprocess.run([sys.executable, tails, "check", *VOICE.glob("*.wav")], check=True)


if __name__ == "__main__":
    prepare(sys.argv[1])
