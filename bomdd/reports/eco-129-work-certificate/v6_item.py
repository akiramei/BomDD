"""ECO-129 piece 12 — the completion check of V6's tracked item in method/improvements.md.

    python bomdd/reports/eco-129-work-certificate/v6_item.py <BomDD root>

It reads; it writes nothing. It runs `git show`, `git hash-object` and `method/tools/worklist.py`.
The item's text is not in this file: the arms read the item that is at the end of improvements.md.
Exit 0 = every arm holds; 1 = an arm does not hold; 2 = the check could not read what it needs.
"""
import re
import subprocess
import sys
from pathlib import Path

BASE = "aa8d47de2f7f2be4cf741e8c18712df9f73046df"   # a commit, not a branch's name
TOOL_BLOB = "948ff24"
ITEM_ID = "EXP-20261204-07"
REL = "method/improvements.md"
TOOL = "method/tools/work-certificate.py"
# worklist.py on the tree of BASE (seen before the item was written)
BEFORE = {"native_open": 85, "native_watch": 203, "migrated_open": 33, "migrated_watch": 28}
PRODUCTS = ("ViewTube", "MoviePad", "ViewPrism", "TimetableAdv", "ViewGrid", "ViewSpec", "qc-test")


def say(text):
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("git " + " ".join(args) + ": " + r.stderr.decode("utf-8", "replace").strip())
    return r.stdout


def main():
    root = Path(sys.argv[1]).resolve()
    now = (root / REL).read_bytes()
    base = git(root, "show", f"{BASE}:{REL}")
    tool = (root / TOOL).read_bytes()
    tool_blob = git(root, "hash-object", TOOL).decode().strip()
    tool_text = tool.decode("utf-8")
    m = re.search(r"(?ms)^def cmd_count\(.*?(?=^def |^# ---- )", tool_text)
    if not m:
        raise RuntimeError("cmd_count is not found in the tool")
    count_src = m.group(0)

    results = []

    def arm(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    # T1 — nothing of improvements.md is taken out or changed: the file of BASE, and after it the addition
    tail = now[len(base):] if now.startswith(base) else b""
    arm("T1", now.startswith(base) and len(tail) > 0 and b"\r" not in now,
        f"starts with the file of {BASE[:7]}: {now.startswith(base)}; added bytes: {len(tail)}; CR: {now.count(bytes([13]))}")
    item = tail.decode("utf-8")
    lines = [x for x in item.split("\n") if x]

    # T2 — the addition is one item of the tracked-item form
    head = lines[0] if lines else ""
    rest = lines[1:]
    one_item = (head.startswith(f"- [open] {ITEM_ID} — ")
                and all(x.startswith("  ") for x in rest)
                and sum(1 for x in rest if x.startswith("  - Machine face: ")) == 1
                and sum(1 for x in rest if x == "  source: BomDD ECO-129") == 1
                and sum(1 for x in rest if x.startswith("  evidence: ")) == 1
                and item.endswith("\n") and not item.endswith("\n\n")
                and len(re.findall(r"(?:EXP|OBS)-\d{6,8}-\d\d", head.split(" — ")[0])) == 1)
    arm("T2", one_item, f"lines added: {len(lines)}")

    # T3 — what V6 fixed, and no more of a product: the first three ECOs under R9; the output of count; no product
    arm("T3", ("R9" in head and "3 件" in head and "`work-certificate.py count`" in head
               and "製品は決めていない" in head and not any(p in item for p in PRODUCTS)),
        "names of products in the item: " + (", ".join(p for p in PRODUCTS if p in item) or "none"))

    # T4 — every name the item quotes is in the tool's count (blob fixed), or is a path that exists
    def known(tok):
        if tok == "work-certificate.py count":
            return (root / TOOL).is_file()
        if tok == "count --commit":
            return '"--commit"' in tool_text
        if (root / tok).exists():
            return True
        return tok in count_src
    ticks = re.findall(r"`([^`]+)`", item)
    quoted = re.findall(r"「([^」]+)」", item)
    unknown = [t for t in ticks if not known(t)] + [q for q in quoted if q not in count_src]
    arm("T4", tool_blob.startswith(TOOL_BLOB) and ticks and not unknown,
        f"tool blob {tool_blob[:7]}; names read: {len(ticks) + len(quoted)}; not found: {unknown or 'none'}")

    # T5 — worklist.py reads it as one more open item and warns of nothing
    r = subprocess.run([sys.executable, str(root / "method/tools/worklist.py")], capture_output=True, cwd=str(root))
    out = r.stdout.decode("utf-8", "replace")
    nums = re.search(r"native[^:]*: open (\d+) / watch (\d+) ・ migrated[^:]*: open (\d+) / watch (\d+)", out)
    got = tuple(int(x) for x in nums.groups()) if nums else None
    want = (BEFORE["native_open"] + 1, BEFORE["native_watch"], BEFORE["migrated_open"], BEFORE["migrated_watch"])
    row = [x for x in out.split("\n") if x.startswith(ITEM_ID)]
    row_open = len(row) == 1 and re.match(rf"{ITEM_ID}\s+open\s+native\s", row[0]) is not None
    warn = re.search(r"(?m)^validation_warnings: (\d+)", out)
    arm("T5", r.returncode == 0 and got == want and row_open and warn is not None and warn.group(1) == "0",
        f"worklist exit {r.returncode}; open/watch {got} (wanted {want}); row of the item open: {row_open}; "
        f"validation_warnings: {warn.group(1) if warn else 'not read'}")

    bad = [n for n, ok, _ in results if not ok]
    for n, ok, detail in results:
        say(f"{n} {'holds' if ok else 'DOES NOT HOLD'} - {detail}")
    say("v6_item: HOLDS" if not bad else "v6_item: DOES NOT HOLD - " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # the check could not read what it needs
        say(f"v6_item: could not measure - {type(e).__name__}: {e}")
        sys.exit(2)
