"""Render the nine-page Markdown report from a full Git checkout on Windows."""
import os
import re
import subprocess
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "report/final-analysis.md"
OUT = ROOT / "output/pdf/AI-Skill-迭代开发总结报告.pdf"
URL = "https://github.com/zjf134/linux-prework-skill-iteration"
RELEASE = "final-report-r2"
FIGURES = {}
FONTS = Path(os.environ.get("PREWORK_FONTS", "C:/Windows/Fonts"))
for alias, file in (("C", "msyh.ttc"), ("B", "msyhbd.ttc"),
                    ("M", "consola.ttf"), ("MB", "consolab.ttf"),
                    ("A", "arial.ttf"), ("AB", "arialbd.ttf")):
    fm.registerFont(TTFont(alias, str(FONTS / file), subfontIndex=0))

W, H = A4
L = 43
D = W - 2 * L
R = W - L
INK, TEXT, MUTED = "#142D42", "#21394A", "#4C6675"
TEAL, LIGHT, GREEN = "#006D6A", "#E8F5F2", "#45DFBC"
BLUE, LINE, PALE, WHITE = "#125988", "#C5D6DB", "#F2F6F7", "#FFFFFF"
RED, PINK = "#9E452D", "#FFF1E9"
SECTIONS = ["摘要", "作业基线", "版本索引", "概念核对", "边界验证",
            "跨架构复核", "同题复测", "版本差异", "学习总结"]
WIDTHS = {2: [.20, .22, .58], 3: [.17, .325, .346, .159],
          4: [.30, .22, .48], 5: [.20, .16, .27, .37],
          6: [.225, .175, .165, .435], 7: [.363] + [.091] * 7,
          8: [.22, .56, .22], 9: [.24, .76]}
C = None


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf8").strip()


def versions():
    vals = (ROOT / "evaluation/results.md").read_text(encoding="utf8").splitlines()
    rows = [list(map(int, row.strip("|").split("|")[1:])) for row in vals if row.startswith("| [v")]
    assert len(rows) == 7 and all(sum(row[:8]) == row[8] for row in rows)
    return rows


RESULTS = versions()
SCORES = [x[8] for x in RESULTS]
TAGS = [git("rev-parse", f"skill-v{i}^{{commit}}") for i in range(1, 8)]
NUMSTAT = [tuple(map(int, git("diff", "--numstat", f"skill-v{i}:skill/v{i}/skill.md",
                               f"skill-v{i+1}:skill/v{i+1}/skill.md").split("\t")[:2]))
           for i in range(1, 7)]


def ink(value):
    return HexColor(value)


def rect(x, y, w, h, color):
    if C:
        C.setFillColor(ink(color))
        C.rect(x, H - y - h, w, h, stroke=0, fill=1)


def line(x1, y1, x2, y2, color=LINE, weight=.65):
    if C:
        C.setStrokeColor(ink(color))
        C.setLineWidth(weight)
        C.line(x1, H - y1, x2, H - y2)


def dot(x, y, rad, color):
    if C:
        C.setFillColor(ink(color))
        C.circle(x, H - y, rad, stroke=0, fill=1)


def measure(s, font, fs):
    return fm.stringWidth(s, font, fs)


def write(x, y, s, font="C", fs=11, color=TEXT, align="left"):
    if not C:
        return
    w = measure(s, font, fs)
    x -= w * ({"left": 0, "center": .5, "right": 1}[align])
    if x < -0.1 or x + w > W + .1 or y > H - 4:
        raise ValueError((x, y, s))
    C.setFont(font, fs)
    C.setFillColor(ink(color))
    C.drawString(x, H - y, s)


def urlbox(x, y, w, h, url):
    if C:
        C.linkURL(url, (x, H-y-h, x+w, H-y), relative=0, thickness=0)


def link_for(target):
    if target.startswith("https://"):
        return target
    file = (SOURCE.parent / target).resolve()
    if not file.is_file():
        raise FileNotFoundError(file)
    p = file.relative_to(ROOT).as_posix()
    version = re.match(r"(?:output|skill)/(v[1-7])/", p)
    ref = "skill-" + version[1] if version else RELEASE
    return f"{URL}/blob/{ref}/" + quote(p, safe="/")


@lru_cache(maxsize=4096)
def wrap(s, font, fs, width):
    """Keep identifiers intact and avoid dangling closing punctuation."""
    tokens = re.findall(r"[a-zA-Z0-9_/.@:+\-]+| +|.", s)
    closing = "。，！？、：）”》】％"
    opening = "《“（【"
    lines, current = [], ""
    for tok in tokens:
        if measure(tok, font, fs) > width:
            raise ValueError(f"word too wide for column: {tok!r} {width}")
        if not current:
            current = tok.lstrip()
        elif measure(current + tok, font, fs) <= width:
            current += tok
        elif tok == " ":
            lines.append(current.strip())
            current = ""
        else:
            take = ""
            if (tok[0] in closing or current[-1] in opening) and len(current) >= 2:
                last = re.search(r"([a-zA-Z0-9_/.@:+\-]+|.)$", current.rstrip())
                if last and measure(last[1] + tok, font, fs) < width:
                    take = last[1]
                    current = current.rstrip()[:-len(take)]
            lines.append(current.strip())
            current = take + tok.lstrip()
    if current.strip():
        lines.append(current.strip())
    if width > 230 and len(lines) > 1 and len(lines[-1]) < 4:
        prev = lines[-2]
        j = max(len(prev)-6, 2)
        while j > 1 and (prev[j] in closing or prev[j].isascii() or prev[j-1] in opening):
            j -= 1
        if measure(prev[j:] + lines[-1], font, fs) <= width:
            joiner = " " if prev[-1].isascii() or lines[-1][0].isascii() else ""
            lines[-2], lines[-1] = prev[:j].rstrip(), prev[j:].strip() + joiner + lines[-1]
    return lines


def para(y, s, fs, gap, box=False):
    px = 13 if box else 0
    rows = wrap(s, "C", fs, D - 2*px)
    lead = fs * 1.65
    h = len(rows) * lead + (16 if box else 0)
    if box:
        rect(L, y, D, h, LIGHT)
        rect(L, y, 2.7, h, TEAL)
    for j, row in enumerate(rows):
        write(L+px, y+fs+(8 if box else 0) + j*lead, row, "C", fs, INK if box else TEXT)
    return y+h+gap


def foot(index):
    line(L, H-49, R, H-49)
    write(L, H-30, "张俊峰    /    20262818", "C", 8.6, MUTED)
    write(W/2, H-30, "AI Skill 迭代开发", "C", 8.6, MUTED, "center")
    write(R, H-30, f"{index:02d}   /   09", "MB", 9.4, INK, "right")


def header(index, title):
    write(L, 38, "LINUX    /    KERNEL", "AB", 9.2, TEAL)
    write(L+111, 38, "《Linux 内核原理与分析》", "C", 8.9, MUTED)
    write(R, 38, f"{index:02d}     {SECTIONS[index-1]}", "B", 9.25, TEAL, "right")
    line(L, 51, R, 51)
    rect(L, 50, 46, 2.4, TEAL)
    size = min(24.4, D / measure(title, "B", 1))
    write(L, 94, title, "B", size, INK)


def cover(title, sub, who):
    rect(0, 0, W, 214, INK)
    rect(L, 37, 28, 3, GREEN)
    write(L+38, 42, "LINUX   /   KERNEL     •     2026", "AB", 9.5, "#A5E8DA")
    write(R, 42, "第二次技术复核    /    2026.12.20", "B", 9.7, "#B5EBDD", "right")
    write(L, 108, title, "B", 35, WHITE)
    write(L, 145, sub, "C", 16.3, "#D5E6EC")
    write(L, 188, who, "C", 10, "#C4DDE4")
    for j, val in enumerate(SCORES):
        x = R - 95 + j*15
        bh = val*8.4
        rect(x, 185-bh, 7.5, bh, GREEN if j == 6 else "#407280")


def links(value, index):
    data = re.findall(r"\[(.*?)\]\((.*?)\)", value)
    if not data:
        raise ValueError("Missing source links")
    x, y = L, H - 69
    if index == 1:
        name, url = data[0]
        write(x, y, "私有仓库", "B", 9.8, TEAL)
        write(x+56, y, name, "MB", 10.8, INK)
        urlbox(x, y-13, D, 18, url)
        return
    write(x, y, "查阅", "B", 8.9, MUTED)
    x += 33
    fs = min(9.25, (D-34-(len(data)-1)*19) / sum(measure(t, "C", 1) for t, u in data))
    for j, (s, href) in enumerate(data):
        if j:
            dot(x-9.5, y-3.3, 1.1, "#9CB3BA")
        w = measure(s, "C", fs)
        write(x, y, s, "C", fs, TEAL)
        urlbox(x, y-12, w, 17, link_for(href))
        x += w + 19


def curve(y):
    write(L, y+14, "同题覆盖数", "B", 11, INK)
    write(R, y+14, "每份稿件检查 8 项", "C", 9.4, MUTED, "right")
    x0, right = L+31, R-16
    zero = y+159
    span = 108
    for a in range(0, 9, 2):
        yy = zero-a/8*span
        line(x0, yy, right, yy, LINE if a else "#9AB2BC", .48)
        write(L+12, yy+3, str(a), "M", 9.1, MUTED, "right")
    pts = [(x0+i*(right-x0)/6, zero-s/8*span) for i, s in enumerate(SCORES)]
    if C:
        blob = C.beginPath()
        blob.moveTo(x0, H-zero)
        for x, t in pts:
            blob.lineTo(x, H-t)
        blob.lineTo(right, H-zero)
        blob.close()
        C.setFillColor(ink("#E7F6F2"))
        C.drawPath(blob, fill=1, stroke=0)
        for a in (2, 4, 6):
            yy = zero-a/8*span
            line(x0, yy, right, yy, "#CFE4E2", .45)
    for j, (x, yy) in enumerate(pts):
        if j:
            line(*pts[j-1], x, yy, TEAL, 2.1)
    for j, (x, yy) in enumerate(pts):
        dot(x, yy, 4.7, TEAL)
        dot(x, yy, 2, WHITE)
        write(x, yy-10, str(SCORES[j]), "AB", 12, TEAL, "center")
        write(x, zero+18, f"v{j+1}", "MB", 10.1, INK, "center")
        if C:
            C.linkRect("", "page7", (x-18, H-zero-22, x+18, H-yy+20),
                       relative=0, thickness=0)
    return y+191


def flow(y):
    cells = [("main", "传入 42"), ("f", "转交 42"), ("g", "返回 55"), ("main", "退出码 56")]
    width = (D-3*24)/4
    for i, (s, sub) in enumerate(cells):
        x = L + i*(width+24)
        rect(x, y, width, 55, PALE if i<3 else LIGHT)
        write(x+width/2, y+21, s, "MB", 13.3, TEAL, "center")
        write(x+width/2, y+41, sub, "C", 10.4, INK, "center")
        if i:
            line(x-19, y+27, x-5, y+27, TEAL, 1.1)
            line(x-9, y+24, x-5, y+27, TEAL, 1.1)
            line(x-9, y+30, x-5, y+27, TEAL, 1.1)
    return y+55

def stacks(y):
    data = (ROOT / "output/v7/generated.md").read_text(encoding="utf8")
    match = re.findall(r"^([XA]2)  old=(\w+)  saved=(\w+)  new=next=(\w+)", data, re.M)
    assert len(match) == 2
    for j, (no, old, saved, new) in enumerate(match):
        x = L+j*(D+14)/2
        ww = (D-14)/2
        rect(x, y, ww, 115, PALE)
        rect(x, y, ww, 2.1, TEAL if j else BLUE)
        write(x+11, y+21, no+("   /   x86-64" if j == 0 else "   /   ARM64"), "MB", 11.2, INK)
        write(x+ww-11, y+21, f"栈差 {int(old, 16)-int(saved, 16)} 字节", "B", 9.2, TEAL, "right")
        for k, (label, val) in enumerate(zip(("入口值", "旧栈保存值", "载入值"), (old, saved, new))):
            t = y+45+k*24
            write(x+11, t, label, "C", 9.65, MUTED)
            write(x+ww-11, t, val, "MB" if k == 2 else "M", 10.7, TEAL if k == 2 else INK, "right")
    return y+115


def diffchart(y):
    write(L, y+10, "相邻版本的 Skill 指令行数变化", "B", 9.8, MUTED)
    write(R, y+10, "新增 / 删除", "C", 9.2, MUTED, "right")
    scale = 23.0 / max(max(row) for row in NUMSTAT)
    for i, (add, rem) in enumerate(NUMSTAT):
        x = L+(i+.5)*D/6
        zero = y+53
        line(L+i*D/6+3, zero, L+(i+1)*D/6-3, zero, LINE, .8)
        rect(x-6, zero-add*scale, 12, add*scale, TEAL)
        if rem:
            rect(x-6, zero+.7, 12, rem*scale, "#CF7754")
        write(x+10, zero-add*scale+5, f"+{add}", "MB", 8.5, TEAL)
        write(x+10, zero+max(9,rem*scale), f"-{rem}" if rem else "0", "MB", 8.5, RED)
        write(x, y+92, f"v{i+1}  →  v{i+2}", "C", 9.1, INK, "center")
    return y+99


def table(y, data, index, f):
    widths = [q * D for q in WIDTHS[index]]
    rows = [[cell.strip() for cell in k.strip("|").split("|")] for k in data.splitlines()]
    rows.pop(1)
    if index == 7:
        assert [[int(x) for x in row[1:]] for row in rows[1:]] == [
            [r[j] for r in RESULTS] for j in range(9)]
    if index == 3:
        assert [k[-1] for k in rows[1:]] == [t[:7] for t in TAGS]
    for r, row in enumerate(rows):
        assert len(row) == len(widths)
        top = r == 0
        is_total = index == 7 and r == len(rows)-1
        size = f - (.8 if index in (3, 7) else .55)
        pad = 7.4 if index != 7 else 5
        pitch = 1.48*size
        hpad = 6.1 if index != 7 else 4.3
        if top:
            hpad = 6.8
        cells = []
        for j, (word, width) in enumerate(zip(row, widths)):
            font = "B" if top or is_total or (j == 0 and index != 7) else "C"
            if not top and index == 3 and j == 3:
                font = "MB"
            if index == 7 and j:
                font = "MB" if top else "AB"
            lines = wrap(word, font, size, width-2*pad)
            cells.append((font, lines))
        height = max(len(lines) for _, lines in cells)*pitch + 2*hpad
        fill = INK if top else LIGHT if is_total else WHITE if r%2==1 else PALE
        rect(L, y, D, height, fill)
        x = L
        for j, ((font, lines), width) in enumerate(zip(cells, widths)):
            fg = WHITE if top else TEAL if is_total or j == 0 and index != 7 else TEXT
            cx, align = (x+width/2, "center") if index == 7 and j else (x+pad, "left")
            if index == 7 and j and not top and not is_total:
                passed = lines[0] == "1"
                rect(x+2, y+1.1, width-4, height-2.2, "#D9F0EA" if passed else "#F2F4F5")
                fg = TEAL if passed else MUTED
            if index == 3 and j == 3 and not top:
                urlbox(x, y, width, height, URL+"/commit/"+TAGS[r-1])
                fg = TEAL
            if index == 3 and j == 0 and not top:
                urlbox(x, y, width, height, URL+f"/blob/skill-v{r}/output/v{r}/generated.md")
            pos = y+(height-len(lines)*pitch)/2+size*1.1
            for k, row_text in enumerate(lines):
                write(cx, pos+k*pitch, row_text, font, size, fg, align)
            x += width
        y += height
        if not top:
            line(L, y, R, y, LINE, .39)
    return y


def code(y, raw, fs):
    lines = raw.splitlines()
    isdiff = lines[0] == "```diff"
    statements = lines[1:-1]
    sz = min(fs-.3, 10.75)
    step = sz*1.65
    if isdiff:
        for s in statements:
            plus = s.startswith("+")
            bg, fg = (LIGHT, TEAL) if plus else (PINK, RED)
            rect(L, y, D, step+6, bg)
            write(L+10, y+sz+4, s[0], "MB", sz+2, fg)
            write(L+28, y+sz+4, s[2:], "C", sz, fg)
            y += step+6
        return y
    h = step*len(statements)+19
    rect(L, y, D, h, INK)
    for i, s in enumerate(statements):
        write(L+13, y+10+sz+i*step, s, "M", sz, "#E8F8F6")
    return y+h


def content(blocks, index, fs, gap):
    y = 235 if index == 1 else 116
    for number, b in enumerate(blocks):
        if b.startswith("## "):
            if number:
                y += 3
            write(L, y+fs+2, b[3:], "B", fs+2.4, TEAL)
            y += fs+3+gap*.75
        elif b.startswith("!["):
            # The Markdown preview uses the very same drawings as the PDF.
            key = re.fullmatch(r"!\[.+?\]\(figures/(\w+)\.png\)", b)[1]
            bottom = {"curve": curve, "flow": flow, "stacks": stacks, "diff": diffchart}[key](y)
            if C:
                FIGURES[key] = (index - 1, (L-5, y-5, R+5, bottom+5))
            y = bottom + gap
        elif b.startswith("|"):
            y = table(y, b, index, fs)+gap
        elif b.startswith("```"):
            y = code(y, b, fs)+gap
        elif b.startswith("> "):
            y = para(y, b[2:], fs-.3, gap, True)
        else:
            y = para(y, b, fs, gap)
    return y-gap


def render():
    global C
    FIGURES.clear()
    OUT.parent.mkdir(exist_ok=True, parents=True)
    pages = SOURCE.read_text(encoding="utf8").strip().split("\n\n---\n\n")
    assert len(pages) == 9
    pdf = BytesIO()
    cv = Canvas(pdf, pagesize=A4, pageCompression=1, invariant=0, lang="zh-CN")
    cv.setTitle("AI Skill 迭代开发 | Linux 内核预习作业的七轮验证")
    cv.setSubject("七版 Skill 的逐版检查、同题复测和 Git 记录 | " + RELEASE)
    cv.setAuthor("张俊峰")
    cv.setCreator("report/build_report.py")
    cv.showOutline()
    for index, source in enumerate(pages, 1):
        items = source.split("\n\n")
        headline = items[0][2:]
        middle = items[3:-1] if index == 1 else items[1:-1]
        size = 11.6
        while size >= 9.65 and content(middle, index, size, 8.5) > H-98:
            size = round(size-.1, 2)
        gap = 8.5
        while gap < 20 and content(middle, index, size, gap+.25) < H-100:
            gap += .25
        C = cv
        key = f"page{index}"
        cv.bookmarkPage(key)
        cv.addOutlineEntry(f"{index:02d}  {headline}", key, 0)
        if index == 1:
            cover(headline, items[1], items[2])
        else:
            header(index, headline)
        final_y = content(middle, index, size, gap)
        links(items[-1], index)
        foot(index)
        print(f"{index}  {headline}  font={size:.1f}  gap={gap:.1f}  end={final_y:.1f}")
        if final_y > H-90 or size < 9.65:
            raise ValueError(f"Page {index} overflow")
        cv.showPage()
        C = None
    cv.save()
    if set(FIGURES) != {"curve", "flow", "stacks", "diff"}:
        raise ValueError("报告图表不齐全")
    folder = SOURCE.parent / "figures"
    folder.mkdir(exist_ok=True)
    with pymupdf.open(stream=pdf.getvalue(), filetype="pdf") as doc:
        for key, (page, clip) in FIGURES.items():
            path = folder / f"{key}.png"
            doc[page].get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=clip).save(str(path))
    OUT.write_bytes(pdf.getvalue())
    print(OUT)


if __name__ == "__main__":
    render()
