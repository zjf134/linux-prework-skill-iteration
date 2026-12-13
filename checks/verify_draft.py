"""Check Markdown assets and registered measurement claims with Python 3.9+."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'(!?)\[([^\]\n]*)\]\(([^)\n]+)\)')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def match(pattern, text):
    hit = re.search(pattern, text, re.M)
    require(hit, f"缺失或无法辨认的记录 {pattern!r}")
    return hit.groups()


def local_assets(path, text):
    count = 0
    for is_image, caption, href in LINK.findall(text):
        if is_image:
            require(caption.strip(), "图片缺少说明")
        u = urlsplit(href)
        if u.scheme in {"http", "https", "mailto"} or not u.path:
            continue
        target = (path.parent / unquote(u.path)).resolve()
        require(target.is_file() and target.stat().st_size, f"引用缺失 {href}")
        if is_image and target.suffix.lower() == ".png":
            require(target.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"PNG 无效 {href}")
        count += 1
    return count


def readlog(week, name):
    return (ROOT / "inputs" / f"week{week:02}" / "logs" / name).read_text(encoding="utf8")


def source_notes(week):
    return (ROOT / "inputs" / f"week{week:02}" / "source-notes.md").read_text(encoding="utf8")


def rotation(text):
    notes = source_notes(3)
    start, stop, step = match(r"从 (\d+) 至 (\d+)，每次递增 (\d+)", notes)
    count, = match(r"pid 1: yield at loop (\d+)", notes)
    require(match(r"请求从 (\d+) 到 (\d+)，每次增加 (\d+)", text) == (start, stop, step)
            and int(step) > 0 and (int(stop) - int(start)) % int(step) == 0, "v1 的调度节拍有误")
    require(match(r"任务 1 在 .loop (\d+)", text)[0] == count and
            match(r"(\d → \d → \d → \d → \d)", notes) == match(r"(\d → \d → \d → \d → \d)", text),
            "v1 的轮转顺序或恢复计数有误")
    return "节拍、轮转和计数与原图摘录一致"


def boot(text):
    notes = source_notes(4)
    address, = match(r"-gdb tcp:([\d.:]+) -S", notes)
    steps = re.findall(r"tbreak (\w+)", notes)
    require(steps and steps == re.findall(r"^tbreak (\w+)", text, re.M)
            and match(r"target remote ([\d.:]+)", text)[0] == address,
            "v2 调试地址或断点顺序有误")
    expected = match(r'init_filename.*?"(/[^"]+)"', notes)
    require(match(r'init_filename.*?"(/[^"]+)"', text) == expected, "v2 请求路径有误")
    require(match(r"version. 显示 .([\d.]+).，.pid. 显示 .(\d+)", text)
            == match(r"version. 返回 .([\d.]+).，.pid. 返回 .(\d+)", notes), "v2 独立场次的输出有误")
    return "断点、路径与独立启动场次均与归档摘录一致"


def syscall(text):
    notes = source_notes(5)
    require(match(r"getpid\(\). 均返回 (\d+)", notes) == match(r"都返回 (\d+)", text), "v3 strace PID 错误")
    for label, a, b in (("i386", "EAX", "EAX"), ("ARM64", "X8", "X0")):
        source = match(fr"{a}=(\d+)[、，]返回后 {b}=(\d+)", notes)
        observed = match(fr"{a} 为(?:调用号 )? *(\d+)[^\n]*?{b} 为(?:结果 )? *(\d+)", text)
        require(source == observed, f"v3 {label} 的寄存器或返回值错误")
    father, child = match(r"分别保留 (\d+) 和 (\d+)", notes)
    require(match(r"子进程将变量改为 (\d+)，父进程.*?仍是 (\d+)", text) == (child, father),
            "v3 父子变量记录有误")
    return "strace、两场寄存器和父子变量与原图摘录一致"


def return_path(text):
    data = readlog(6, "kernel-gdb.txt")
    nr, user = match(r"orig_ax=(\d+).*?\nuser_ip=(0x[\da-f]+)", data)
    ip, value = match(r"BACK IN USER MODE ===\ncs\s+0x33.*\nrip\s+(0x[\da-f]+).*\nrax\s+\S+\s+(\d+)", data)
    require(user == ip and value == match(r"Value returned is \$\d+ = (\d+)", data)[0],
            "保存地址、服务返回值或用户态现场不一致")
    require(match(r"RAX=(\d+)，CS=0x10", text)[0] == nr and
            match(r"user_ip=(0x[\da-f]+)", text)[0] == user and
            match(r"RIP=(0x[\da-f]+)，RAX=(\d+)", text) == (ip, value), "v4 返回现场与 GDB 不符")
    return "已核对调用号、保存地址、返回地址与结果"


def exec_and_stack(text):
    data = readlog(7, "exec-strace.txt")
    before, = match(r"BEFORE execve: pid=(\d+)", data)
    after, = match(r"AFTER execve: pid=(\d+) argc=2 argv\[1\]=child", data)
    parent, child = match(r"PARENT pid=(\d+) child=(\d+) exit=0", data)
    waited, = match(r"wait4 resumed>.* = (\d+)", data)
    require(before == after == child == waited and parent != child, "同场 PID 或回收异常")
    require(match(r"场次 B[^\n]*?父进程 (\d+)[^\n]*?执行前 (\d+)[^\n]*?执行后 (\d+)", text)
            == (parent, before, after), "v5 的场次 B 与日志不符")
    trace = readlog(7, "switch-gdb.txt")
    old, goal = match(r"RSP before=([0-9a-f]+) next_saved=([0-9a-f]+)", trace)
    new, saved, target = match(r"RSP after=(\w+) prev_saved=(\w+) next_saved=(\w+)", trace)
    pushes = len(re.findall(r":\s+push\s+%", trace))
    delta = int(old, 16) - int(saved, 16)
    require(new == target == goal and delta == pushes * 8 and pushes > 0, "栈切换证据不一致")
    require(match(r"0x(\w+) - 0x(\w+) = (\d+) 字节", text) == (old, saved, str(delta))
            and match(r"RSP after = next_saved = 0x(\w+)", text)[0] == new, "v5 栈差或目标地址错误")
    return "已核对 B 场 PID、回收结果及 C 场保存和载入"


def elf_observations():
    log = readlog(8, "gdb-transcript.txt")
    notes = (ROOT / "inputs/week08/source-notes.md").read_text(encoding="utf8")
    static, = match(r"static pt_regs: RIP=(0x\w+)", log)
    rip, = match(r"dynamic pt_regs: RIP=(0x\w+)", log)
    main, = match(r"main program AT_ENTRY=(0x\w+)", notes)
    entry, = match(r"static:\s+RIP=(0x\w+) = AT_ENTRY, AT_BASE=0", notes)
    observed, base, offset = match(r"dynamic: RIP=(0x\w+) = AT_BASE (0x\w+) \+ ld.so entry (0x\w+)", notes)
    require(static == entry and rip == observed, "图 4 转录与调试文本不符")
    return static, main, rip, base, offset


def elf_entry(text):
    static, main, rip, base, offset = elf_observations()
    require(int(base, 16) + int(offset, 16) == int(rip, 16) and rip != main,
            "动态样本的入口关系不成立")
    require(match(r"静态版 RIP = AT_ENTRY = (0x\w+)", text)[0] == static and
            match(r"动态版 AT_ENTRY = (0x\w+)", text)[0] == main and
            match(r"动态版 RIP = (0x\w+) \+ (0x\w+) = (0x\w+)", text) == (base, offset, rip),
            "v6 的 ELF 地址与图 4 不符")
    return "已核对两个样本的 RIP 和解释器入口关系"


def switch_claims(text):
    cases = (("X1", "02-x86-schedule"), ("X2", "03-x86-stack"),
             ("A1", "05-arm64-schedule"), ("A2", "06-arm64-stack"))
    for label, file in cases:
        data = readlog(9, file + ".txt")
        prev, next_pid = match(r"SWITCH prev=(\d+)\(.+?\) state=1 next=(\d+)\(", data)
        waiting, = match(r"waits for child pid=(\d+)", data)
        row = match(r"^\| " + label + r" \| (\d+) → (\d+) \| (\d+) \|", text)
        require((prev, next_pid, waiting) == row, f"{label} 的切换对象与等待对象对不上")
        reg = "RSP" if label.startswith("X") else "SP"
        old, target = match(fr"STACK old {reg}=(\w+) next saved {reg}=(\w+)", data)
        new, saved = match(fr"STACK new {reg}=(\w+) prev saved {reg}=(\w+)", data)
        require(new == target and int(old, 16) - int(saved, 16) == (48 if reg == "RSP" else 0),
                f"{label} 的保存或加载关系不成立")
        if label.endswith("2"):
            require(match(fr"^{label}  old=(\w+)  saved=(\w+)  new=next=(\w+)", text)
                    == (old, saved, new), f"{label} 的栈值不符")
    return "已核对四场切换、等待对象以及双架构栈值"


CASES = {"v1": rotation, "v2": boot, "v3": syscall,
         "v4": return_path, "v5": exec_and_stack, "v6": elf_entry, "v7": switch_claims}


def verify(path):
    path = Path(path).resolve()
    text = path.read_text(encoding="utf-8")
    require(text.strip(), "文档为空")
    count = local_assets(path, text)
    fn = CASES.get(path.parent.name) if path.parent.parent == ROOT / "output" and path.name == "generated.md" else None
    result = fn(text) if fn else "未登记数值规则，需按原件复核"
    return f"{path.parent.name}/{path.name}  本地引用 {count}  {result}"


if __name__ == "__main__":
    paths = sys.argv[1:] or sorted((ROOT / "output").glob("v*/generated.md"))
    if not paths:
        sys.exit("没有找到生成稿")
    failed = False
    for target in paths:
        try:
            print(verify(target))
        except (ValueError, OSError) as err:
            print(f"FAIL {target}  {err}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))
