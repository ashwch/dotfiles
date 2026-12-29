"""send-to-samsung against a fake phone: a small `adb` that keeps its files in a folder."""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "bin/send-to-samsung"
ADB = '''#!/usr/bin/env python3
import os, shutil, subprocess, sys
root = os.environ["FAKE_PHONE"]; a = sys.argv[1:]
if a[:1] == ["-s"]: a = a[2:]
real = lambda s: s.replace("/sdcard", root + "/sdcard")
if a[0] == "devices": print("List of devices attached"); [print(d + "\\tdevice") for d in os.environ.get("FAKE_DEVICES", "phone1").split()]
elif a[0] == "push":
    assert a[1] == "-a"
    for f in a[2:-1]:
        t = os.path.join(real(a[-1]), os.path.basename(f)); assert not os.path.exists(t), "overwrites " + t
        shutil.copy2(f, t)
        if os.environ.get("FAKE_DAMAGE"): open(t, "ab").write(b"x")
elif a[0] == "shell":
    c = a[1]
    if "serialno" in c: print("S1")
    elif "model" in c: print("SM-TEST")
    elif c.startswith("df"): print("x\\n/dev/fuse 1 1 " + os.environ.get("FAKE_FREE_KB", "99999999") + " 1% /")
    elif c.startswith("content"): open(root + "/scanned", "w")
    else: sys.exit(subprocess.run(["sh", "-c", real(c).replace("sha256sum", "shasum -a 256" if sys.platform == "darwin" else "sha256sum")]).returncode)
'''


class SendTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.t = Path(t.name)
        (self.t / "bin").mkdir(); (self.t / "phone/sdcard").mkdir(parents=True); (self.t / "src/sub").mkdir(parents=True)
        f = self.t / "bin/adb"; f.write_text(ADB); f.chmod(0o755)
        (self.t / "src/a b's.JPG").write_bytes(b"one"); (self.t / "src/sub/clip.mp4").write_bytes(b"two")
        (self.t / "src/notes.pdf").write_bytes(b"three"); (self.t / "src/.DS_Store").write_bytes(b"no")
        os.utime(self.t / "src/a b's.JPG", (1600000000, 1600000000))

    def run_tool(self, *a, **env):
        return subprocess.run([sys.executable, str(TOOL), *map(str, a)], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                              env={**os.environ, "PATH": f"{self.t}/bin:{os.environ['PATH']}", "FAKE_PHONE": str(self.t / "phone"), **env})

    def on_phone(self):
        r = self.t / "phone/sdcard"
        return {str(p.relative_to(r)): p.read_bytes() for p in r.rglob("*") if p.is_file()}

    def test_sorts_keeps_dates_and_tells_the_gallery(self):
        r = self.run_tool("--album", "Istanbul", self.t / "src")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.on_phone(), {"DCIM/Istanbul/a b's.JPG": b"one", "DCIM/Istanbul/clip.mp4": b"two", "Download/From Mac/notes.pdf": b"three"})
        self.assertEqual(int((self.t / "phone/sdcard/DCIM/Istanbul/a b's.JPG").stat().st_mtime), 1600000000)
        self.assertTrue((self.t / "phone/scanned").exists())

    def test_again_sends_nothing_and_never_overwrites(self):
        self.run_tool(self.t / "src")
        self.assertIn("0 files to send", self.run_tool(self.t / "src").stdout)
        (self.t / "other").mkdir(); (self.t / "other/A B's.jpg").write_bytes(b"another")
        self.assertEqual(self.run_tool(self.t / "other").returncode, 0)
        p = self.on_phone()
        self.assertEqual((p["DCIM/From Mac/a b's.JPG"], p["DCIM/From Mac/A B's-2.jpg"]), (b"one", b"another"))

    def test_two_files_with_one_name(self):
        (self.t / "src/sub/a b's.JPG").write_bytes(b"second")
        self.assertEqual(self.run_tool(self.t / "src").returncode, 0)
        self.assertEqual({v for k, v in self.on_phone().items() if "a b's" in k}, {b"one", b"second"})

    def test_damaged_copy_is_reported(self):
        r = self.run_tool(self.t / "src", FAKE_DAMAGE="1")
        self.assertNotEqual(r.returncode, 0); self.assertIn("didn't arrive intact", r.stderr)

    def test_full_phone_gets_nothing(self):
        r = self.run_tool(self.t / "src", FAKE_FREE_KB="1000")
        self.assertIn("Not enough space", r.stderr); self.assertEqual(self.on_phone(), {})

    def test_dry_run_and_bad_input(self):
        self.assertEqual(self.run_tool("--dry-run", self.t / "src").returncode, 0); self.assertEqual(self.on_phone(), {})
        for a in (["--album", "../x", self.t / "src"], [self.t / "missing"], []):
            self.assertNotEqual(self.run_tool(*a).returncode, 0)
        self.assertEqual(self.on_phone(), {})

    def test_same_phone_by_cable_and_wifi(self):
        self.assertEqual(self.run_tool(self.t / "src", FAKE_DEVICES="usb1 10.0.0.2:5555").returncode, 0)


if __name__ == "__main__":
    unittest.main()
