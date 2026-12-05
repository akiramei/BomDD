"""ECO-129 piece 8 (order 9.44) — the three corrections of the kit's text the user named: a, b, c.

usage: v2_kit.py <BomDD root> <scratch dir>

Scaffolds a scratch product with bomdd-init into the scratch folder (which must not exist yet and must be outside
the repository) and reads the product. No Codex and no sandbox is started, nothing is committed in the product and
the tool is called only with `verify --commit` and `count --commit`, which write nothing.

A1  /eco-accept: the item that names `count … --commit` opens for every ECO whose fix commit changed the protected
    paths, with the ledger's copy or without it (its opening line holds 保護パス and 在っても無くても)
A2  /eco-accept: the two commands as that item writes them, run on a commit that has no copy, say what the item
    says — `NO LEDGER` from both, exit 1 from `verify` (holds before the correction too: it reads the tool)
B1  R9, range and limits: a line says the requester's own time after a certificate has no limit
C1  /eco-fix step 5: the line that holds `exit 1` says the output is written in the record, and no line of the step
    tells the session not to commit
C2  /eco-fix step 5 still names `work-certificate.py verify ECO-NNN` (holds before the correction too: a step that
    was deleted would pass C1's second half)

exit 0  all hold
exit 1  one of them does not hold — each is named
exit 2  cannot measure

Prints file names inside the product, line numbers, arm names and exit codes only.

What this does not show: that the text is right, or that a session follows it.
"""
import re
import subprocess
import sys
from pathlib import Path

NAME = "Scratch129"
ECO = "ECO-012"
TOOL_IN_KIT = "bomdd-kit/method/tools/work-certificate.py"
RULES = "bomdd/change-management.md"
ACCEPT = ".claude/skills/eco-accept/SKILL.md"
FIX = ".claude/skills/eco-fix/SKILL.md"
RUN_KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace")

BAD, SAID = [], []


def say(line: str) -> None:
    print(line, flush=True)
    SAID.append(line)


def hold(arm: str, ok: bool, what: str) -> bool:
    say(f"{'HOLDS' if ok else 'DOES NOT HOLD'} {arm} — {what}")
    if not ok:
        BAD.append(arm)
    return ok


def first(lines: list, pat: str, start: int = 0, stop: int = None):
    stop = len(lines) if stop is None else stop
    return next((i for i in range(start, stop) if re.search(pat, lines[i])), None)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    root, scratch = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if scratch.exists() or root == scratch or root in scratch.parents:
        say("CANNOT MEASURE the scratch folder is there already, or is inside the repository")
        return 2
    scratch.mkdir(parents=True)
    product = scratch / NAME
    p = subprocess.run([sys.executable, str(root / "method" / "tools" / "bomdd-init.py"), NAME, "--dir", str(scratch),
                        "--no-gui", "--no-qualify"], **RUN_KW)
    (scratch / "init-output.txt").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8", newline="\n")
    missing = [f for f in (TOOL_IN_KIT, RULES, ACCEPT, FIX) if not (product / f).is_file()]
    if p.returncode != 0 or missing:
        say(f"CANNOT MEASURE bomdd-init — exit {p.returncode}; missing: {', '.join(missing) or 'none'}")
        return 2
    head = subprocess.run(["git", "-C", str(product), "rev-parse", "--verify", "HEAD"], **RUN_KW)
    copy = subprocess.run(["git", "-C", str(product), "cat-file", "-e", f"HEAD:bomdd/certs/{ECO}.jsonl"], **RUN_KW)
    if head.returncode != 0 or copy.returncode == 0:
        say("CANNOT MEASURE the scratch product has no commit, or its commit holds a copy of the ledger")
        return 2
    rules = (product / RULES).read_text(encoding="utf-8").split("\n")
    accept = (product / ACCEPT).read_text(encoding="utf-8").split("\n")
    fix = (product / FIX).read_text(encoding="utf-8").split("\n")

    # A1, A2 — the item of /eco-accept that names `count … --commit`
    at = first(accept, r"work-certificate\.py count .*--commit")
    if at is None:
        hold("A1", False, f"{ACCEPT} names no `count … --commit`")
        hold("A2", False, "not run: no item to take the commands from")
    else:
        opens = max(i for i in range(at + 1) if accept[i].startswith("- "))
        closes = next((i for i in range(opens + 1, len(accept)) if not accept[i].startswith("  ")), len(accept))
        item = accept[opens:closes]
        hold("A1", bool(re.search(r"保護パス", accept[opens])) and bool(re.search(r"在っても無くても", accept[opens])),
             f"the item opens at {ACCEPT}:{opens + 1}; 保護パス {'there' if '保護パス' in accept[opens] else 'not there'}, "
             f"在っても無くても {'there' if '在っても無くても' in accept[opens] else 'not there'}")
        cmds = [c for ln in item for c in re.findall(r"`([^`]*work-certificate\.py[^`]*)`", ln)]
        got = {}
        for c in cmds:
            words = c.replace("ECO-NNN", ECO).replace("<是正の commit>", "HEAD").split()
            if words[:1] != ["python"] or len(words) < 3:
                continue
            r = subprocess.run([sys.executable] + words[1:], cwd=str(product), **RUN_KW)
            (scratch / f"accept-{words[2]}-output.txt").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr,
                                                                 encoding="utf-8", newline="\n")
            got[words[2]] = (r.returncode, f"NO LEDGER {ECO}" in r.stdout)
        says = any("NO LEDGER" in ln for ln in item)
        hold("A2", len(cmds) == 2 and got.get("count") == (0, True) and got.get("verify") == (1, True) and says,
             f"{len(cmds)} commands taken from the item and run on a commit with no copy: "
             + ", ".join(f"{k} exit {v[0]}{' NO LEDGER' if v[1] else ''}" for k, v in sorted(got.items()))
             + f"; the item {'names' if says else 'does not name'} NO LEDGER")

    # B1 — R9's range and limits
    r9 = first(rules, r"^- \*\*R9 ")
    r9_end = None if r9 is None else (first(rules, r"^- \*\*R\d+ |^## ", r9 + 1) or len(rules))
    lim = None if r9 is None else first(rules, r"^\s+- \*\*範囲と限界", r9, r9_end)
    if lim is None:
        hold("B1", False, f"{RULES}: R9 has no item 範囲と限界")
    else:
        b = first(rules, r"依頼者自身の時間.*上限が無い", lim, r9_end)
        hold("B1", b is not None, f"the item 範囲と限界 opens at {RULES}:{lim + 1}; the requester's own time after a "
             "certificate has no limit: " + (f"{RULES}:{b + 1}" if b is not None else "no such line"))

    # C1, C2 — step 5 of /eco-fix
    s5 = first(fix, r"^5\. \*\*コミット")
    s5_end = None if s5 is None else (first(fix, r"^## ", s5 + 1) or len(fix))
    if s5 is None:
        hold("C1", False, f"{FIX} has no step 5")
        hold("C2", False, f"{FIX} has no step 5")
    else:
        e1 = first(fix, r"exit 1", s5, s5_end)
        written = e1 is not None and bool(re.search(r"実施記録に書く", fix[e1]))
        stop = first(fix, r"commit せず|commit しない", s5, s5_end)
        hold("C1", written and stop is None,
             "step 5: the line that holds `exit 1` " + (f"is {FIX}:{e1 + 1}" if e1 is not None else "is not there")
             + ("" if e1 is None else (" and says 実施記録に書く" if written else " and does not say 実施記録に書く"))
             + ("; no line tells the session not to commit" if stop is None else f"; {FIX}:{stop + 1} tells the session not to commit"))
        v = first(fix, r"work-certificate\.py verify ECO-NNN", s5, s5_end)
        hold("C2", v is not None, "step 5 names `work-certificate.py verify ECO-NNN`: "
             + (f"{FIX}:{v + 1}" if v is not None else "no such line"))

    arms = sorted(set(BAD))
    say("v2_kit: " + ("DOES NOT HOLD — " + ", ".join(arms) if arms else "A1, A2, B1, C1, C2 hold"))
    (scratch / "v2-kit-output.txt").write_bytes(("\n".join(SAID) + "\n").encode("utf-8"))
    return 1 if arms else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"v2_kit: CANNOT MEASURE — the script itself failed ({e.__class__.__name__}: {str(e)[:120]})")
        sys.exit(2)
