"""Compare the two verified P3 starts in sync, then follow the second lap."""

from PIL import Image, ImageDraw

import render
import telemetry
from cabinet import FPS
from graphics import CYAN, GOLD, INK, PAPER, RED, caption, flag, text

CUT = [
    (
        "unchanged",
        77.7,
        "SAME GRID. SAME CAR.",
        "One of these cars|is about to meet a billboard.|The other one's going to earn fifty more seconds.",
    ),
    (
        "grandprix",
        41,
        "GRID POSITION   /   3",
        "We trained a driver for Pole Position.|It qualified third at Fuji,|in sixty point three three seconds.|So we let it race.",
    ),
    (
        "unchanged",
        64,
        "THE QUALIFIER",
        "We left the last set of qualifying controls in charge.|It went straight across the grass|and ran out of time on lap one.",
    ),
    (
        "unchanged",
        101.5,
        "THE SCORE TO BEAT",
        "Eighteen thousand eight hundred and forty points.|That's the score to beat.",
    ),
    (
        "grandprix",
        53,
        "TRAINING FOR TRAFFIC",
        "We started every test from the same boot.|We kept every move through qualifying.|Only the race settings could change.",
    ),
    (
        "grandprix",
        62.5,
        "333 SECTION TRIALS",
        "Three hundred and thirty three trials,|seven seconds of track at a time.|We rewarded points and speed,|and penalized stops.",
    ),
    (
        "grandprix",
        50,
        "SAME CRASH AT LAUNCH",
        "Now watch both runs together.|The original is on the left.|The race driver is on the right.|You're hearing the car on the right.",
    ),
    (
        "grandprix",
        59,
        "ENTRY SPEED",
        "The original gets to three hundred first.|Watch where that puts it|as the road bends to the right.",
    ),
    ("grandprix", 66.6, "CORNER EXIT", "", 6),
    (
        "grandprix",
        73,
        "THE BILLBOARD",
        "Here's the billboard again.|This time the slower car has the advantage.",
    ),
    ("grandprix", 78.6, "THE BILLBOARD", "", 6),
    (
        "grandprix",
        84.6,
        "THE GAP OPENS",
        "Even when it stays on the road,|the new driver has a problem.|It can't see those puddles.|It only looks for pavement.",
    ),
    ("grandprix", 94.7, "WATCH THE CLOCK", "Watch the two clocks.|Four seconds left."),
    ("grandprix", 98, "EXTENDED PLAY", "", 7),
    (
        "grandprix",
        105,
        "LAP TWO",
        "The clock jumped from four to fifty four.|We bought another lap.|And now we have company.",
    ),
    (
        "grandprix",
        115.4,
        "THE NEXT CORNER",
        "Watch the gears.|As the speed drops below a hundred and thirty,|it shifts down.|Then it grabs high gear again.",
    ),
    ("grandprix", 122, "ONE MORE CHECKPOINT?", "", 7),
    (
        "grandprix",
        128,
        "THE LAST STRAIGHT",
        "The clock runs out before the next checkpoint.|The car keeps rolling.|Wait for the final score.",
    ),
    (
        "grandprix",
        -1,
        "11,980 MORE POINTS",
        "Thirty thousand eight hundred and twenty.|Nearly twelve thousand points better.|We earned extended play,|and we still have a race to finish.",
    ),
    (
        "grandprix",
        49,
        "THE MISSING CRASH",
        "But we missed something.|Our stop counter began two seconds late.|Both runs had already crashed|before we started counting.",
    ),
    (
        "launch",
        50,
        "HOLD IT STRAIGHT",
        "So we kept the steering centered|until the car cleared the grid.|Watch the speed on the right.",
    ),
    (
        "launch",
        52.9,
        "THE FIRST TWO SECONDS",
        "When the new car hits one fifty six,|the old one's still at zero.",
    ),
    (
        "launch",
        61,
        "BACK TO TRAINING",
        "We trained again from this start.|The launch was fixed.|The corners still needed work.",
    ),
    (
        "launch",
        89,
        "LAP ONE",
        "There's the first extension.|Now watch how close we come|at the end of lap two.",
    ),
    ("launch", 125, "ONE MORE SECOND", "If we miss this line,|the race ends right here."),
    ("launch", 129, "THE SECOND CHECKPOINT", "", 9),
    (
        "launch",
        138,
        "LAP THREE",
        "Extended play again.|For the first time in our series,|we're racing on lap three.",
    ),
    (
        "launch",
        155,
        "TWO CRASHES",
        "And there goes the second crash.|We made forty one thousand nine hundred and forty points.|Still short of the finish.",
    ),
    (
        "pass",
        140,
        "ONE LAST RUN",
        "One last run.|We tried moving across the road earlier|to get through the traffic on lap three.",
    ),
    (
        "pass",
        151,
        "THE LAST BEND",
        "The car drops into low gear|and pulls away from the edge of the road.|Watch the clock, and listen.",
    ),
    ("pass", 160, "THE RUN TO THE LINE", "", 18),
    (
        "pass",
        -1,
        "WE FINISHED",
        "One second left.|Forty three thousand four hundred points.|J P, we finished.",
    ),
]


def split(f, launch=False):
    im = Image.new("RGB", (1920, 1080), INK)
    d = ImageDraw.Draw(im)
    pair = (
        [("grandprix", "ORIGINAL START", RED), ("launch", "STRAIGHT START", CYAN)]
        if launch
        else [("unchanged", "QUALIFYING SETTINGS", RED), ("grandprix", "RACE TRAINING", CYAN)]
    )
    for i, (name, label, color) in enumerate(pair):
        proof, images, _ = render.load(name)
        _, clock, speed, score, buttons, _ = proof["steps"][f // 6]
        x = 34 + i * 948
        d.rectangle((x - 4, 141, x + 908, 826), color)
        text(d, x, 105, label, 51, color)
        text(d, x + 904, 104, f"TIME   {clock:02}", 41, PAPER, "mono", "rm")
        im.paste(Image.fromarray(images[f]).resize((904, 678), Image.Resampling.NEAREST), (x, 145))
        gear = "HI" if sum(r[4][0] & 1 for r in proof["steps"][: f // 6 + 1]) % 2 else "LO"
        pedal = "GAS" if buttons[0] & 2048 else "BRAKE" if buttons[0] & 1024 else "COAST"
        line = f"{speed} KM/H    {gear}   /   {pedal}" if clock else "TIME EXPIRED"
        text(d, x, 905, line, 54, PAPER)
        text(d, x + 904, 905, f"{score:,}", 65, GOLD, "din", "rm")
    return im


def direct(shots, cues):
    for i, shot in enumerate(shots):
        launch = shot[4] in ("HOLD IT STRAIGHT", "THE FIRST TWO SECONDS")
        if not launch and i not in (0, *range(6, 14)):
            yield from telemetry.program(False)([shot], cues)
            continue
        t, length, _, start, heading, _, _ = shot
        for j in range(length):
            f = start + int(j * FPS / render.RATE)
            compare = heading == "THE FIRST TWO SECONDS"
            im = split(3270 if compare else f, launch)
            d = ImageDraw.Draw(im)
            flag(d, 40, 18, 10)
            text(d, 122, 39, "POLE POSITION   /   FUJI", 44)
            if compare:
                heading_label = "FREEZE FRAME   /   2.3 S AFTER LAUNCH"
            else:
                heading_label = heading
            text(d, 1885, 39, heading_label, 44, GOLD, "din", "rm")
            now = (t + j) / render.RATE
            for a, b, s in cues:
                if a - 0.08 <= now < b + 0.12:
                    caption(im, s, False)
                    break
            yield im
