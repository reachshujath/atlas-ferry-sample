"""Command-line and input-boundary tests for the Tiled JSON reader."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from before_delete import parse, read_map, MAX_BYTES

ROOT = Path(__file__).resolve().parent
DEMO = ROOT / "station.tmj"


def run(*args):
    return subprocess.run([sys.executable, "-B", str(ROOT / "before_delete.py"), str(DEMO), *args],
                          capture_output=True, text=True, timeout=10)


class Commands(unittest.TestCase):
    def test_pair(self):
        before = DEMO.read_bytes()
        result = run("8", "7", "7", "--json")
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["removed"], [7, 8])
        self.assertEqual([r["property"] for r in report["broken"]], ["start", "opens"])
        self.assertEqual([r["target"] for r in report["existing"]], [99])
        self.assertEqual(before, DEMO.read_bytes())

    def test_single(self):
        result = run("7")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Would lose a target (3)", result.stdout)
        self.assertIn("West gate", result.stdout)
        self.assertIn("Already missing (1)", result.stdout)

    def test_no_new_damage(self):
        result = run("10", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["broken"], [])

    def test_unknown(self):
        result = run("14")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown object ID", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "file.tmj"
            path.write_bytes(b"\xef\xbb\xbf" + DEMO.read_bytes())
            self.assertEqual(len(read_map(path)["objects"]), 4)
            path.write_bytes(b" " * (MAX_BYTES + 1))
            with self.assertRaisesRegex(ValueError, "8 MiB"):
                read_map(path)
        children = []
        for _ in range(33):
            children = [{"type": "group", "layers": children}]
        with self.assertRaisesRegex(ValueError, "32 nested"):
            parse(json.dumps({"type": "map", "layers": children}))

    def test_ambiguous(self):
        for bad in ("NaN", "Infinity", "1e400"):
            with self.assertRaises(ValueError):
                parse('{"type":"map","layers":[],"x":' + bad + '}')
        for value in (True, False, 7.0, None):
            data = json.loads(DEMO.read_text())
            data["properties"][0]["value"] = value
            with self.assertRaises(ValueError):
                parse(json.dumps(data))


if __name__ == "__main__":
    unittest.main()
