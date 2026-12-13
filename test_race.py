import unittest

from PIL import Image, ImageDraw

from race import direction, inputs, road


class Controls(unittest.TestCase):
    def test_tap_and_shift(self):
        move = {"pedal": "gas", "steer": "right", "gear": "high"}
        masks = inputs(move, "low", 30, 4)
        self.assertEqual(masks, [2177] + [2176] * 3 + [2048] * 26)
        self.assertEqual(inputs(move, "high", 30, 30), [2176] * 30)

    def test_brake(self):
        move = {"pedal": "brake", "steer": "left", "gear": "low"}
        self.assertEqual(inputs(move, "low", 2, 1), [1088, 1024])

    def test_track(self):
        screen = Image.new("RGB", (256, 224))
        self.assertEqual(road(screen), {"far": None, "near": None})
        draw = ImageDraw.Draw(screen)
        draw.rectangle((135, 116, 179, 130), fill=(82, 80, 82))
        draw.rectangle((20, 155, 200, 170), fill=(82, 80, 82))
        self.assertEqual(road(screen), {"far": 26, "near": -21})
        self.assertEqual(direction(26), "26 pixels RIGHT")
        self.assertEqual(direction(-21), "21 pixels LEFT")
        self.assertEqual(direction(-8), "centered")


if __name__ == "__main__":
    unittest.main()
