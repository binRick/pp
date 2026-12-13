"""Editorial sequences for the learned driver. Empty lines keep the original arcade audio."""

LONG = [
    (
        "firstgrid",
        36.9,
        "THE LAST CAR",
        "One car between us|and the end of qualifying.|We trained this driver on hundreds of attempts.|And it does that.",
    ),
    (
        "gemma",
        9,
        "WHERE WE STARTED",
        "Five language models tried to qualify|in Pole Position.|Gemma won our test with seven thousand|one hundred and thirty points.|Nobody made the grid.",
    ),
    (
        "rookie",
        2,
        "A NEW DRIVER",
        "So we built a specialist for Fuji.|The language models sit this one out.|This car gets a small steering controller|and a chance to learn by racing.",
    ),
    (
        "rookie",
        9,
        "SIX FRAMES",
        "Instead of waiting thirty frames,|it makes a decision every six.|It looks for the edges of the gray pavement|and estimates how fast the road is moving sideways.",
    ),
    (
        "rookie",
        25,
        "SURVIVAL OF THE FASTEST",
        "We try twenty sets of driving settings.|Keep the five highest scores.|Mix their settings, change a few,|and send the next group out.",
    ),
    (
        "points",
        0,
        "THE RACING LINE",
        "After two hundred attempts,|we give it another choice.|It can aim a little to the left or right|instead of chasing the center line.",
    ),
    (
        "points",
        16.8,
        "CORNER ENTRY",
        "Three hundred and twenty more trials.|Here comes the problem.|The car is still doing almost three hundred|as the road turns left.",
    ),
    (
        "points",
        38,
        "THE SECOND STOP",
        "And now there's traffic.|We trained it to find pavement.|We gave it no way to tell|whether another car was already there.",
    ),
    (
        "points",
        55,
        "THE WRONG TARGET",
        "This run has more than twelve thousand points.|It even tops the high score table.|Look at the blank space under time.|It still didn't qualify.",
    ),
    (
        "firstgrid",
        5,
        "TRAIN ONE SECTION AT A TIME",
        "So we split the drive into sections.|Keep a few good starts.|Try different ways to take the next bend.|Carry the best combinations forward.",
    ),
    (
        "firstgrid",
        16.7,
        "JP WAS RIGHT",
        "Watch the pedal here.|J P asked for better braking.|This time the car gets on the brakes|before the worst of the turn.",
    ),
    (
        "firstgrid",
        36,
        "ONE MORE CHANCE",
        "Back to that crash.|It looks like another failed attempt.|But look at the clock,|and watch the car drop into low gear.",
    ),
    ("firstgrid", 44, "LISTEN TO THE CABINET", "", 9),
    (
        "firstgrid",
        46.6,
        "WE QUALIFIED",
        "Sixty seven point four seven seconds.|Seventh on the grid.|Four hundred bonus points.|That is a real race start.",
    ),
    (
        "fastest",
        10,
        "CHANGE THE TARGET",
        "Now we can ask the game for a lap time.|We rank drivers by that number.|We also vary when the car changes lanes|on the final straight.",
    ),
    (
        "fastest",
        30,
        "A CLEAN RUN",
        "Here is the faster run,|from the original starting signal.|Listen for the voice J P remembered.",
    ),
    ("fastest", -4.587, "PREPARE TO QUALIFY", "", 6),
    (
        "fastest",
        1.413,
        "LOW TO HIGH",
        "The first shift comes two and a half seconds in.|The car has no map of the other drivers.|It follows the road with settings|tuned to this exact start.",
    ),
    ("fastest", 11, "TRAFFIC AHEAD", "", 7.2),
    (
        "fastest",
        18,
        "THREE BRAKE COMMANDS",
        "Three brake commands.|Just under three tenths of a second.|The speed drops from two eighty nine|to two twenty seven.",
    ),
    ("fastest", 26, "THE RUN TO THE LINE", "", 7.7),
    (
        "fastest",
        33,
        "THE FINAL PASS",
        "Last time, contact here cost us a restart.|This time the car keeps moving.|Watch the gap at the line.",
    ),
    ("fastest", 41, "THE QUALIFYING CALL", "", 9),
    (
        "fastest",
        50,
        "FROM SEVENTH TO FOURTH",
        "Sixty one point three three.|Six point one four seconds quicker.|Fourth on the grid.|A thousand bonus points.",
    ),
    (
        "fastest",
        56.5,
        "THE RACE BEGINS",
        "And there's the next problem.|A grid full of cars.|We trained for one qualifying lap|from one starting state.|Racing through traffic is a different test.",
    ),
    (
        "fastest",
        36,
        "THE RESULT",
        "We replayed the drive from a fresh boot.|Every button, every frame,|and every audio sample matched.|J P, we made the race.",
    ),
]
SHORT = [
    (
        "firstgrid",
        40,
        "WE HIT THE CAR",
        "After hundreds of trials,|our driver crashed|with the finish line in sight.",
    ),
    (
        "firstgrid",
        45,
        "STILL ALIVE",
        "It shifted down and qualified|in seventh place.|We wanted another shot.",
    ),
    ("fastest", -4.587, "SOUND ON", "", 4.6),
    (
        "fastest",
        17.3,
        "BRAKE EARLY",
        "We trained a controller|just for this track.|Three brake commands|before the hard left.",
    ),
    ("fastest", 37, "NO CONTACT", "This time, it clears the traffic.|Listen to the game."),
    ("fastest", 42, "WE QUALIFIED", "", 7),
    (
        "fastest",
        50,
        "FOURTH PLACE",
        "Fourth on the grid.|Six seconds faster.|Now we have to survive|the actual race.",
    ),
]

LONG[-1:-1] = [
    (
        "refined",
        32.5,
        "ANOTHER 750 TRIALS",
        "We kept training.|Seven hundred and fifty more attempts,|adjusting steering, shift points,|and where each section begins.",
    ),
    ("refined", 41.1, "THIRD ON THE GRID", "", 7),
    (
        "refined",
        48.1,
        "ONE SECOND FASTER",
        "Sixty point three three.|Exactly one second quicker.|Third on the grid.|That's our best verified lap.",
    ),
]
SHORT[-1] = (
    "fastest",
    50,
    "FOURTH PLACE",
    "Fourth on the grid.|Six seconds faster.|But we squeezed out one more second.",
)
SHORT.append(
    (
        "refined",
        42,
        "THIRD PLACE",
        "Sixty point three three.|Third place on the starting grid.|J P, we qualified.",
    )
)
