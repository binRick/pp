"""Save the supplied cabinet's pre-lap call for the first successful qualifying film."""

from pathlib import Path

import numpy as np
import soundfile as sf

from cabinet import Cabinet


def capture():
    cabinet = Cabinet()
    try:
        cabinet.start(keep_audio=True)
        pcm = np.frombuffer(cabinet.audio, dtype="<i2").reshape(-1, 2)
        # Frame 741 includes a bit of the lead-in. End in silence before the lights.
        call = pcm[741 * 792 : 875 * 792].copy()
        if len(call) != 134 * 792 or not call.any():
            raise ValueError("Expected the recorded pre-lap sound")
        fade = np.sin(np.linspace(0, np.pi / 2, 720))[:, None] ** 2
        call[:720] = np.round(call[:720] * fade)
        call[-720:] = np.round(call[-720:] * fade[::-1])
        path = Path("renders/prepare-to-qualify.wav")
        path.parent.mkdir(exist_ok=True)
        sf.write(path, np.pad(call, ((4800, 0), (0, 0))), 48000, subtype="PCM_16")
    finally:
        cabinet.close()


if __name__ == "__main__":
    capture()
