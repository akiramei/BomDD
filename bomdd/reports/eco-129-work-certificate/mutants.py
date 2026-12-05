"""ECO-129 piece 5 (order 9.38) — does the selftest of work-certificate.py turn red when the tool is broken in one place?

usage: mutants.py <BomDD root> <scratch dir>

Writes the unchanged tool and nine copies with one line changed each into the scratch folder (outside the
repository), and runs each copy's --selftest, one at a time. The copies, the table and the judgment are those fixed
in the order, 9.38, before this file was written.

A copy is RED when its selftest exits 1, prints the `selftest FAIL(` line, and that line names at least one of the
arms listed for the copy. Other arms that turn red are printed and are not part of the judgment.

exit 0  every copy is RED and the unchanged tool passes
exit 1  a copy stayed green, or turned red only at arms other than its own — a finding: nothing is to be changed
        to make it red (9.38)
exit 2  cannot measure — a line not found exactly once, a copy that does not compile, the unchanged tool red, a
        timeout, an output that is neither a pass nor a `selftest FAIL(` line

What is printed holds labels, exit codes and arm names only; the same lines are written to
<scratch dir>/mutants-output.txt. The raw output of each run stays in the scratch folder: the FAIL text can hold
paths of the machine. The red arms are read from the whole FAIL text, which can run over several lines (9.40);
mutants_check.py compares what was printed with the raw outputs of the same run.
"""
import py_compile
import re
import subprocess
import sys
from pathlib import Path

TIMEOUT = 420          # seconds for one selftest (about 66 here)
WINDOWS_ONLY = {"M6"}  # the line M6 changes is in the Windows branch

# (label, what the copy does, the text found exactly once in the tool, its replacement, arms of which one must be red)
MUT = [
    ("M1", "request: the check's exit code is not read",
     '        if code != 0:\n            return not_yet(f"完了の確認が落ちた',
     '        if False:\n            return not_yet(f"完了の確認が落ちた',
     ("B1",)),
    ("M2", "request: the return of ALREADY CERTIFIED is taken out",
     '    if closed == "CERTIFIED":\n        return answer("ALREADY CERTIFIED"',
     '    if False:\n        return answer("ALREADY CERTIFIED"',
     ("R3", "RN8")),
    ("M3", "designate: FIRST_AGAIN is taken out",
     '    if n > 1 and b["reason"] == "first":',
     '    if False:',
     ("D10",)),
    ("M4", "the place: the probe's answer is not read",
     '    if code == PROBE_REFUSED and PROBE_MARK in output and not wrote:\n        return prefix',
     '    if True:\n        return prefix',
     ("PL1", "PL2", "PL4", "RN7")),
    ("M5", "the place: COMMAND_ESCAPES_PLACE is taken out",
     '        if hit:\n            raise Refusal(f"COMMAND_ESCAPES_PLACE',
     '        if False:\n            raise Refusal(f"COMMAND_ESCAPES_PLACE',
     ("PL7", "PL9", "RN19")),
    ("M6", "run (Windows): what the worker left is ended only when the minutes ran out",
     '            finally:\n                _job_end(job)\n            proc.wait()',
     '            finally:\n                _job_end(job) if timed else None\n            proc.wait()',
     ("RN18",)),
    ("M7", "run: the request line is taken wherever it stands in the last message",
     '    return bool(lines) and lines[-1] == want and lines.count(want) == 1, hashlib.sha256(raw).hexdigest()',
     '    return any(want in ln for ln in lines), hashlib.sha256(raw).hexdigest()',
     ("RN14", "RN15", "RN16")),
    ("M8", "verify: the NO LEDGER return is taken out",
     '    if not lines:   # 「どの path も一致」は',
     '    if False:   # 「どの path も一致」は',
     ("VF4", "VF8")),
    ("M9", "request: the return of LIMIT for a closed instruction is taken out",
     '    if closed == "LIMIT":\n        return answer("LIMIT", 3, "上限に達した指示は',
     '    if False:\n        return answer("LIMIT", 3, "上限に達した指示は',
     ("R5", "RN9")),
]
ARM = re.compile(r"(?:^|/ |: )([A-Z]{1,2}\d{1,2}) known-(?:bad|good)")


def selftest(folder: Path, text: str):
    """Write text as the tool in folder and run its selftest. (exit code or None, the FAIL line or None, passed)."""
    folder.mkdir(parents=True, exist_ok=True)
    tool = folder / "work-certificate.py"
    tool.write_text(text, encoding="utf-8", newline="\n")
    try:
        py_compile.compile(str(tool), cfile=str(folder / "compiled.pyc"), doraise=True)
    except py_compile.PyCompileError:
        return "does not compile", None, False
    try:
        p = subprocess.run([sys.executable, str(tool), "--selftest"], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return "timeout", None, False
    (folder / "selftest-output.txt").write_text((p.stdout or "") + "\n--- stderr ---\n" + (p.stderr or ""),
                                                encoding="utf-8", newline="\n")
    lines = (p.stdout or "").splitlines()
    at = next((i for i, ln in enumerate(lines) if ln.startswith("selftest FAIL(")), None)
    # the FAIL text runs to the end of the output: an arm's entry can hold an output of several lines (9.39, 9.40)
    fail = "\n".join(lines[at:]) if at is not None else None
    passed = p.returncode == 0 and any(ln.startswith("selftest PASS(") for ln in lines)
    return p.returncode, fail, passed


def red_arms(fail: str) -> list:
    """The arms named in a FAIL text, each once, in the order they appear."""
    return list(dict.fromkeys(ARM.findall(fail)))


PRINTED = []


def say(line: str) -> None:
    print(line, flush=True)
    PRINTED.append(line)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    root, scratch = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if root == scratch or root in scratch.parents:
        say("CANNOT MEASURE the scratch folder is inside the repository")
        return 2
    src = (root / "method" / "tools" / "work-certificate.py").read_text(encoding="utf-8")
    green, unmeasured = [], []
    scratch.mkdir(parents=True, exist_ok=True)

    code, fail, passed = selftest(scratch / "control", src)
    if passed:
        say(f"GREEN control (the unchanged tool) — exit {code}")
    else:
        say(f"CANNOT MEASURE control (the unchanged tool) — {code}"
              + (f", red arms: {', '.join(red_arms(fail))}" if fail else ""))
        unmeasured.append("control")

    for label, what, old, new, arms in MUT:
        if label in WINDOWS_ONLY and sys.platform != "win32":
            say(f"SKIPPED {label} {what} — the changed line is in the Windows branch")
            continue
        if src.count(old) != 1 or old == new:
            say(f"CANNOT MEASURE {label} {what} — the line is found {src.count(old)} times")
            unmeasured.append(label)
            continue
        code, fail, passed = selftest(scratch / label, src.replace(old, new))
        if passed:
            say(f"GREEN {label} {what} — exit {code}: the selftest did not notice")
            green.append(label)
        elif code == 1 and fail:
            red = red_arms(fail)
            own = [a for a in arms if a in red]
            other = [a for a in red if a not in arms]
            line = (f"{label} {what} — exit 1, its arms red: {', '.join(own) or 'none'}"
                    f"(of {', '.join(arms)}); other arms red: {', '.join(other) or 'none'}")
            if own:
                say("RED " + line)
            else:
                say("RED ELSEWHERE " + line)
                green.append(label)
        else:
            say(f"CANNOT MEASURE {label} {what} — {code}, no `selftest FAIL(` line")
            unmeasured.append(label)

    if unmeasured:
        say("mutants: CANNOT MEASURE " + ", ".join(unmeasured) + (f"; not red at its own arm: {', '.join(green)}" if green else ""))
        code = 2
    elif green:
        say("mutants: FINDING — not red at its own arm: " + ", ".join(green))
        code = 1
    else:
        say("mutants: every copy turns the selftest red at an arm named for it; the unchanged tool passes")
        code = 0
    # what was printed, written by the script itself (UTF-8, LF): labels, exit codes and arm names only
    (scratch / "mutants-output.txt").write_bytes(("\n".join(PRINTED) + "\n").encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")   # a console code page that cannot print a dash is not a result
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as a finding
        say(f"mutants: CANNOT MEASURE — the script itself failed ({e.__class__.__name__})")
        sys.exit(2)
