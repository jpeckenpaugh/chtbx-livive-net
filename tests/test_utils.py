import pathlib
import tomllib
import unittest

from fetch_tts_refs import split_csv
from render_phrases import read_phrases, slugify

ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestUtils(unittest.TestCase):
    def test_slugify(self) -> None:
        self.assertEqual(slugify("It's a live vive"), "its-a-live-vive")
        self.assertEqual(
            slugify("Artificial Intelligence & Machine Learning"),
            "artificial-intelligence-machine-learning",
        )

    def test_read_phrases_ignores_comments_and_blanks(self) -> None:
        phrases = read_phrases(ROOT / "phrases.txt")
        self.assertGreater(len(phrases), 0)
        self.assertTrue(all(p and not p.startswith("#") for p in phrases))

    def test_split_csv(self) -> None:
        self.assertEqual(split_csv("a, b , ,c"), ["a", "b", "c"])

    def test_default_config_valid_toml(self) -> None:
        data = tomllib.loads((ROOT / "config" / "default.toml").read_text())
        self.assertEqual(data["audio"]["sample_rate"], 24000)
        self.assertEqual(data["audio"]["channels"], 1)
        self.assertEqual(data["synthesis"]["default_ref"], "refs/jarad.m4a")


if __name__ == "__main__":
    unittest.main()
