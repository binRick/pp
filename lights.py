"""Recover synchronized lead-in pictures for the recorded cabinet audio."""

import numpy as np

from cabinet import Cabinet

if __name__ == "__main__":
    c = Cabinet()
    try:
        c.run(459)
        c.run(6, 4)
        c.run(44)
        c.run(10, 8)
        c.run(222)
        c.audio.clear()
        images = []
        for _ in range(278):
            c.run(1)
            images.append(np.asarray(c.screen()))
        expected = np.load("build/fastest.npz")["intro"]
        assert np.array_equal(np.frombuffer(c.audio, dtype="<i2").reshape(-1, 2), expected)
        np.save("build/lights.npy", np.stack(images))
    finally:
        c.close()
