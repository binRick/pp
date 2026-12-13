"""Five-driver comparison and a vertical head-to-head."""

CUT = [
    (
        "llama",
        0,
        "WHO WILL EVEN START?",
        "Five language models. One qualifying lap.|One driver hits the brakes|a hundred and seventeen times.|It scores exactly zero points.",
    ),
    (
        "granite",
        3,
        "ANOTHER PLAN",
        "The other car has a plan.|Maintain stability.|It does that perfectly.|The speedometer never moves.",
    ),
    (
        "tap",
        0,
        "THE DRIVING TEST",
        "This is the original Pole Position,|running in an emulator.|Can any of these models qualify at Fuji?|And what does a driver have to do|to beat a script that never steers?",
    ),
    (
        "control",
        6.6,
        "THE SIX THOUSAND CLUB",
        "Here's the script. Hold the gas.|Shift at a hundred and seventy.|Keep the wheel straight,|even with a billboard in the way.",
    ),
    (
        "control",
        -1,
        "THE BENCHMARK",
        "Six thousand points.|That's our benchmark.|To qualify, a driver also has to finish the lap|and earn a spot in the race.",
    ),
    (
        "tap",
        2,
        "READING THE ROAD",
        "Our drivers get text.|The yellow line samples the road up close.|The blue one looks ahead.|We send two estimates, plus speed,|gear, score and time.",
    ),
    (
        "tap",
        7.6,
        "HALF A SECOND",
        "The game waits for a reply.|Then it runs thirty frames.|The pedal stays down the whole time.|Steering gets four frames.|A slow answer costs no game time.",
    ),
    (
        "tap",
        -1,
        "RETURNING DRIVER",
        "Our returning driver is Kwen.|Six thousand three hundred and seventy points.|It beat the script without braking once.|This is the exact run from the first video.",
    ),
    (
        "granite",
        0,
        "TWO WAYS TO SCORE ZERO",
        "Now watch Granite and Llama together.|Granite coasts and turns left.|Llama accelerates, then shifts up|at nineteen kilometers an hour|and slams on the brakes.",
    ),
    (
        "llama",
        0,
        "DECISION TWO",
        "Freeze it here.|High gear. Brake. Right turn.|We asked for three words of explanation.|Llama copied a command from our prompt.",
        2,
    ),
    (
        "llama",
        -1,
        "THE LAST HALF SECOND",
        "It repeats that command in every answer.|It finally gets back on the gas|on the very last decision.|Both models finish with zero.",
    ),
]
PAIRS = {
    "WHO WILL EVEN START?": "granite",
    "TWO WAYS TO SCORE ZERO": "llama",
    "THE LAST HALF SECOND": "granite",
}
SHORT = [
    (
        "granite",
        0,
        "TWO AI DRIVERS",
        "We asked two language models|to qualify in Pole Position.|See if you can pick the winner.",
    ),
    (
        "granite",
        35,
        "GRANITE",
        "Granite chooses to coast|a hundred and nineteen times.|Its reason?|Maintain stability.",
    ),
    ("llama", 0, "LLAMA", "Llama steps on the gas,|shifts into high gear at nineteen,|and hits the brakes."),
    ("llama", 25, "117 BRAKE CALLS", "It holds the brakes|for a hundred and seventeen|decisions in a row."),
    (
        "llama",
        -1,
        "ONE LAST CHANCE",
        "Last half second.|Llama finds the gas pedal.|Final score? Zero to zero.",
    ),
    (
        "control",
        8.3,
        "6,000 POINTS",
        "Meanwhile, our script|scored six thousand points.|It can't even steer.",
    ),
]

CHECKS = [
    (
        "tap",
        0,
        "ON THE GRID",
        "To separate the driver from the road,|we gave all five models|the same three situations from Kwen's tape.|Just questions. No driving this time.",
        1,
    ),
    (
        "tap",
        7,
        "ONE CORNER, FIVE ANSWERS",
        "The car is doing three hundred and one.|Four drivers pick right.|Two brake. Granite coasts.|Kwen picks left, even though it turned right|in the actual run.",
        19,
    ),
    (
        "tap",
        9.7,
        "AFTER THE CRASH",
        "Now the car is stationary.|Only Gemma chooses all three moves|we wanted here.|Turn right, hit the gas, shift to low gear.",
        22,
    ),
    (
        "tap",
        16,
        "CHANGE ONE PHRASE",
        "Remember that command Llama kept copying?|We removed it and repeated all fifteen questions.|Four sets of controls changed.|At the start, Llama switched from gas to brake.",
    ),
]

CUT += [
    (
        "smol",
        17.6,
        "SAFETY FIRST",
        "Small L M two also stays on the line.|It presses the brake on every decision.|All one hundred and nineteen.|Dangerous turns, on a straight.",
    ),
    (
        "smol",
        -1,
        "IDENTICAL FINISH",
        "Granite coasts. Small L M two brakes.|They reach the same results screen.|Even the last two seconds of picture and sound|match exactly.",
    ),
]
PAIRS["IDENTICAL FINISH"] = "granite"
CUT += CHECKS

CUT += [
    (
        "gemma",
        0,
        "THE OTHER FOUR BILLION",
        "That leaves Gemma.|It has roughly as many parameters as Kwen.|Listen to how long it holds low gear.",
    ),
    ("gemma", 8.8, "ENGINE ONLY", ""),
    (
        "gemma",
        0,
        "THE FIRST RIGHT",
        "Here. Decision twenty four.|The road looks centered up close.|But the far estimate says|fifty two pixels right.|Gemma turns right at a hundred and eighty two.",
        24,
    ),
    (
        "gemma",
        7.7,
        "WATCH THE GAP",
        "Put it next to Kwen.|The faster car hits zero.|Gemma makes five right taps in a row.|By the time it shifts up,|it's fifty points ahead.",
    ),
    (
        "gemma",
        18,
        "SAME CLOCK",
        "At decision forty five,|the gap is seven hundred points.|Gemma is doing two hundred and fifty.|Kwen is doing a hundred and twenty,|still recovering in high gear.",
    ),
]
PAIRS.update({"WATCH THE GAP": "tap", "SAME CLOCK": "tap"})
CUT += [
    (
        "gemma",
        30.5,
        "FIRST STOP",
        "Gemma finally hits zero|after seventy decisions.|It already has five thousand one hundred and ten points.|Now watch the gear.",
    ),
    (
        "gemma",
        0,
        "DECISION SEVENTY ONE",
        "Back to low, with no help from a pit crew.|But the road estimate is far to the left,|and Gemma is tapping right.|The gear is only half the problem.",
        71,
    ),
    ("gemma", 35, "BACK ON THE GAS", ""),
]
CUT += [
    (
        "gemma",
        43,
        "BEATING THE TARGET",
        "Watch the score on the right.|Six thousand three hundred and eighty.|Gemma just passed Kwen's final score,|with seventeen ticks left.",
    ),
]
PAIRS["BEATING THE TARGET"] = "tap"
CUT += [
    (
        "gemma",
        -1,
        "TWENTY POINTS",
        "One more target.|In our separate gear test,|a script shifting for Kwen scored seven thousand one hundred and ten.|Gemma beats that by twenty points.",
    ),
    (
        "gemma",
        -1,
        "FINAL STANDINGS",
        "Gemma wins this round at seven thousand one hundred and thirty.|Four gear changes.|No brakes. Seven hundred and sixty points ahead of Kwen.|Nobody qualified.",
    ),
    (
        "gemma",
        11,
        "ONE RUN EACH",
        "One attempt per model.|Fresh answers can change the outcome.|But we finally have a driver|that can shift down on its own.|Now it needs to bring that lap home.",
    ),
]
PAIRS["TWENTY POINTS"] = "gear"
