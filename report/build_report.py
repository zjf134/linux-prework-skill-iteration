"""Typeset the nine-page course report and its Markdown figures on Windows."""
from functools import lru_cache
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "report/final-analysis.md"
OUT = ROOT / "output/pdf/AI-Skill-迭代开发总结报告.pdf"
REPO = "https://github.com/zjf134/linux-prework-skill-iteration"
RELEASE = "final-report-r4"
FONTS = Path(os.environ.get("PREWORK_FONTS", "C:/Windows/Fonts"))
for alias, name in (("Song", "simsun.ttc"), ("Hei", "simhei.ttf"),
                    ("Roman", "times.ttf"), ("Bold", "timesbd.ttf"), ("Code", "consola.ttf")):
    pdfmetrics.registerFont(TTFont(alias, str(FONTS / name), subfontIndex=0))

W, H = letter
L, R, D = 72, W-72, W-144
BLACK, INK, LINK = "#000000", "#141414", "#234E73"
BORDER, PALE, NOTE = "#D9D9D9", "#E8EDF2", "#505050"
# Column widths are in points. All tables span the 6.5 inch text area.
COLS = {1: [85, 63, 320], 2: [77, 92, 299], 3: [75, 112, 223, 58],
        4: [124, 90, 254], 5: [88, 61, 128, 191], 6: [94, 78, 72, 224],
        7: [174]+[42]*7, 8: [88, 278, 102], 9: [94, 374]}
WORD = re.compile(r"[a-zA-Z0-9_/.:@+\-]+| +|.")
LATIN = re.compile(r"[\x20-\x7e]+|[^\x20-\x7e]+")
CLOSING = "。，！？、：；）”》】％」"
OPENING = "《“（【「"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf8").strip()


def target(href):
    if href.startswith("https://"):
        return href
    path = (ROOT / "report" / href).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    rel = path.relative_to(ROOT).as_posix()
    version = re.match(r"(?:output|skill)/(v[1-7])/", rel)
    tag = "skill-" + version[1] if version else RELEASE
    return f"{REPO}/blob/{tag}/{quote(rel)}"


def pieces(text, bold=False, code=False):
    for piece in LATIN.findall(text):
        if piece.isascii():
            face = "Code" if code else ("Bold" if bold else "Roman")
        else:
            face = "Hei" if bold else "Song"
        yield face, piece


@lru_cache(maxsize=16000)
def width(text, size, bold=False, code=False):
    return sum(pdfmetrics.stringWidth(s, face, size) for face, s in pieces(text, bold, code))


@lru_cache(maxsize=1600)
def wrap(text, size, limit, bold=False):
    lines, current = [], ""
    for word in WORD.findall(text):
        if width(word, size, bold) > limit:
            raise ValueError(f"单词过长 {word} / {limit}")
        if not current:
            current = word.lstrip()
        elif width(current+word, size, bold) <= limit:
            current += word
        else:
            rest = ""
            if word[0] in CLOSING or current[-1] in OPENING:
                last = WORD.findall(current.rstrip())[-1]
                if width(last+word, size, bold) <= limit:
                    rest = last
                    current = current.rstrip()[:-len(last)]
            if current.strip():
                lines.append(current.rstrip())
            current = rest + word.lstrip()
    if current.strip():
        lines.append(current.strip())
    if len(lines) > 1 and width(lines[-1], size, bold) < size*3:
        prev = lines[-2]
        pos = max(0, len(prev)-5)
        while pos and (prev[pos].isascii() or prev[pos] in CLOSING or prev[pos-1] in OPENING):
            pos -= 1
        if pos and width(prev[pos:] + lines[-1], size, bold) < limit:
            lines[-2:] = [prev[:pos].rstrip(), prev[pos:] + lines[-1]]
    return lines


def data():
    rows = (ROOT / "evaluation/results.md").read_text(encoding="utf8").splitlines()
    scores = [list(map(int, ln.strip("|").split("|")[1:10])) for ln in rows if ln.startswith("| [v")]
    if len(scores) != 7 or any(sum(row[:8]) != row[8] for row in scores):
        raise ValueError("同题复测数值不一致")
    tags = git("rev-parse", *(f"skill-v{i}^{{commit}}" for i in range(1, 8))).splitlines()
    files = [f"skill-v{i}:skill/v{i}/skill.md" for i in range(1, 8)]
    diff = [tuple(map(int, git("diff", "--numstat", a, b).split("\t")[:2]))
            for a, b in zip(files, files[1:])]
    stacks = re.findall(r"^([XA]2)  old=(\w+)  saved=(\w+)  new=next=(\w+)",
                        (ROOT / "output/v7/generated.md").read_text(encoding="utf8"), re.M)
    if [row[0] for row in stacks] != ["X2", "A2"]:
        raise ValueError("缺少两组栈值")
    return scores, tags, diff, stacks


class Report:
    def __init__(self, cv):
        self.cv = cv
        self.figures = {}
        self.scores, self.tags, self.diff, self.stack_data = data()

    def line(self, x1, y1, x2, y2, colour=BORDER, weight=.5):
        self.cv.setStrokeColor(HexColor(colour))
        self.cv.setLineWidth(weight)
        self.cv.line(x1, H-y1, x2, H-y2)

    def box(self, x, y, w, h, colour):
        self.cv.setFillColor(HexColor(colour))
        self.cv.rect(x, H-y-h, w, h, stroke=0, fill=1)

    def write(self, x, y, s, size=12, bold=False, code=False, colour=INK, align=0, url=None):
        length = width(s, size, bold, code)
        x -= align * length
        if x < L-.5 or x+length > R+.5:
            raise ValueError(f"第 {self.page} 页超出页边距 {s} {x} {x+length}")
        if url:
            self.cv.linkURL(url, (x, H-y-2.5, x+length, H-y+size), thickness=0)
            colour = LINK
            self.line(x, y+1.4, x+length, y+1.4, colour, .42)
        self.cv.setFillColor(HexColor(colour))
        for face, part in pieces(s, bold, code):
            if face == "Hei":
                # The reference uses a 0.0286 em stroke on Chinese headings
                # and on Song table headers. Latin headings use native bold.
                face = "Song" if size < 12 else "Hei"
                self.cv.saveState()
                self.cv.setStrokeColor(HexColor(colour))
                self.cv.setLineWidth(size*.0286)
                obj = self.cv.beginText(x, H-y)
                obj.setFont(face, size)
                obj.setTextRenderMode(2)
                obj.textOut(part)
                self.cv.drawText(obj)
                self.cv.restoreState()
            else:
                self.cv.setFont(face, size)
                self.cv.drawString(x, H-y, part)
            x += pdfmetrics.stringWidth(part, face, size)
        return x

    def table(self, y, block):
        rows = [[s.strip() for s in line.strip("|").split("|")] for line in block.splitlines()]
        rows.pop(1)
        if self.page == 3 and [r[-1] for r in rows[1:]] != [s[:7] for s in self.tags]:
            raise ValueError("版本提交号不匹配")
        if self.page == 7 and [list(map(int, r[1:])) for r in rows[1:]] != [list(t) for t in zip(*self.scores)]:
            raise ValueError("覆盖数与复测表不符")
        cols = COLS[self.page]
        size = 10.45
        for i, row in enumerate(rows):
            if len(row) != len(cols) or sum(cols) != D:
                raise ValueError(row)
            bold = i == 0 or (self.page == 7 and i == len(rows)-1)
            cells = [wrap(s, size, w-9.5, bold) for s, w in zip(row, cols)]
            h = 6.5 + max(map(len, cells))*15
            if not i:
                self.box(L, y, D, h, PALE)
            self.line(L, y, R, y)
            x = L
            for j, (lines, w) in enumerate(zip(cells, cols)):
                self.line(x, y, x, y+h)
                url = None
                if self.page == 3 and i and j in (0, 3):
                    url = (f"{REPO}/commit/{self.tags[i-1]}" if j else
                           f"{REPO}/blob/skill-v{i}/output/v{i}/generated.md")
                if self.page == 3 and i and j == 1:
                    ref = "../skill/v1/changelog.md" if i == 1 else f"../feedback/v{i-1}-to-v{i}.md"
                    url = target(ref)
                centre = self.page == 7 and j > 0
                for k, word in enumerate(lines):
                    self.write(x+(w/2 if centre else 4.6), y+13.6+k*15, word, size, bold,
                               align=.5 if centre else 0, url=url)
                x += w
            self.line(R, y, R, y+h)
            y += h
        self.line(L, y, R, y)
        return y

    def curve(self, y):
        left, right = L+37, R-19
        zero = y+126
        self.write(L, y+10, "覆盖项数", 10.45)
        for n in range(0, 9, 2):
            pos = zero-12*n
            self.line(left, pos, right, pos, BORDER if n else NOTE)
            self.write(left-9, pos+3, str(n), 10, align=1)
        pts = [(left+i*(right-left)/6, zero-12*row[8]) for i, row in enumerate(self.scores)]
        for a, b in zip(pts, pts[1:]):
            self.line(*a, *b, LINK, 1.25)
        for i, (x, yy) in enumerate(pts):
            self.cv.setFillColor(HexColor(LINK))
            self.cv.circle(x, H-yy, 2.6, fill=1, stroke=0)
            self.write(x, yy-6, str(self.scores[i][8]), 12, True, align=.5)
            self.write(x, zero+14, f"v{i+1}", 10.45, align=.5)
            self.cv.linkRect("", "page7", (x-15, H-zero-17, x+15, H-yy+17), thickness=0)
        return zero+19

    def flow(self, y):
        for i, (s, desc) in enumerate([("main", "传入 42"), ("f", "转交 42"), ("g", "返回 55"), ("main", "退出码 56")]):
            x = L+i*123
            self.box(x, y, 99, 21, PALE)
            self.line(x, y, x+99, y)
            self.line(x, y+21, x+99, y+21)
            self.line(x, y+44, x+99, y+44)
            for xx in [x, x+99]:
                self.line(xx, y, xx, y+44)
            self.write(x+49.5, y+14, s, 11, True, align=.5)
            self.write(x+49.5, y+36, desc, 10.45, align=.5)
            if i:
                self.write(x-12, y+25, "→", 12, align=.5)
        return y+44

    def stacks(self, y):
        for i, (scene, old, saved, new) in enumerate(self.stack_data):
            x = L+239*i
            self.box(x, y, 229, 21, PALE)
            self.write(x+5, y+14, scene+("   ARM64" if i else "   x86-64"), 10.45, True)
            self.write(x+224, y+14, f"栈差 {int(old,16)-int(saved,16)} 字节", 10.45, align=1)
            for j, (s, num) in enumerate(zip(("入口值", "旧栈保存值", "目标载入值"), (old, saved, new))):
                self.write(x+5, y+35+j*20, s, 10.45)
                self.write(x+224, y+35+j*20, num, 10, code=True, align=1)
            for xx in [x, x+229]:
                self.line(xx, y, xx, y+81)
            for yy in [0, 21, 41, 61, 81]:
                self.line(x, y+yy, x+229, y+yy)
        return y+81

    def diff_chart(self, y):
        base = y+47
        self.line(L, base, R, base, NOTE)
        for i, (inc, dec) in enumerate(self.diff):
            x = L+39+78*i
            self.box(x-12, base-1.8*inc, 12, inc*1.8, LINK)
            if dec:
                self.box(x-12, base+.5, 12, dec*1.8, "#868686")
            self.write(x+3, base-inc*1.8+6, f"+{inc}", 10, True)
            self.write(x+3, base+max(10, dec*1.8), f"-{dec}" if dec else "0", 10)
            self.write(x, y+95, f"v{i+1} → v{i+2}", 10.45, align=.5)
        return y+100

    def figure(self, y, block, zoom):
        caption, rel = re.fullmatch(r"!\[(.+?)\]\((.+?)\)", block).groups()
        if rel.startswith("figures/"):
            key = Path(rel).stem
            fn = {"curve": self.curve, "flow": self.flow, "stacks": self.stacks, "diff": self.diff_chart}[key]
            bottom = fn(y)
            self.figures[key] = (self.page-1, (L-3, y-3, R+3, bottom+3))
        else:
            img = ImageReader(str((ROOT / "report" / rel).resolve()))
            w, h = img.getSize()
            want = {4: D, 5: 428, 6: 400}[self.page]*zoom
            bottom = y + h*want/w
            self.cv.drawImage(img, (W-want)/2, H-bottom, want, bottom-y)
        self.write(W/2, bottom+15.2, caption, 10.45, align=.5)
        return bottom+19

    def links(self, y, block):
        matches = re.findall(r"\[([^]]+)\]\(([^)]+)\)", block)
        x = L
        size = 10.45
        if self.page == 1:
            x = self.write(x, y+11, "项目仓库　", size)
        for i, (label, href) in enumerate(matches):
            if x + width(label, size)+16 > R:
                x, y = L, y+16
            elif i:
                x = self.write(x, y+11, "　", size)
            x = self.write(x, y+11, label, size, url=target(href))
        return y+16

    def chapter(self, page, source, gap, zoom):
        self.page = page
        blocks = source.split("\n\n")
        title = blocks.pop(0).lstrip("# ")
        key = f"page{page}"
        self.cv.bookmarkPage(key)
        if page == 1:
            self.write(L, 91.1, title, 18.95, True, colour=BLACK)
            for i, meta in enumerate(blocks.pop(0).splitlines()):
                self.write(L, 122.7+i*18.7, meta, 11.05)
            y = 176.8
        else:
            self.cv.addOutlineEntry(title, key)
            self.write(L, 87.2, title, 15, True, colour=BLACK)
            y = 92+gap
        for j, b in enumerate(blocks[:-1]):
            if b.startswith("## "):
                if j:
                    y += 6
                self.cv.bookmarkHorizontalAbsolute(f"{key}.{j}", H-y+4)
                self.cv.addOutlineEntry(b[3:], f"{key}.{j}")
                self.write(L, y+15, b[3:], 15, True, colour=BLACK)
                y += 19
            elif b.startswith("### "):
                y += 4
                name = b[4:]
                self.cv.bookmarkHorizontalAbsolute(f"{key}.{j}", H-y+4)
                self.cv.addOutlineEntry(name, f"{key}.{j}", 1)
                self.write(L, y+12, name, 12, True, colour=BLACK)
                y += 16
            elif b.startswith("|"):
                y = self.table(y, b)
            elif b.startswith("!["):
                y = self.figure(y, b, zoom)
            elif b.startswith("```"):
                for row in b.splitlines()[1:-1]:
                    self.write(L+8.6, y+9.5, row, 9.5, code=True)
                    y += 12.2
            else:
                note = b.startswith("> ")
                size, leading = (10.45, 15) if note else (12, 17.1)
                for row in wrap(b[2:] if note else b, size, D):
                    self.write(L, y+size, row, size)
                    y += leading
            y += gap
        y = self.links(y+1, blocks[-1])
        self.write(W/2, 753.8, str(page), 9.95, align=.5, colour=NOTE)
        self.cv.showPage()
        return y


def render():
    pages = SOURCE.read_text(encoding="utf8").strip().split("\n\n---\n\n")
    if len(pages) != 9:
        raise ValueError("应有九页报告")
    stream = BytesIO()
    cv = Canvas(stream, pagesize=letter, pageCompression=1, lang="zh-CN")
    cv.setTitle("AI Skill 迭代开发总结报告")
    cv.setAuthor("张俊峰")
    cv.setSubject("Linux 内核原理与分析预习作业的七轮验证 | " + RELEASE)
    cv.setCreator("report/build_report.py")
    cv.showOutline()
    report = Report(cv)
    layout = [(6, 1), (6, 1), (7, 1), (5, 1), (3.5, 1), (3.5, 1), (7, 1), (4.5, 1), (7.5, 1)]
    ends = []
    for i, (source, (gap, zoom)) in enumerate(zip(pages, layout), 1):
        end = report.chapter(i, source, gap, zoom)
        ends.append(end)
        print(f"{i}  {source.splitlines()[0]}  end={end:.1f}")
    if max(ends) > H-72 or len(report.figures) != 4:
        raise ValueError("正文超出页边距或图表不全")
    cv.save()
    folder = SOURCE.parent / "figures"
    folder.mkdir(exist_ok=True)
    with pymupdf.open(stream=stream.getvalue(), filetype="pdf") as doc:
        for key, (page, clip) in report.figures.items():
            doc[page].get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=clip).save(str(folder / f"{key}.png"))
    OUT.parent.mkdir(exist_ok=True, parents=True)
    OUT.write_bytes(stream.getvalue())
    print(OUT)


if __name__ == "__main__":
    render()
