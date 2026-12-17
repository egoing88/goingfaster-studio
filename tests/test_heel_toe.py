import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "heel-toe"
TICK = 4233600000


def read(path):
    return json.loads((DEMO / path).read_text(encoding="utf-8-sig"))


class HeelToeTest(unittest.TestCase):
    def test_portable_sequences(self):
        for project, version in [("starter", "corrected"), ("exercise", "before")]:
            p = read(project + ".fcproj")["project"]
            self.assertFalse(p["saved_media_paths"])
            paths = set()
            for obj in p["items"].values():
                media = obj["kind"].get("Media", {}).get("media", {}).get("File")
                if media:
                    path = Path(media["path"])
                    self.assertFalse(path.is_absolute())
                    self.assertEqual((DEMO / path).resolve().parent, DEMO / "media")
                    self.assertTrue((DEMO / path).is_file())
                    paths.add(path.name)
            self.assertEqual(
                paths, {f.name for f in (DEMO / "media").iterdir() if f.is_file()}
            )
            seq = p["items"]["23"]["kind"]["Sequence"]
            tracks = seq["video_tracks"] + seq["audio_tracks"]
            self.assertEqual(
                [len(t["items"]) for t in tracks], [1, 9, 7, 9, 9, 17, 9, 9, 1, 8, 4]
            )
            self.assertEqual(len(seq["markers"]), 9)
            self.assertEqual(tracks[8]["items"][0]["duration"], 1800 * TICK)
            for t in tracks:
                end = 0
                for c in t["items"]:
                    self.assertGreaterEqual(c["start"], end)
                    end = c["start"] + c["duration"]
                    self.assertLessEqual(end, 1800 * TICK)
            alt = seq["caption_tracks"][0]
            self.assertFalse(alt["enabled"])
            for clip, caption, cue in zip(
                tracks[5]["items"],
                alt["captions"],
                read(f"captions/{version}.json"),
                strict=True,
            ):
                self.assertEqual(cue["text"], caption["text"])
                self.assertEqual(
                    cue["text"], clip["effects"][-1]["params"]["text"]["value"]["Text"]
                )
                self.assertEqual(round(cue["start"] * 60) * TICK, clip["start"])
                self.assertEqual(
                    round(cue["end"] * 60) * TICK, clip["start"] + clip["duration"]
                )

    def test_review(self):
        folder = DEMO / "captions"
        self.assertEqual(len(read("captions/edits.json")), 8)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "review"
            subprocess.run(
                [
                    sys.executable,
                    ROOT / "tools/captions.py",
                    "review",
                    folder / "before.json",
                    folder / "edits.json",
                    out,
                ],
                check=True,
            )
            for ext in ("srt", "json"):
                name = "corrected." + ext
                self.assertEqual(
                    (out / name).read_text(encoding="utf-8-sig"),
                    (folder / name).read_text(encoding="utf-8-sig"),
                )

    def test_web_poses(self):
        glb = (DEMO / "blender/pedals.glb").read_bytes()
        self.assertEqual(glb[:4], b"glTF")
        (length,) = struct.unpack_from("<I", glb, 12)
        nodes = json.loads(glb[20 : 20 + length])["nodes"]
        data = [
            json.loads(n["extras"]["studioFrames"])
            for n in nodes
            if "studioFrames" in n.get("extras", {})
        ]
        self.assertTrue(data)
        self.assertTrue(
            all(
                len(frames) == 245 and all(len(m) == 16 for m in frames)
                for frames in data
            )
        )
        self.assertTrue(any(frames[0] != frames[134] for frames in data))
        self.assertEqual(len(read("blender/meters.json")["31"]), 245)
