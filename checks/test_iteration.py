"""Offline regression checks. No virtual machines or network are needed."""
from pathlib import Path
import re
import subprocess
import unittest
from verify_draft import ROOT, CASES, local_assets, verify, elf_observations


def body(n):
    return (ROOT / "output" / f"v{n}" / "generated.md").read_text(encoding="utf8")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


class TestDrafts(unittest.TestCase):
    def test_originals(self):
        for i in range(1, 8):
            with self.subTest(version=i):
                path = ROOT / f"output/v{i}/generated.md"
                self.assertIn("本地引用", verify(path))
                self.assertGreater(local_assets(path, body(i)), 0)

    def test_injected_errors(self):
        cases = [
            (1, "每次增加 100 个", "每次增加 50 个"),
            (2, "target remote 127.0.0.1:12359", "target remote 127.0.0.1:11111"),
            (3, "X0 为 3139", "X0 为 3117"),
            (3, "仍是 18", "仍是 28"),
            (4, "RIP=0x44ebdb", "RIP=0x44ebdc"),
            (5, "执行后 2863", "执行后 2142"),
            (5, "48 字节", "40 字节"),
            (6, "0x7658e817b000", "0x7bf3a57db000"),
            (6, "0x4010d0", "0x401620"),
            (7, "1 → 15", "1 → 16"),
            (7, "saved=0xffffff800f86fc10", "saved=0xffffff800f86fbe0"),
            (7, "new=next=0xffffc9000007be80", "new=next=0xffffc90000083f20"),
        ]
        for n, old, wrong in cases:
            with self.subTest(version=n, corruption=wrong):
                original = body(n)
                self.assertEqual(original.count(old), 1)
                with self.assertRaises(ValueError):
                    CASES[f"v{n}"](original.replace(old, wrong, 1))

    def test_missing_image(self):
        doc = ROOT / "output/v1/generated.md"
        with self.assertRaisesRegex(ValueError, "引用缺失"):
            local_assets(doc, body(1).replace("qemu-scheduling.png", "missing-image.png"))

    def test_wrong_base_must_fail(self):
        static, main, rip, base, off = elf_observations()
        self.assertNotEqual(main, rip)
        self.assertNotEqual(static, rip)
        self.assertEqual(int(base, 16) + int(off, 16), int(rip, 16))
        self.assertNotEqual(0x7bf3a57db000 + int(off, 16), int(rip, 16))

    def test_candidates_and_scores(self):
        data = (ROOT / "evaluation/results.md").read_text(encoding="utf8")
        rows = [line for line in data.splitlines() if line.startswith("| [v")]
        self.assertEqual(len(rows), 7)
        for i, row in enumerate(rows, 1):
            doc = ROOT / f"evaluation/week10/v{i}.md"
            raw = doc.read_text(encoding="utf8")
            self.assertIn(f"(week10/v{i}.md)", row)
            self.assertGreaterEqual(local_assets(doc, raw), 3)
            fields = list(map(int, row.strip("|").split("|")[1:]))
            self.assertEqual(len(fields), 10)
            self.assertTrue(set(fields[:8]) <= {0, 1})
            self.assertEqual(sum(fields[:8]), fields[8])
            self.assertEqual(len(re.findall(r"[\u4e00-\u9fff]", raw)), fields[9])
            self.assertLessEqual(fields[9], 900)
            for name in ("task.md", "kvm.txt", "namespaces.txt", "cgroup.txt"):
                rel = "evaluation/week10/" + name
                self.assertEqual(git("show", "7613497:" + rel).decode(),
                                 (ROOT / rel).read_text(encoding="utf8"))

    def test_history(self):
        self.assertEqual(git("rev-parse", "HEAD:handmade/homework1.md").strip(),
                         b"4cd97f69102d0446e26b3d662617adf448d05984")
        for i in range(1, 8):
            for rel in (f"skill/v{i}/skill.md", f"skill/v{i}/changelog.md",
                        f"output/v{i}/generated.md"):
                self.assertEqual(git("show", f"skill-v{i}:" + rel).decode(),
                                 (ROOT / rel).read_text(encoding="utf8"))
            if i > 1:
                self.assertTrue((ROOT / f"feedback/v{i-1}-to-v{i}.md").stat().st_size > 0)
        for row in git("log", "--format=%s%x1f%b%x1e").decode().split("\x1e"):
            row = row.strip()
            if row:
                subject, detail = row.split("\x1f", 1)
                self.assertRegex(subject, r"^\[phase(?:[0-9]|10)\] \S")
                self.assertTrue(detail.strip())

    def test_local_links(self):
        for rel in git("ls-files", "-z", "--", "*.md").decode().split("\0"):
            if rel:
                doc = ROOT / rel
                local_assets(doc, doc.read_text(encoding="utf8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
