"""EXIF orientation regression: use real image pixels without model downloads."""
import tempfile
import unittest
from pathlib import Path

from cvlesson import display, generation, models, ocr, vision
try:
    from PIL import Image
except ImportError:
    Image = None


@unittest.skipIf(Image is None, "Pillow is optional")
class ImageOrientationTests(unittest.TestCase):
    def setUp(self):
        self.photo = Image.new("RGB", (100, 60), "white")
        self.photo.paste("red", (0, 0, 20, 15))
        self.photo.getexif()[274] = 6  # rotate 90 degrees clockwise

    def test_openers_use_same_visual_coordinate_system(self):
        for loader in (display.render, vision._open_image, models._load_rgb_image, generation._open_rgb_image):
            with self.subTest(loader=loader.__name__):
                result = loader(self.photo)
                self.assertEqual(result.size, (60, 100))
                self.assertEqual(result.getpixel((50, 5)), (255, 0, 0))
                self.assertEqual(result.getpixel((5, 5)), (255, 255, 255))
                self.assertNotEqual(result.getexif().get(274), 6)
                self.assertEqual(display.render(result).tobytes(), result.tobytes())
        self.assertEqual(self.photo.size, (100, 60))
        self.assertEqual(self.photo.getexif()[274], 6)
        self.assertEqual(self.photo.getpixel((5, 5)), (255, 0, 0))

    def test_path_and_pillow_match_for_every_loader(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "oriented.jpg"
            self.photo.save(path, exif=self.photo.getexif(), quality=95)
            original = path.read_bytes()
            with Image.open(path) as im:
                expected = display.render(im)
                for loader in (display.render, vision._open_image, models._load_rgb_image, generation._open_rgb_image):
                    self.assertEqual(loader(path).tobytes(), expected.tobytes(), loader.__name__)
            self.assertEqual(path.read_bytes(), original)

    def test_ocr_temporary_png_matches_display_and_is_removed(self):
        class Pipeline:
            def predict(self, *, input):
                self.path = Path(input)
                with Image.open(self.path) as im:
                    self.pixels = im.tobytes()
                    self.size = im.size
                # This polygon is valid only in corrected 60x100 coordinates.
                return [{"res": {"rec_texts": ["TEST"], "rec_scores": [0.9],
                    "rec_polys": [[[10, 70], [25, 70], [25, 90], [10, 90]]]}}]

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.jpg"
            self.photo.save(path, exif=self.photo.getexif())
            for image in (path, self.photo):
                pipeline = Pipeline()
                reader = ocr.OCR(pipeline, device="cpu", language="japan")
                result = reader.predict(image)
                plain = display.render(image)
                self.assertEqual(pipeline.size, plain.size)
                self.assertEqual(pipeline.pixels, plain.tobytes())
                self.assertFalse(pipeline.path.exists())
                shown = display.render(image, result, show_labels=False)
                self.assertNotEqual(shown.getpixel((10, 70)), plain.getpixel((10, 70)))

    def test_exif_mirror_is_applied_once(self):
        self.photo.getexif()[274] = 2
        result = display.render(self.photo)
        self.assertEqual(result.size, self.photo.size)
        self.assertEqual(result.getpixel((95, 5)), (255, 0, 0))
        self.assertEqual(display.render(result).tobytes(), result.tobytes())
