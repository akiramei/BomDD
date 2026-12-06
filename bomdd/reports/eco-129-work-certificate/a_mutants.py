"""ECO-129 piece 14 (order 9.59) - does the selftest turn red when one of the four corrections is taken out again?

usage: a_mutants.py <BomDD root> <scratch dir> [--out <file>]

Writes the unchanged tool and copies with one place changed each into the scratch folder (outside the repository)
and runs each copy's --selftest, one at a time, with mutants.py's runner and judgment (9.38): a copy is RED when
its selftest exits 1, prints the `selftest FAIL(` text, and that text names at least one of the arms listed for the
copy. What each copy breaks was fixed in 9.59 before the tool was changed; the changed text was written with the
code.

On Windows: the nine copies of 9.38 (M1-M9) once more, then A1-A8 and A10. On Linux: A1-A7, A9, A10 (A8's line is
in the Windows branch, A9's in the Linux branch; the nine of 9.38 are not run on Linux in this piece).

The first line printed is the tool's blob id, computed here (no git is run). The lines hold labels, exit codes
and arm names only; they are written to <scratch dir>/a-mutants-output.txt and, with --out, to that file. The raw
output of each run stays in the scratch folder.

exit 0  every copy is RED at an arm named for it and the unchanged tool passes
exit 1  a copy stayed green, or turned red only at other arms
exit 2  cannot measure (a text not found exactly once, a copy that does not compile, the unchanged tool red, a
        timeout)
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mutants   # noqa: E402 - the runner, the judgment and the nine copies of piece 5

mutants.TIMEOUT = 900   # the copies without a bound wait for the stand-ins' own ends

WINDOWS_ONLY, LINUX_ONLY = {"M6", "A8"}, {"A9"}

# (label, what the copy does, the text found exactly once in the tool, its replacement, arms of which one must be red)
NEW = [
    ("A1", "build, check and probe get no bound",
     '            code, timed = _start_and_wait(full, root, None, Path(tmp), seconds)',
     '            code, timed = _start_and_wait(full, root, None, Path(tmp), 10 ** 6)',
     ("TL1", "TL2", "TL4", "TL5")),
    ("A2", "request: a check ended at the minutes is read as a failed check",
     '        if timed:\n            return over(f"完了の確認 `{c}`", output, before)',
     '        if False:\n            return over(f"完了の確認 `{c}`", output, before)',
     ("TL1",)),
    ("A3", "request: a build ended at the minutes is read as a failed build",
     '    if timed:\n        return over("ビルド", output, before)',
     '    if False:\n        return over("ビルド", output, before)',
     ("TL2",)),
    ("A4", "designate: a run ended at the bound is read as a failed run",
     '        if timed:\n            raise Refusal(f"NOT_FINISHED_BEFORE_WORK',
     '        if False:\n            raise Refusal(f"NOT_FINISHED_BEFORE_WORK',
     ("TL4",)),
    ("A5", "the lock of one call at a time is not taken",
     '    if key in _HELD:\n        yield\n        return',
     '    if True:\n        yield\n        return',
     ("BZ1", "BZ2", "BZ3")),
    ("A6", "designate: an open instruction of another ECO is not refused",
     '    if still:\n        raise Refusal(f"OTHER_ECO_OPEN',
     '    if False:\n        raise Refusal(f"OTHER_ECO_OPEN',
     ("OE3",)),
    ("A7", "designate: `first` after another ECO is not refused",
     '    if elsewhere and b["reason"] == "first":',
     '    if False:',
     ("OE1", "OE5", "OE7")),
    ("A8", "run (Windows): the job does not end its processes when its handle closes",
     '    ext.Basic.LimitFlags = 0x00002000',
     '    ext.Basic.LimitFlags = 0x00000000',
     ("KT1",)),
    ("A9", "run (Linux): the watcher is not told the group",
     '                _watch_tell(watch, str(proc.pid).encode())',
     '                pass',
     ("KT1",)),
    ("A10", "designate: the other ECOs' copies in the work tree are not read",
     '    for folder in (root / "bomdd" / "certs", common / "bomdd-cert"):',
     '    for folder in (common / "bomdd-cert",):',
     ("OE5",)),
]


def main() -> int:
    args = sys.argv[1:]
    out = None
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        return 2
    root, scratch = Path(args[0]).resolve(), Path(args[1]).resolve()
    say = mutants.say
    if root == scratch or root in scratch.parents:
        say("CANNOT MEASURE the scratch folder is inside the repository")
        return 2
    raw = (root / "method" / "tools" / "work-certificate.py").read_bytes()
    src = raw.decode("utf-8")
    say("tool blob " + hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest())
    windows = sys.platform == "win32"
    table = (list(mutants.MUT) if windows else []) + NEW
    green, unmeasured = [], []
    scratch.mkdir(parents=True, exist_ok=True)

    code, fail, passed = mutants.selftest(scratch / "control", src)
    if passed:
        say(f"GREEN control (the unchanged tool) - exit {code}")
    else:
        say(f"CANNOT MEASURE control (the unchanged tool) - {code}"
            + (f", red arms: {', '.join(mutants.red_arms(fail))}" if fail else ""))
        unmeasured.append("control")

    for label, what, old, new, arms in table:
        if (label in WINDOWS_ONLY and not windows) or (label in LINUX_ONLY and windows):
            say(f"SKIPPED {label} {what} - the changed line is in the other system's branch")
            continue
        if src.count(old) != 1 or old == new:
            say(f"CANNOT MEASURE {label} {what} - the text is found {src.count(old)} times")
            unmeasured.append(label)
            continue
        code, fail, passed = mutants.selftest(scratch / label, src.replace(old, new))
        if passed:
            say(f"GREEN {label} {what} - exit {code}: the selftest did not notice")
            green.append(label)
        elif code == 1 and fail:
            red = mutants.red_arms(fail)
            own = [a for a in arms if a in red]
            other = [a for a in red if a not in arms]
            line = (f"{label} {what} - exit 1, its arms red: {', '.join(own) or 'none'}"
                    f" (of {', '.join(arms)}); other arms red: {', '.join(other) or 'none'}")
            if own:
                say("RED " + line)
            else:
                say("RED ELSEWHERE " + line)
                green.append(label)
        else:
            say(f"CANNOT MEASURE {label} {what} - {code}, no `selftest FAIL(` text")
            unmeasured.append(label)

    if unmeasured:
        say("mutants: CANNOT MEASURE " + ", ".join(unmeasured) + (f"; not red at its own arm: {', '.join(green)}" if green else ""))
        code = 2
    elif green:
        say("mutants: FINDING - not red at its own arm: " + ", ".join(green))
        code = 1
    else:
        say("mutants: every copy turns the selftest red at an arm named for it; the unchanged tool passes")
        code = 0
    text = ("\n".join(mutants.PRINTED) + "\n").encode("utf-8")
    (scratch / "a-mutants-output.txt").write_bytes(text)
    if out:
        out.write_bytes(text)
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - a traceback's exit 1 would read as a finding
        mutants.say(f"mutants: CANNOT MEASURE - the script itself failed ({e.__class__.__name__})")
        sys.exit(2)
