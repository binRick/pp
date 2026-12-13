"""The second film. Each dual view is locked to the same frame of the named rival."""

CUT = [
    (
        "tap",
        7.6,
        "CAN WE SAVE THIS TURN?",
        "Three hundred and one kilometers an hour.|The road turns right.|The driver says, centered.|Stand by for impact.",
    ),
    (
        "tap",
        31,
        "PIT REQUEST",
        "J P sent two instructions for our driver.|Hit the brakes. Shift smarter.|Let's find out which one buys us time|in Pole Position.",
    ),
    (
        "tap",
        0,
        "THE ORIGINAL DRIVE",
        "This is Kwen, a language model.|It gets a text update|every half second of game time.|It can steer for four frames,|then it has to let go.",
    ),
    (
        "tap",
        0,
        "THE EARLY SHIFT",
        "Decision six. The instructions say|to wait for a hundred and seventy.|Kwen shifts at a hundred and fifty one,|then stays in high gear for the entire run.",
        6,
    ),
    (
        "tap",
        -1,
        "THE TARGET",
        "One hundred and nineteen decisions.|All gas. No brakes.|Six thousand three hundred and seventy points.|And no place on the starting grid.",
    ),
    (
        "brake",
        3.8,
        "ONE INPUT CHANGES",
        "First, an experiment.|Replay every steering tap in order.|Keep the original gear choices.|Let a script control the brake.",
    ),
    (
        "brake",
        0,
        "BRAKE TRIGGER",
        "At two hundred and ten or faster,|we check two strips of pavement.|If either drifts too far from center,|or disappears, we brake.",
        19,
    ),
    (
        "brake",
        8.2,
        "SAME CORNER",
        "Watch the speed on the right.|One brake command takes it|from three hundred and one|to two hundred and fifty six.|Both cars still hit zero.",
    ),
    (
        "brake",
        -1,
        "FOUR BRAKE CALLS",
        "The script brakes four times.|It finishes two hundred and twenty points behind.|That first warning came|when the car was already wide.",
    ),
    (
        "delay",
        0,
        "WAIT ONE SECOND",
        "Now we leave the gas on.|Change just the timing of the shift.|Wait two more decisions.|That's one second in the game.",
    ),
    (
        "delay",
        7.4,
        "THE SAME STEERING",
        "Same hands on the wheel.|But the taps land on a different part of the road.|The original car stops.|The other one keeps going.",
    ),
    (
        "delay",
        15.6,
        "THE FIRST STOP",
        "The first stop moves|from decision twenty one to thirty seven.|That's nearly eight extra seconds|before the speed hits zero.",
    ),
    (
        "delay",
        -1,
        "ONE LATER SHIFT",
        "The delayed shift alone|earns five hundred and thirty extra points.|Can we get more by dropping into low gear|when the car slows down?",
    ),
    (
        "recover",
        9.1,
        "RECOVERY TEST",
        "Try that with the original early shift.|Drop to low below a hundred and thirty.|Climb back to high at a hundred and seventy.|The score actually falls to six thousand one eighty.",
    ),
    (
        "gear",
        15,
        "AUTOMATIC GEARS",
        "Now combine that recovery rule|with the later first shift.|Here the two cars reach the same crash.|Watch how much faster low gear gets us moving.",
    ),
    (
        "gear",
        -1,
        "THE GEAR TEST",
        "Seven thousand one hundred and ten.|That's another two hundred and ten points|on top of the delayed shift.|The same recovery rule helped on this path.",
    ),
    (
        "both",
        7.8,
        "ADD THE BRAKES",
        "Add our brake rule to those automatic shifts.|The car avoids that first stop,|but spends a long time crawling on the shoulder.|Watch the score gap open.",
    ),
    (
        "both",
        -1,
        "FIXED STEERING",
        "Brakes and gears together|finish eight hundred and sixty points|behind gears alone.|Change the speed and those recorded taps|can steer you into trouble.",
    ),
    (
        "coach",
        0,
        "PIT RADIO ONLINE",
        "Time to give the wheel back to Kwen.|This time we put the pedal and gear advice|in every prompt.|The model can ignore it.|Every button comes from its answer.",
    ),
    (
        "coach",
        0,
        "THE FIRST ORDER",
        "Decision nineteen. The pit says brake.|Kwen chooses right, high gear, and brake.|Its explanation is still just one word.|Centered.",
        19,
    ),
    (
        "coach",
        8.8,
        "DOWNSHIFT",
        "It brakes twice. Then steers left,|even as the road moves right.|At a hundred and eighteen,|it shifts back down.|The reason? Follow orders.",
    ),
]
PAIRS = {
    "ONE INPUT CHANGES": "tap",
    "SAME CORNER": "tap",
    "FOUR BRAKE CALLS": "tap",
    "WAIT ONE SECOND": "tap",
    "THE SAME STEERING": "tap",
    "THE FIRST STOP": "tap",
    "ONE LATER SHIFT": "tap",
    "RECOVERY TEST": "tap",
    "AUTOMATIC GEARS": "delay",
    "ADD THE BRAKES": "gear",
}

CUT += [
    (
        "coach",
        24,
        "A HUNDRED LEFTS",
        "From decision twenty to the end,|the road sensor keeps calling for a move right.|Kwen taps left a hundred times in a row.|Its favorite description of this maneuver? Fast.",
    ),
    (
        "coach",
        -1,
        "RADIO RESULTS",
        "It followed every pedal and gear order.|Final score, four thousand five hundred.|That's eighteen hundred and seventy points|below the original drive.",
    ),
    (
        "gear",
        7.5,
        "WHAT WORKED",
        "One later shift did most of the work|in our best replay.|To test the brakes properly,|we need steering that adapts|when the car slows down.",
    ),
    (
        "coach",
        29,
        "END OF TEST",
        "J P, the driver can brake.|It can shift.|It still needs help telling left from right.|You can sleep tonight.",
    ),
]

SHORT = [
    (
        "tap",
        7.5,
        "IT NEVER BRAKED",
        "Our language model drove|an entire qualifying run|without touching the brakes.|J P had a suggestion.",
    ),
    (
        "coach",
        2,
        "GIVE IT A PIT CREW",
        "Tell it when to brake,|and when to shift.|We put both instructions|in every prompt.",
    ),
    ("coach", 0, "IT SAID BRAKE", "First turn. The model|actually hits the brakes.|Twice.", 19),
    ("coach", 9.3, "BACK TO LOW", "It even shifts down.|Now watch the steering.|The road is on the right."),
    (
        "coach",
        24,
        "100 LEFT TAPS",
        "From here to the finish,|it only turns left.|A hundred left taps in a row,|starting at decision twenty.",
    ),
    (
        "coach",
        -1,
        "1,870 POINTS LOST",
        "The model obeyed|every pit command,|and lost eighteen hundred|and seventy points.|Sleep well, J P.",
    ),
]
