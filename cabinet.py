"""Headless libretro frontend for the Pole Position set in MAME 2003-Plus."""

import ctypes as C
import os
import tempfile
from pathlib import Path

from PIL import Image

CORE = Path("build/mame2003_plus_libretro.dylib")
ROM = Path(os.getenv("POLEPOS_ROM", Path.home() / "Downloads/polepos.zip"))
FPS = 48000 / 792  # samples per video frame


class Game(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class Variable(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


class Cabinet:
    """Use one per process. The core keeps global state, including the callbacks."""

    def __init__(self):
        if not ROM.is_file() or not CORE.is_file():
            raise FileNotFoundError(f"Need {ROM} and {CORE}")
        self.scratch = tempfile.TemporaryDirectory()
        self.directory = os.fsencode(self.scratch.name)
        self.options = {}
        self.audio = bytearray()
        self.mask = 0
        self.frame = 0
        self.mouse = 0
        self.lib = lib = C.CDLL(str(CORE.resolve()))
        ptr, u, i = C.c_void_p, C.c_uint, C.c_int16
        self.log = C.CFUNCTYPE(None, C.c_int, C.c_char_p)(lambda *_: None)
        self.callbacks = [
            C.CFUNCTYPE(C.c_bool, u, ptr)(self.environment),
            C.CFUNCTYPE(None, ptr, u, u, C.c_size_t)(self.video),
            C.CFUNCTYPE(None, i, i)(lambda l, r: self.audio.extend(bytes((i * 2)(l, r)))),
            C.CFUNCTYPE(C.c_size_t, ptr, C.c_size_t)(self.batch),
            C.CFUNCTYPE(None)(lambda: None),
            C.CFUNCTYPE(i, u, u, u, u)(self.input),
        ]
        lib.retro_set_environment(self.callbacks[0])
        lib.retro_init()
        lib.retro_set_video_refresh(self.callbacks[1])
        lib.retro_set_audio_sample(self.callbacks[2])
        lib.retro_set_audio_sample_batch(self.callbacks[3])
        lib.retro_set_input_poll(self.callbacks[4])
        lib.retro_set_input_state(self.callbacks[5])
        self.game = Game(os.fsencode(ROM.resolve()), None, 0, None)
        lib.retro_load_game.restype = C.c_bool
        if not lib.retro_load_game(C.byref(self.game)):
            raise RuntimeError("MAME rejected the set")
        lib.retro_set_controller_port_device(0, 1)

    def environment(self, cmd, data):
        if cmd in (9, 31):  # system/save directories
            C.cast(data, C.POINTER(C.c_char_p))[0] = self.directory
        elif cmd == 10:  # RGB565
            return C.cast(data, C.POINTER(C.c_int))[0] == 2
        elif cmd == 27:  # logger
            C.cast(data, C.POINTER(C.c_void_p))[0] = C.cast(self.log, C.c_void_p)
        elif cmd == 16:  # core option defaults
            v = C.cast(data, C.POINTER(Variable))
            n = 0
            while v[n].key:
                self.options[v[n].key] = v[n].value.split(b"; ")[-1].split(b"|")[0]
                n += 1
        elif cmd == 15:
            v = C.cast(data, C.POINTER(Variable)).contents
            if v.key not in self.options:
                return False
            v.value = self.options[v.key]
        else:
            return False
        return True

    def input(self, port, device, index, button):
        if port == index == 0:
            if device == 1:
                return (self.mask >> button) & 1
            if device == 2 and button == 0:
                return self.mouse
        return 0

    def video(self, data, width, height, pitch):
        if data:
            self.pixels = C.string_at(data, pitch * height)
            self.size = (width, height)
            self.pitch = pitch

    def screen(self):
        return Image.frombytes("RGB", self.size, self.pixels, "raw", "BGR;16", self.pitch)

    def batch(self, data, n):
        self.audio.extend(C.string_at(data, 4 * n))
        return n

    def run(self, frames, mask=0, mouse=0):
        self.mask, self.mouse = mask, mouse
        for _ in range(frames):
            self.lib.retro_run()
            self.frame += 1

    def start(self, *, keep_audio=False):
        self.run(459)
        self.run(6, 4)
        self.run(44)
        self.run(10, 8)
        self.run(500)
        if not keep_audio:
            self.audio.clear()

    def close(self):
        self.lib.retro_unload_game()
        self.lib.retro_deinit()
        self.scratch.cleanup()

    def hud(self):
        # Low bytes of row 5 in the game's alphanumeric tile layer. 0x24 = blank.
        tiles = C.POINTER(C.c_uint16).in_dll(self.lib, "polepos_alpha16_memory")

        def number(start, end):
            digits = [tiles[160 + col] & 255 for col in range(start, end)]
            return int("".join(str(d) for d in digits if d < 10) or "0")

        return {"score": number(6, 12), "time": number(14, 17), "speed": number(26, 29)}
