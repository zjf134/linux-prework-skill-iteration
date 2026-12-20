"""Offline regression checks. No virtual machines or network are needed."""
from pathlib import Path
import re
import subprocess
import unittest
from check_submission import annotated_change
from verify_draft import ROOT, CASES, local_assets, verify, elf_observations


def body(n):
    return (ROOT / "output" / f"v{n}" / "generated.md").read_text(encoding="utf8")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def blobs(ref, *paths):
    items = git("ls-tree", "-r", "-z", ref, "--", *paths).decode().split("\0")
    return {name: meta.split()[2] for meta, name in (s.split("\t", 1) for s in items if s)}


class TestDrafts(unittest.TestCase):
    def test_review_format(self):
        draft = "记录见[图](log.png)。等待 16。\n\n```text\nPID[1]\n```"
        self.assertFalse(annotated_change(draft, draft))
        self.assertFalse(annotated_change(draft, draft + "\n[只加批注]"))
        self.assertFalse(annotated_change(draft, draft.replace("等待", "父进程等待")))
        self.assertFalse(annotated_change(draft, "重新写了一句。\n- [x] 已读"))
        self.assertTrue(annotated_change(draft, "父进程等待 16。[补出主语以区别切换对象]"))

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
            (4, "变到 0x33", "变到 0x10"),
            (4, "orig_ax=39", "orig_ax=20"),
            (4, "读到返回值 1", "读到返回值 39"),
            (5, "执行前 2142", "执行前 2863"),
            (5, "执行后 2863", "执行后 2142"),
            (5, "48 字节", "40 字节"),
            (6, "0x7658e817b000", "0x7bf3a57db000"),
            (6, "0x4010d0", "0x401620"),
            (6, "/missing/ld-linux.so.2", "/lib64/ld-linux-x86-64.so.2"),
            (7, "1 → 15", "1 → 16"),
            (7, "kworker/u2:1", "lab-parent"),
            (7, "调度器这次先选了 15", "调度器这次先选了 16"),
            (7, "saved=0xffffff800f86fc10", "saved=0xffffff800f86fbe0"),
            (7, "new=next=0xffffc9000007be80", "new=next=0xffffc90000083f20"),
        ]
        for n, old, wrong in cases:
            with self.subTest(version=n, corruption=wrong):
                original = body(n)
                self.assertEqual(original.count(old), 1)
                with self.assertRaises(ValueError):
                    CASES[f"v{n}"](original.replace(old, wrong, 1))

    def test_bad_references(self):
        doc = "output/v1/generated.md"
        cases = [
            (doc, "qemu-scheduling.png", "missing-image.png", "引用缺失"),
            (doc, "qemu-scheduling.png", "build-fixed.png", "截图"),
            (doc, "week03/images/qemu-scheduling.png", "week07/images/switch.png", "截图"),
            (doc, "week03/source-notes.md", "week04/source-notes.md", "材料索引"),
            (doc, "images/build-fixed.png", "Images/build-fixed.png", "引用缺失|大小写"),
            ("evaluation/week10/v3.md", "./cgroup.txt", "./kvm.txt", "独立证据 cgroup.txt"),
            ("feedback/v2-to-v3.md", "#作业范围", "#作业范围不存在", "标题不存在"),
        ]
        for rel, old, wrong, reason in cases:
            with self.subTest(path=rel, corruption=wrong):
                path = ROOT / rel
                raw = path.read_text(encoding="utf8")
                self.assertIn(old, raw)
                with self.assertRaisesRegex(ValueError, reason):
                    local_assets(path, raw.replace(old, wrong))

    def test_swapped_figures(self):
        # Both images still exist and both are used exactly once.
        swapped = body(1).replace("build-fixed.png", "temp.png").replace(
            "build-error.png", "build-fixed.png").replace("temp.png", "build-error.png")
        with self.assertRaisesRegex(ValueError, "错序"):
            local_assets(ROOT / "output/v1/generated.md", swapped)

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

    def test_archived_blobs(self):
        """Compare each file with the Git snapshot that introduced it."""
        first = "handmade/homework1.md"
        expected = blobs("phase1-baseline", first)
        self.assertEqual(expected[first], "4cd97f69102d0446e26b3d662617adf448d05984")
        for i in range(1, 8):
            week = f"inputs/week{i+2:02}"
            files = [f"skill/v{i}/skill.md", f"skill/v{i}/changelog.md", f"output/v{i}/generated.md"]
            if i > 1:
                files.append(f"feedback/v{i-1}-to-v{i}.md")
            group = blobs(f"skill-v{i}", *files, week)
            self.assertTrue(set(files + [week + "/source-notes.md"]) <= group.keys())
            expected.update(group)
        self.assertEqual(sum(p.endswith(".png") for p in expected), 26)
        self.assertEqual(sum(p.endswith(".txt") for p in expected), 12)
        expected.update(blobs("a56dd6a", "inputs/history"))
        inputs = blobs("7613497", "evaluation/criteria.md", "evaluation/week10")
        self.assertEqual(len(inputs), 5)
        expected.update(inputs)
        results = blobs("9fe716c", "evaluation")
        self.assertEqual(len(results), 14)
        expected.update(results)
        self.assertTrue(all(expected[p] == sha for p, sha in inputs.items()))
        # Respect .gitattributes: normalize text EOLs, preserve PNG and homework1 bytes.
        actual = git("-c", "core.safecrlf=false", "hash-object", "--", *expected).decode().splitlines()
        self.assertEqual(len(actual), len(expected))
        tracked = blobs("HEAD")
        for (rel, sha), observed in zip(expected.items(), actual):
            self.assertEqual(observed, sha, rel)
            self.assertEqual(tracked[rel], sha, rel)

    def test_history(self):
        milestones = ["phase1-baseline", *(f"skill-v{i}" for i in range(1, 8)), "final-report", "HEAD"]
        for a, b in zip(milestones, milestones[1:]):
            git("merge-base", "--is-ancestor", a, b)
        git("merge-base", "--is-ancestor", "7613497", "9fe716c")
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
