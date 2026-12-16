"""Version and API agreement for classroom prompts (no network, no model loads)."""
import json
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from cvlesson import datasets, lesson, display, generation

class LessonContractTests(unittest.TestCase):
    def test_profiles_have_valid_extras_and_registered_sample_ids(self):
        metadata = tomllib.loads((Path(__file__).parents[1]/"pyproject.toml").read_text())
        extras = metadata["project"]["optional-dependencies"]
        for method in ("ocr", "detection", "segmentation", "generation", "classification", "regression"):
            profile = lesson.profile(method)
            self.assertTrue(set(profile["extras"].split(",")) <= set(extras))
            if profile["sample_id"]:
                self.assertEqual(datasets.info(profile["sample_id"])["id"], profile["sample_id"])
            prompt = lesson.prompt_context(method)
            self.assertIn("display.render", prompt)
            self.assertIn("show_labels", prompt)
        self.assertIn("lora=None", lesson.prompt_context("generation"))

    def test_package_plan_pins_public_or_commit(self):
        self.assertEqual(lesson.install_packages("ocr",version="0.1.6"),
                         ["paddlepaddle==3.2.0","cv-data-lesson[ocr,display]==0.1.6"])
        self.assertEqual(lesson.install_packages("detection",version="0.1.6",commit="a"*40),
                         ["cv-data-lesson[vision,display] @ git+https://github.com/708san/CV_data.git@"+"a"*40])
        for ref in ("main","latest","abc"):
            with self.assertRaises(ValueError):
                lesson.install_packages("detection",version="0.1.6",commit=ref)
        with self.assertRaises(ValueError):
            lesson.install_packages("generation",version="latest")

    def test_candidate_commit_must_match_not_just_version(self):
        dist = SimpleNamespace(version="0.1.6", read_text=Mock(return_value=json.dumps({
            "url":"https://github.com/708san/CV_data.git","vcs_info":{"commit_id":"a"*40,"vcs":"git"}})))
        with patch.object(lesson.metadata,"distribution",return_value=dist):
            self.assertEqual(lesson.verify_install(version="0.1.6",commit="a"*40)["commit"],"a"*40)
            with self.assertRaises(RuntimeError):
                lesson.verify_install(version="0.1.6",commit="b"*40)
            with self.assertRaises(RuntimeError):
                lesson.verify_install(version="0.1.6")
            with self.assertRaises(RuntimeError):
                lesson.verify_install(version="0.1.7",commit="a"*40)

    def test_published_version_does_not_pass_candidate_check(self):
        dist=SimpleNamespace(version="0.1.6", read_text=Mock(return_value=None))
        with patch.object(lesson.metadata,"distribution",return_value=dist):
            self.assertEqual(lesson.verify_install(version="0.1.6")["version"],"0.1.6")
            with self.assertRaises(RuntimeError):
                lesson.verify_install(version="0.1.6",commit="a"*40)
