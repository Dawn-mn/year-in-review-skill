import copy
import json
import tempfile
import unittest
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "year-in-review"
sys.path.insert(0, str(SKILL / "scripts"))
from render import render


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((SKILL / "assets/example.json").read_text(encoding="utf8"))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_projection_is_closed(self):
        raw = self.raw
        raw.update(title="PRIVATE_TITLE", source="UNPRINTED", note="PRIVATE_NOTE")
        raw["public"]["source"] = "UNPRINTED"
        raw["chapters"].insert(0, {"when":"unknown","title":"PRIVATE_EVENT","text":"PRIVATE_TEXT"})
        raw["chapters"][1]["text"] = "PRIVATE_FIELD"
        raw["chapters"][2]["public"]["extra"] = "UNPRINTED"
        limited = render(raw,self.folder,True)
        self.assertNotIn("PRIVATE_",limited)
        self.assertNotIn("UNPRINTED",limited)
        self.assertEqual(limited.count("<section "),5)
        self.assertIn("PRIVATE_EVENT", render(raw,self.folder))
        self.assertNotIn("UNPRINTED",render(raw,self.folder))

    def test_unsafe_markup_is_displayed_as_text(self):
        self.raw["chapters"][0]["public"]["text"] = '</script><script>alert(42)</script>'
        html = render(self.raw,self.folder,True)
        self.assertNotIn("<script>alert",html)
        self.assertIn("&lt;script&gt;",html)

    def test_insufficient_public_content(self):
        for k in ["title","year","intro","ending"]:
            raw = copy.deepcopy(self.raw)
            del raw["public"][k]
            with self.assertRaises(ValueError):
                render(raw,self.folder,True)
        for c in self.raw["chapters"]:
            del c["public"]
        with self.assertRaises(ValueError):
            render(self.raw,self.folder,True)

    def test_paths_and_omitted_art(self):
        self.raw["image"] = "../elsewhere.png"
        self.assertNotIn("../elsewhere",render(self.raw,self.folder,True))
        with self.assertRaises(ValueError):
            render(self.raw,self.folder)
        (self.folder / "fake.jpg").write_text("<script>alert(1)</script>")
        self.raw["image"] = "fake.jpg"
        with self.assertRaises(ValueError):
            render(self.raw,self.folder)

    def test_variable_count(self):
        self.raw["chapters"] *= 5
        book = render(self.raw,self.folder,True)
        self.assertIn('href="#p16"',book)
        self.assertEqual(book.count("<section "),17)


if __name__ == "__main__":
    unittest.main()
