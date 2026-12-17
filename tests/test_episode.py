from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT/"examples/rev-match"

class SampleTests(unittest.TestCase):
    def test_review_preserves_times(self):
        folder = EPISODE/"captions"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/"review"
            subprocess.run([sys.executable, ROOT/"tools/captions.py", "review",
                            folder/"before.json",folder/"edits.json",output],check=True)
            actual = json.loads((output/"corrected.json").read_text(encoding="utf8"))
            expected = json.loads((folder/"corrected.json").read_text(encoding="utf8"))
            self.assertEqual(actual,expected)
            self.assertEqual((output/"corrected.srt").read_text(encoding="utf-8-sig"),
                             (folder/"corrected.srt").read_text(encoding="utf-8-sig"))

    def test_media_travels_with_project(self):
        doc=json.loads((EPISODE/"starter.fcproj").read_text(encoding="utf8"))["project"]
        self.assertFalse(doc["saved_media_paths"])
        for item in doc["items"].values():
            file=item["kind"].get("Media",{}).get("media",{}).get("File")
            if file:
                source=(EPISODE/file["path"]).resolve()
                self.assertTrue(source.is_relative_to(EPISODE))
                self.assertTrue(source.is_file())
        spec=json.loads((EPISODE/"episode.json").read_text(encoding="utf8"))
        self.assertEqual(spec["frames"],1800)
        self.assertEqual(spec["fps"],{"num":60,"den":1})

if __name__=="__main__":
    unittest.main()

