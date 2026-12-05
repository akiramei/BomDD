"""ECO-129 piece 11 (order 9.52) — the one sentence in the playbook, §8.5, as the user saw it.

usage: v5_playbook.py <BomDD root>

Reads; writes nothing. The tool is called with `--help` only.

The sentence is not held in this script. It is read from the order, section 9.52 — the lines quoted there with `> `,
recorded with the user's answer before the playbook was touched — and compared with the playbook.

P1  §8.5 of the playbook has exactly one item that names `BomDD ECO-129`, and it is marked `candidate`
P2  that item says what was shown and nothing more: with the bold marks, the mark `(candidate・BomDD ECO-129)` and
    all white space taken out, it is the recorded sentence followed by the recorded line 強制, character for character
P3  what the line 強制 names is there: the tool, its `count`, `verify` and `request`, the mark `direct` it writes on
    a request, and C20c in self-conformance.py          (holds before the weaving: it reads the tool)
P4  nothing else in the playbook differs from commit 3f8faf9: the file with that item's lines taken out is that
    commit's file, byte for byte                        (holds before the weaving)
P5  the playbook has no CR; the tool is blob 948ff24    (holds before the weaving)

exit 0  all hold
exit 1  one of them does not hold — each is named
exit 2  cannot measure (no section 9.52, or no sentence quoted in it)

What this does not show: that the sentence is right, that anyone follows it, or that it has an effect — it is a
candidate whose own line says nothing stops it.
"""
import re
import subprocess
import sys
from pathlib import Path

PLAYBOOK = "method/bomdd-playbook-v1.md"
ORDER = "bomdd/60-change-order-eco-129.md"
TOOL = "method/tools/work-certificate.py"
BASE = "3f8faf9"
TOOL_BLOB = "948ff24"
MARK = "(candidate・BomDD ECO-129)"
RUN_KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace")
BAD = []


def hold(arm: str, ok: bool, what: str) -> bool:
    print(f"{'HOLDS' if ok else 'DOES NOT HOLD'} {arm} — {what}", flush=True)
    if not ok:
        BAD.append(arm)
    return ok


def bare(text: str) -> str:
    return re.sub(r"\s+", "", text.replace("**", ""))


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    order = (root / ORDER).read_text(encoding="utf-8").split("\n")
    at = next((i for i, ln in enumerate(order) if ln.startswith("### 9.52 ")), None)
    end = None if at is None else next((i for i in range(at + 1, len(order)) if order[i].startswith("### ")), len(order))
    shown = [] if at is None else [ln.strip()[2:].strip() for ln in order[at:end] if ln.strip().startswith("> ")]
    if len(shown) != 2 or not shown[1].startswith("強制:"):
        print(f"CANNOT MEASURE the order's section 9.52 does not quote the sentence and its line 強制 ({len(shown)} quoted lines)")
        return 2
    raw = (root / PLAYBOOK).read_bytes()
    lines = raw.decode("utf-8").split("\n")
    s = next((i for i, ln in enumerate(lines) if ln.startswith("### 8.5 ")), None)
    e = None if s is None else next((i for i in range(s + 1, len(lines)) if re.match(r"##+ ", lines[i])), len(lines))
    if s is None:
        print("CANNOT MEASURE the playbook has no section 8.5")
        return 2
    items = []
    for i in range(s, e):
        if lines[i].startswith("- "):
            j = i + 1
            while j < e and lines[j].startswith("  "):
                j += 1
            items.append((i, j))
    mine = [(i, j) for i, j in items if any("BomDD ECO-129" in ln for ln in lines[i:j])]
    cand = len(mine) == 1 and MARK in "".join(lines[mine[0][0]:mine[0][1]])
    hold("P1", cand, f"§8.5 opens at {PLAYBOOK}:{s + 1} with {len(items)} items; {len(mine)} name(s) BomDD ECO-129"
         + (f" ({PLAYBOOK}:{mine[0][0] + 1}-{mine[0][1]}), marked candidate: {'yes' if cand else 'no'}" if len(mine) == 1 else ""))
    if len(mine) != 1:
        hold("P2", False, "not read: there is not exactly one such item")
        rest = raw
    else:
        i, j = mine[0]
        got = bare("\n".join(lines[i:j])[2:]).replace(bare(MARK), "", 1)
        want = bare(shown[0] + shown[1])
        same = got == want
        k = next((n for n, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        hold("P2", same, f"the item, bare, is {len(got)} characters; the recorded sentence and its line 強制, bare, are "
             f"{len(want)}; " + ("the same, character for character" if same else f"they part at character {k + 1}"))
        rest = ("\n".join(lines[:i] + lines[j:])).encode("utf-8")
    names = re.findall(r"`([^`]+)`", shown[1])
    tool = (root / TOOL)
    src = tool.read_text(encoding="utf-8") if tool.is_file() else ""
    h = subprocess.run([sys.executable, str(tool), "--help"], **RUN_KW).stdout if tool.is_file() else ""
    m = re.search(r"\{([a-z,]+)\}", h)
    cmds = set(m.group(1).split(",")) if m else set()
    conf = (root / "method/tools/self-conformance.py").read_text(encoding="utf-8")
    missing = [n for n in ("work-certificate.py", "count", "verify", "request", "by direct") if n not in names]
    has_cmds = {"count", "verify", "request"} <= cmds
    direct = 'by: str = "direct"' in src
    there = tool.is_file() and has_cmds and direct and "C20c" in conf and "C20c" in shown[1]
    hold("P3", there and not missing, f"the line 強制 names {len(set(names))} things in backticks; the tool "
         f"{'is there' if tool.is_file() else 'is NOT there'}; its --help has count, verify, request: "
         f"{'yes' if has_cmds else 'no'}; a direct request is marked `direct` in its source: "
         f"{'yes' if direct else 'no'}; C20c in self-conformance.py: {'yes' if 'C20c' in conf else 'no'}"
         + (f"; expected names not in the line: {', '.join(missing)}" if missing else ""))
    base = subprocess.run(["git", "-C", str(root), "show", f"{BASE}:{PLAYBOOK}"], capture_output=True)
    hold("P4", base.returncode == 0 and base.stdout == rest,
         f"the playbook {'with that item taken out' if len(mine) == 1 else 'as it is'} against commit {BASE}: "
         + ("the same bytes" if base.returncode == 0 and base.stdout == rest else "NOT the same"
            if base.returncode == 0 else "the commit cannot be read"))
    blob = subprocess.run(["git", "-C", str(root), "hash-object", TOOL], **RUN_KW).stdout.strip()
    no_cr = b"\r" not in raw
    hold("P5", no_cr and blob.startswith(TOOL_BLOB),
         f"CR in the playbook: {'none' if no_cr else 'THERE'}; the tool is blob {blob[:7]} (expected {TOOL_BLOB})")
    arms = sorted(set(BAD))
    print("v5_playbook: " + ("DOES NOT HOLD — " + ", ".join(arms) if arms else "P1-P5 hold"))
    return 1 if arms else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"v5_playbook: CANNOT MEASURE — the script itself failed ({e.__class__.__name__}: {str(e)[:160]})")
        sys.exit(2)
