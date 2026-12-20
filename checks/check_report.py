"""Check the published PDF against its Markdown source and the Git archive."""
import argparse
from collections import Counter
import re
import subprocess
from urllib.parse import quote

import pymupdf

from verify_draft import LINK, ROOT, local_assets, require

REPO = "https://github.com/zjf134/linux-prework-skill-iteration"
RELEASE = "final-report-r4"
SOURCE = ROOT / "report/final-analysis.md"
PDF = ROOT / "output/pdf/AI-Skill-迭代开发总结报告.pdf"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def compact(text):
    return re.sub(r"\s+", "", text)


def visible(block):
    if block.startswith("```"):
        return "\n".join(block.splitlines()[1:-1])
    if block.startswith("|"):
        return "".join(row.replace("|", "") for row in block.splitlines()
                       if row.strip("-| "))
    return re.sub(r"^(?:#+|>) ", "", block)


def check_results(pages, doc):
    raw = (ROOT / "evaluation/results.md").read_text(encoding="utf8")
    source = [list(map(int, line.strip("|").split("|")[1:10]))
              for line in raw.splitlines() if line.startswith("| [v")]
    matrix = [list(map(int, line.strip("|").split("|")[1:]))
              for line in pages[6].splitlines() if re.match(r"^\| (?:[A-H]　|合计)", line)]
    require(len(source) == 7 and all(sum(row[:8]) == row[8] for row in source),
            "同题复测表的合计有误")
    require(matrix == [list(row) for row in zip(*source)], "第 7 页的矩阵与原始复测结果不符")
    # Chart value labels use a larger face than the axis labels.
    pts = [s for b in doc[0].get_text("dict")["blocks"] for ln in b.get("lines", [])
           for s in ln["spans"] if s["text"].isdigit() and abs(s["size"] - 12) < .1]
    require([int(s["text"]) for s in sorted(pts, key=lambda s: s["bbox"][0])] == matrix[-1],
            "封面数据点与第 7 页不符")
    print("同题覆盖数", *matrix[-1])


def verify_pdf(release=False):
    pages = SOURCE.read_text(encoding="utf8").strip().split("\n\n---\n\n")
    outline = [[len(h)-1, title, i] for i, page in enumerate(pages, 1)
               for h, title in re.findall(r"^(#{2,3}) (.+)$", page, re.M)]
    local_assets(SOURCE, "\n".join(pages))
    tracked = set(git("ls-files", "-z").decode().split("\0"))
    if release:
        tag_files = set(git("ls-tree", "-r", "-z", "--name-only", RELEASE).decode().split("\0"))
        require(git("show", f"{RELEASE}:{PDF.relative_to(ROOT).as_posix()}") == PDF.read_bytes(),
                "本地 PDF 与发布标签不同")
        tracked &= tag_files
    tags = git("rev-parse", *(f"skill-v{i}^{{commit}}" for i in range(1, 8))).decode().splitlines()
    files = set()
    n_urls = n_jumps = 0
    trees = {}
    commits = set(git("rev-list", RELEASE if release else "HEAD").decode().splitlines())
    with pymupdf.open(PDF) as doc:
        require(len(doc) == len(pages) == 9, "报告页数有误")
        require(not doc.is_repaired and not doc.needs_pass, "PDF 需要修复或加密")
        require(doc.get_toc() == outline and len(outline) == 31, "章节书签与标题或页码不符")
        require(RELEASE in doc.metadata["subject"], "未标明报告版本")
        check_results(pages, doc)
        for i, (p, raw) in enumerate(zip(doc, pages), 1):
            require(abs(p.rect.width - 612) < 1 and abs(p.rect.height - 792) < 1,
                    f"第 {i} 页尺寸不符")
            text = compact(p.get_text())
            require("\ufffd" not in text and "\x00" not in text, f"第 {i} 页有缺失字形")
            spans = [s for b in p.get_text("dict", flags=0)["blocks"]
                     for ln in b.get("lines", []) for s in ln["spans"]]
            footer = [s for s in spans if s["origin"][1] > 720]
            require(len(footer) == 1 and footer[0]["text"] == str(i)
                    and abs(sum(footer[0]["bbox"][::2])/2 - 306) < .3
                    and abs(footer[0]["origin"][1]-753.8) < .3, f"第 {i} 页页码或位置不对")
            require(all(s["bbox"][0] >= 71 and s["bbox"][2] <= 541 for s in spans),
                    f"第 {i} 页有超出版心的文字")
            require(all(any(face in s["font"] and abs(s["size"]-pt) < .1 for s in spans)
                        for face, pt in [("SimHei", 15), ("SimSun", 12), ("TimesNewRoman", 9.95)]),
                    f"第 {i} 页标题、正文或页码字体不符")
            blocks = raw.split("\n\n")
            for b in blocks[:-1]:
                if b.startswith("!["):
                    _, label, href = LINK.fullmatch(b).groups()
                    require(compact(label) in text, f"第 {i} 页图注有误 {label}")
                    figure = (SOURCE.parent / href).resolve()
                    require(figure.relative_to(ROOT).as_posix() in tracked, f"图未归档 {href}")
                    expected = pymupdf.Pixmap(str(figure))
                    require(expected.width >= 1000, f"图分辨率不足 {href}")
                    if href.startswith("../inputs/"):
                        images = p.get_images()
                        require(len(images) == 1 and pymupdf.Pixmap(doc, images[0][0]).samples == expected.samples,
                                f"第 {i} 页截图与原件不同")
                    files.add(href)
                else:
                    require(compact(visible(b)) in text, f"第 {i} 页正文与源稿不符 {b[:65]}")
            expected = []
            for _, label, href in LINK.findall(blocks[-1]):
                require(compact(label) in text, f"第 {i} 页缺少链接文字 {label}")
                if href.startswith("https://"):
                    expected.append(href)
                else:
                    rel = (SOURCE.parent / href).resolve().relative_to(ROOT).as_posix()
                    require(rel in tracked, f"链接目标未归档 {rel}")
                    m = re.match(r"(?:output|skill)/(v[1-7])/", rel)
                    ref = "skill-" + m[1] if m else RELEASE
                    expected.append(f"{REPO}/blob/{ref}/{quote(rel)}")
            if i == 3:
                for v, sha in enumerate(tags, 1):
                    require(sha[:7] in text, f"v{v} 提交号不符")
                    expected += [f"{REPO}/commit/{sha}", f"{REPO}/blob/skill-v{v}/output/v{v}/generated.md"]
                    feedback = "skill/v1/changelog.md" if v == 1 else f"feedback/v{v-1}-to-v{v}.md"
                    require(feedback in tracked, f"第 3 页反馈未归档 {feedback}")
                    ref = "skill-v1" if v == 1 else RELEASE
                    expected.append(f"{REPO}/blob/{ref}/{feedback}")
            urls, jumps = [], []
            for link in p.get_links():
                require(link["from"] in p.rect and not link["from"].is_empty, f"第 {i} 页链接框越界")
                if link["kind"] == pymupdf.LINK_GOTO:
                    jumps.append(link["page"])
                else:
                    require(link["kind"] == pymupdf.LINK_URI, f"第 {i} 页发现异常链接类型")
                    urls.append(link["uri"])
            require(jumps == ([6] * 7 if i == 1 else []), f"第 {i} 页图内跳转位置错误")
            require(Counter(urls) == Counter(expected), f"第 {i} 页仓库链接不符")
            for uri in urls:
                if uri == REPO:
                    continue
                require(uri.startswith(REPO + "/"), f"报告引用其他仓库 {uri}")
                kind, ref, *rest = uri[len(REPO)+1:].split("/", 2)
                if kind == "commit":
                    require(not rest and ref in commits, f"未找到提交 {uri}")
                    continue
                require(kind == "blob" and rest, f"无效的仓库文件链接 {uri}")
                if ref == RELEASE and not release:
                    tree = tracked
                else:
                    if ref not in trees:
                        trees[ref] = set(git("ls-tree", "-r", "-z", "--name-only",
                                             ref).decode().split("\0"))
                    tree = trees[ref]
                require(rest[0] in tree, f"标签中不存在链接文件 {uri}")
            n_urls += len(urls)
            n_jumps += len(jumps)
        require(len(files) == 7, "图表或截图不全")
        print(f"{len(doc)} 页正文，{len(outline)} 个书签，{len(files)} 张图，{n_urls} 个仓库链接，{n_jumps} 处文内导航")
        if release:
            print(RELEASE, "存档 PDF 与本地文件一致")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="also check files against the release tag")
    verify_pdf(parser.parse_args().release)
