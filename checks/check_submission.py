"""Report the coursework checklist using Git's tracked files, without grading authorship."""
import re
import subprocess
from collections import Counter

from verify_draft import ROOT, local_assets, require


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf8").strip()


def read(path):
    source = ROOT / path
    require(source.is_file(), f"文件缺失 {path}")
    text = source.read_text(encoding="utf8").strip()
    require(text, f"文件为空 {path}")
    local_assets(source, text)
    return text


def annotated_change(before, after):
    """A Markdown link, checkbox, or a comment alone is not an edited passage."""
    def plain(s):
        s = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", s)
        s = re.sub(r"`[^`\n]+`", "CODE", s)
        s = re.sub(r"!\[.*?\]\([^)]+\)", "", s)
        return re.sub(r"\[([^\]\n]+)\]\([^)]+\)", r"\1", s)

    notes = re.compile(r"\[([^\[\]\n]+)\]")
    def body(s):
        return re.sub(r"\s+", "", notes.sub("", s))

    old, new = plain(before), plain(after)
    ignored = {"", "x", "X", "原因", "修改原因", "…"}
    reasons = [r.strip() for r in notes.findall(new) if r.strip() not in ignored]
    return bool(reasons and body(new) and body(new) != body(old))


def main():
    tracked = set(git("ls-files", "-z").split("\0"))
    tags = set(git("tag", "--list").splitlines())
    needed = ["README.md", "handmade/homework1.md", "report/final-analysis.md",
              "report/review.md", "feedback/v7-final.md"]
    for n in range(1, 8):
        needed += [f"skill/v{n}/skill.md", f"skill/v{n}/changelog.md", f"output/v{n}/generated.md"]
        if n > 1:
            needed.append(f"feedback/v{n-1}-to-v{n}.md")
        require(f"skill-v{n}" in tags, f"未找到 skill-v{n}")
    for rel in needed:
        require(rel in tracked, f"尚未纳入 Git 版本管理 {rel}")
        read(rel)
    require("final-report" in tags, "尚无首次报告标签")
    print("已核对首次原稿、七版 Skill 和设计记录、七版原稿、六次改版反馈、终版技术复核与总结。")
    dates = Counter(git("log", "--format=%cs", "HEAD").splitlines())
    print("按提交者日期计数", "、".join(f"{day} 共 {dates[day]} 条" for day in sorted(dates)))
    print("Phase 1 标签", "已记录，需人核实" if "phase1-handmade" in tags else "缺 phase1-handmade")
    print("handmade/reflection.md", "需本人核实内容" if "handmade/reflection.md" in tracked
          and read("handmade/reflection.md") else "尚未归档")
    for i in range(1, 8):
        folder = f"output/v{i}"
        path = folder + "/human-edited.md"
        if path not in tracked:
            status = "尚未归档"
        elif annotated_change(read(folder + "/generated.md"), read(path)):
            status = "检测到方括号和改动，需人工核对修改原因及来源"
        else:
            status = "需检查正文改动和批注，颜色标注须人工查看"
        print(path, status)
    print("人工核对项包括独立完成情况、反思与后续设计的联系、逐轮修改原因和个人收获。")


if __name__ == "__main__":
    main()
