"""Known dependency failures must be detected before downloading SDXL."""
import unittest
from importlib import metadata
from unittest.mock import patch
from cvlesson import generation

class LoRAPreflightTests(unittest.TestCase):
    def test_missing_peft(self):
        with patch.object(generation.metadata, "version", side_effect=metadata.PackageNotFoundError("peft")):
            with self.assertRaisesRegex(generation.GenerationError, "PEFT"):
                generation._check_lora_dependencies()

    def test_old_torchao(self):
        with patch.object(generation.metadata, "version", side_effect=["0.21.2", "0.10.0"]):
            with self.assertRaisesRegex(generation.GenerationError, "torchao 0.10.0"):
                generation._check_lora_dependencies()

    def test_torchao_not_required_for_plain_sdxl(self):
        with patch.object(generation.metadata, "version", side_effect=["0.21.2", metadata.PackageNotFoundError("torchao")]):
            generation._check_lora_dependencies()

    def test_known_version_gate_allows_recent_torchao(self):
        with patch.object(generation.metadata, "version", side_effect=["0.21.2", "0.18.0"]):
            generation._check_lora_dependencies()
