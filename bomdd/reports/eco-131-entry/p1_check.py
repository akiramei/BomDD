"""ECO-131 piece 1 - the completion check (order section 5).

usage: p1_check.py <BomDD root>

Written, and run on the filing tree (exit 1), before the first edit of the piece. It is followed by
`self-conformance.py --quick`; the two together are one request.

F1  method/onboarding/bomdd-start.md is there: LF, at most 80 lines, a stamp line, the initialisation's command
F2  each of the five pointing texts names the file
F3  self-conformance.py holds C21, registered in main; called alone it prints one PASS line that counts 4 of 4
    planted failures
F4  bomdd-init.py holds the lines it prints before IQ/OQ (wait; if cut, qualify in the product folder, do not
    initialise again, no --no-qualify), and a scaffold made without git and without IQ/OQ prints the closing
    lines for an AI (work in the product folder; AGENTS.md; the path of /bomdd-next's SKILL.md; plm-intake)
F5  bomdd/reports/eco-131-entry/v4-output.txt is of this bomdd-init.py (blob id in its first line), and says that a
    scaffold made without IQ/OQ was qualified afterwards by the printed command: exit 0, "line ready"

Coarse, said in the order: it finds files, words and one PASS line. It cannot tell whether an AI handed the file
follows it (that is V1) or whether the texts are right.

exit 0  every line holds
exit 1  a line does not hold
exit 2  cannot measure
"""
import contextlib
import hashlib
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

START = "method/onboarding/bomdd-start.md"
POINTERS = ["README.md", "AGENTS.md", "method/onboarding/ai-onboarding-pack.md",
            "method/onboarding/working-with-ai.md", "method/onboarding/new-project-checklist.md"]
V4 = "bomdd/reports/eco-131-entry/v4-output.txt"
NOT = []


def holds(label: str, ok: bool, detail: str = "") -> None:
    print(("ok   " if ok else "NOT  ") + label + (f" - {detail}" if detail else ""))
    if not ok:
        NOT.append(label)


def blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    init = root / "method" / "tools" / "bomdd-init.py"
    conf = root / "method" / "tools" / "self-conformance.py"
    if not init.is_file() or not conf.is_file():
        print("CANNOT MEASURE - not a BomDD root")
        return 2

    # F1
    p = root / START
    raw = p.read_bytes() if p.is_file() else b""
    text = raw.decode("utf-8", errors="replace")
    lines = text.count("\n")
    holds("F1 the entry file is there, LF, at most 80 lines, with a stamp line and the initialisation's command",
          bool(raw) and b"\r" not in raw and lines <= 80
          and re.search(r"(?m)^<!-- entry-stamp: sha256:[0-9a-f]{64} -->$", text) is not None
          and "python method/tools/bomdd-init.py" in text,
          f"{'there' if raw else 'missing'}, {lines} lines")

    # F2
    missing = [n for n in POINTERS if "bomdd-start.md" not in (root / n).read_text(encoding="utf-8")]
    holds("F2 each of the five pointing texts names the file", not missing, f"not naming it: {', '.join(missing) or 'none'}")

    # F3
    src = conf.read_text(encoding="utf-8")
    there = "def c21_entry_file(" in src and '("C21", c21_entry_file)' in src
    line = ""
    if there:
        spec = importlib.util.spec_from_file_location("selfconf_p1", conf)
        mod = importlib.util.module_from_spec(spec)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            spec.loader.exec_module(mod)
            mod.c21_entry_file()
        got = [ln for ln in out.getvalue().splitlines() if ln.startswith("[C21]")]
        line = got[0] if len(got) == 1 else f"{len(got)} lines"
    holds("F3 C21 is in self-conformance.py and in main's list; alone it prints one PASS line with 4/4 planted failures",
          there and line.startswith("[C21] PASS") and "4/4" in line, line[:60] if there else "no C21")

    # F4
    isrc = init.read_text(encoding="utf-8")
    before = all(w in isrc for w in ("_notice_before_qualify", "やり直さず", "process-qualification.py --root .",
                                     "--no-qualify を付けない"))
    with tempfile.TemporaryDirectory(prefix="bomdd-p1-") as tmp:
        r = subprocess.run([sys.executable, str(init), "P1Probe", "--dir", tmp, "--no-gui", "--no-git", "--no-qualify"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    printed = r.stdout or ""
    closing = all(w in printed for w in ("この出力を読んでいる AI へ", "AGENTS.md",
                                         ".claude/skills/bomdd-next/SKILL.md", "plm-intake"))
    holds("F4 the script holds the lines printed before IQ/OQ; a scaffold without git and IQ/OQ prints the closing lines for an AI",
          before and r.returncode == 0 and closing,
          f"before-lines {'there' if before else 'missing'}, scaffold exit {r.returncode}, closing lines {'there' if closing else 'missing'}")

    # F5
    v = root / V4
    vtext = v.read_text(encoding="utf-8") if v.is_file() else ""
    first = vtext.split("\n", 1)[0]
    holds("F5 V4's output is of this bomdd-init.py: a scaffold without IQ/OQ, qualified afterwards, exit 0 and line ready",
          first == "init blob " + blob(init.read_bytes()) and "qualify_exit=0" in vtext
          and "process-qualification: PASS" in vtext and "line ready" in vtext,
          "missing" if not vtext else first[:60])

    if NOT:
        print(f"p1_check: {len(NOT)} line(s) do not hold")
        return 1
    print("p1_check: everything holds")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - a traceback's exit 1 would read as a line that does not hold
        print(f"p1_check: CANNOT MEASURE - the script itself failed ({e.__class__.__name__}: {e})")
        sys.exit(2)
