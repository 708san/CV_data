"""Regression tests for the 0.1.0 show_labels keyword and current display limits."""
import tempfile
from pathlib import Path
from types import SimpleNamespace, ModuleType
import sys
import unittest
from unittest.mock import patch

from cvlesson import display

try:
    from PIL import Image
except ImportError:
    Image = None


@unittest.skipIf(Image is None, "Pillow is optional")
class DisplayLabelCompatibility(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (240, 160), "white")
        self.detection = SimpleNamespace(box=(20, 30, 80, 90), label="cup", score=0.9)
        self.line = SimpleNamespace(polygon=((100, 20), (180, 20), (180, 60), (100, 60)), text="TEST", confidence=0.9)
        self.ocr = SimpleNamespace(lines=(self.line,))

    def test_labels_hidden_but_frames_retained(self):
        for obj, pixel in [(self.detection, (20, 30)), (self.ocr, (100, 20))]:
            with self.subTest(obj=obj), patch.object(display, "_font", side_effect=AssertionError("no font needed")), patch.object(display, "_draw_label", side_effect=AssertionError("label not allowed")):
                result = display.render(self.image, obj, show_labels=False)
                self.assertNotEqual(result.getpixel(pixel), (255, 255, 255))
                self.assertEqual(self.image.getpixel(pixel), (255, 255, 255))

    def test_default_and_explicit_true_draw_labels(self):
        for kwargs in ({}, {"show_labels": True}):
            with patch.object(display, "_draw_label") as draw_label:
                display.render(self.image, [self.detection, self.ocr], **kwargs)
                self.assertEqual(draw_label.call_count, 2)

    def test_limits_still_apply(self):
        out = display.render(self.image, [self.detection, self.ocr], show_labels=False, max_detections=0, max_ocr_lines=0)
        self.assertEqual(out.tobytes(), self.image.tobytes())

    def test_show_save_forward_keyword(self):
        with patch.object(display, "render", wraps=display.render) as render:
            ipython = ModuleType("IPython")
            module = ModuleType("IPython.display")
            module.display = lambda image: None
            with patch.dict(sys.modules, {"IPython": ipython, "IPython.display": module}):
                display.show(self.image, self.ocr, show_labels=False)
            self.assertIs(render.call_args.kwargs["show_labels"], False)
            with tempfile.TemporaryDirectory() as folder:
                path = display.save(self.image, Path(folder)/"result.png", self.ocr, show_labels=False)
                self.assertTrue(path.is_file())
                self.assertIs(render.call_args.kwargs["show_labels"], False)

    def test_invalid_flag(self):
        for value in (0, 1, None, "False"):
            with self.assertRaises(ValueError):
                display.render(self.image, show_labels=value)
