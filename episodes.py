"""Build the comparison films with a separate voice cache and a stereo radio effect."""

import sys

import numpy as np
import soundfile as sf

import field
import pit
import route
import story
import traffic


def radio(path):
    # Keep the words in the center, with quieter modulated reflections at the sides.
    voice, rate = sf.read(path, always_2d=True)
    assert rate == 48000
    raw = voice.mean(axis=1)
    dry = np.interp(np.arange(0, len(raw), 0.946), np.arange(len(raw)), raw)
    t = np.arange(len(dry)) / rate
    reflection = dry * (0.13 + 0.12 * np.sin(2 * np.pi * 64 * t))
    stereo = np.stack([dry, dry], axis=1)
    for ch, delay in enumerate([757, 1153]):
        stereo[delay:, ch] += reflection[:-delay]
        stereo[delay * 3 :, ch] += 0.065 * dry[: -delay * 3]
    stereo[-2400:] *= np.cos(np.linspace(0, np.pi / 2, 2400))[:, None] ** 2
    sf.write(path, stereo, rate, subtype="FLOAT")


if __name__ == "__main__":
    story.VOICE = story.BUILD / "radio-onyx"
    story.CUTS.clear()
    story.CUTS["traffic"] = traffic.CUT
    story.CUTS.update({"qualifying": route.LONG, "made-it": route.SHORT})
    story.CUTS.update({"grid": field.CUT, "starting-line": field.SHORT})
    story.CUTS.update({"pit-stop": pit.CUT, "hundred-lefts": pit.SHORT})
    if sys.argv[1] in ("check", "speak"):
        story.prepare(sys.argv[1], "am_onyx", 1.02, radio)
    else:
        import render
        from broadcast import direct

        if sys.argv[1] == "traffic":
            render.render("traffic", traffic.direct)
        elif sys.argv[1] in ("qualifying", "made-it"):
            from telemetry import program

            render.render(sys.argv[1], program(sys.argv[1] == "made-it"))
        else:
            render.render(sys.argv[1], None if sys.argv[1] in ("hundred-lefts", "starting-line") else direct)
