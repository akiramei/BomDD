"""ECO-129 piece 6 (order 9.40) — does what mutants.py printed agree with the raw outputs of the same run?

usage: mutants_check.py <scratch dir> [<printed file>]

<scratch dir> is the folder mutants.py wrote into: control/ and M1/ … M9/, each with selftest-output.txt, and
mutants-output.txt (what mutants.py printed; another file can be named instead).

The raw outputs are read another way than mutants.py reads them: every `<id> known-` anywhere in the output, the id
bounded on its left (so that G1 is not found inside RG1).

exit 0  the control's raw output holds the PASS line with 90 arms (74 and 16); for every copy that was run the arms
        printed and the arms in its raw output are the same set; RN7 is among M4's own red arms and RN9 among M9's
exit 1  something of the above does not hold — each is named
exit 2  cannot read (a file is missing, a printed line is not understood)

Prints labels and arm names only.
"""
import re
import sys
from pathlib import Path

PASS_LINE = "selftest PASS(90 腕: known-bad 74・known-good 16"
RAW_ARM = re.compile(r"(?<![A-Za-z0-9])([A-Z]{1,2}\d{1,2}) known-(?:bad|good)")
PRINTED = re.compile(r"^(RED|RED ELSEWHERE) (M\d) .* its arms red: (.*?)\(of (.*?)\); other arms red: (.*)$")
MUST = {"M4": "RN7", "M9": "RN9"}   # the two the user's condition names (9.40)


def names(text: str) -> list:
    return [] if text.strip() == "none" else [x.strip() for x in text.split(",")]


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    scratch = Path(sys.argv[1])
    printed = Path(sys.argv[2]) if len(sys.argv) == 3 else scratch / "mutants-output.txt"
    wrong = []

    def raw(label: str) -> str:
        return (scratch / label / "selftest-output.txt").read_text(encoding="utf-8").split("\n--- stderr ---\n")[0]

    lines = printed.read_text(encoding="utf-8").splitlines()
    if not any(ln.startswith("GREEN control ") for ln in lines):
        wrong.append("control: not printed as GREEN")
    if PASS_LINE not in raw("control"):
        wrong.append("control: its raw output does not hold the PASS line with 90 arms (74 and 16)")

    seen = []
    for ln in lines:
        if ln.startswith(("GREEN control", "SKIPPED ", "mutants:")):
            continue
        m = PRINTED.match(ln)
        if not m:
            print(f"CANNOT READ a printed line: {ln[:60]}")
            return 2
        label, own, other = m.group(2), names(m.group(3)), names(m.group(5))
        seen.append(label)
        said, there = set(own) | set(other), set(RAW_ARM.findall(raw(label)))
        if said == there:
            print(f"SAME {label} — {len(there)} arms printed and in the raw output")
        else:
            print(f"DIFFERENT {label} — only in the raw output: {', '.join(sorted(there - said)) or 'none'}; "
                  f"only printed: {', '.join(sorted(said - there)) or 'none'}")
            wrong.append(f"{label}: printed and raw differ")
        if label in MUST:
            if MUST[label] in own:
                print(f"NAMED {label} — {MUST[label]} is among its own red arms")
            else:
                print(f"MISSING {label} — {MUST[label]} is not among its own red arms")
                wrong.append(f"{label}: {MUST[label]} not red")
    for label in MUST:
        if label not in seen:
            wrong.append(f"{label}: no printed line")
    if wrong:
        print("mutants_check: DOES NOT HOLD — " + "; ".join(wrong))
        return 1
    print(f"mutants_check: what was printed agrees with the raw outputs ({len(seen)} copies); RN7 is red under M4 and RN9 under M9")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"mutants_check: CANNOT READ ({e.__class__.__name__})")
        sys.exit(2)
