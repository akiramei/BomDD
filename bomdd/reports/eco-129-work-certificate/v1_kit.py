"""ECO-129 piece 7 (order 9.42) — is the kit's text in a product, is its block taken by the tool, do its names fit the tool?

usage: v1_kit.py <BomDD root> <scratch dir>

Scaffolds a scratch product with bomdd-init into the scratch folder (which must not exist yet and must be outside
the repository) and reads the product. No Codex and no sandbox is started: every call of the tool names
`--place here`. The arms K1-K6 are those fixed in the order, 9.42, before the text was written.

exit 0  K1-K6 all hold
exit 1  one of them does not hold — each is named
exit 2  cannot measure (the scratch folder is there already, bomdd-init cannot be started, …)

Prints file names inside the product, line numbers, arm names and exit codes only. The raw outputs stay in the
scratch folder.

What this does not show: that the text is right. It shows that the text is there, that the block it teaches is
taken by `designate`, and that the commands and options it names exist.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME = "Scratch129"
IID = "ECO-012/1"
HEADING = "## 責任者と完了条件 — "
TOOL_IN_KIT = "bomdd-kit/method/tools/work-certificate.py"
RULES = "bomdd/change-management.md"
SKILL = ".claude/skills/{}/SKILL.md"
RUN_KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace")

# K2: (what, file, a regular expression that one line must match, the part of the file it is looked for in)
# The part: "R4", "R8", "R9" = from the line that opens that rule to the line before the next rule or the next
# `## ` heading; "S4" = section 4; "" = the whole file. A rule that names itself is not read as another rule naming it.
TEXT = [
    ("R9, the rule", RULES, r"^- \*\*R9 ", ""),
    ("P1 the block's heading, in R9", RULES, r"責任者と完了条件", "R9"),
    ("P2 the tool is named, in R9", RULES, r"work-certificate\.py", "R9"),
    ("P3 the worker's lines (REQUEST), in R9", RULES, r"REQUEST ", "R9"),
    ("P4 the limit (LIMIT), in R9", RULES, r"LIMIT", "R9"),
    ("P5 after a certificate (choice), in R9", RULES, r"`choice`", "R9"),
    ("R8 names R9", RULES, r"R9", "R8"),
    ("R4 names R9", RULES, r"R9", "R4"),
    ("the ledger's copy, in section 4", RULES, r"bomdd/certs/", "S4"),
    ("/eco-fix: designate", SKILL.format("eco-fix"), r"work-certificate\.py designate", ""),
    ("/eco-fix: export", SKILL.format("eco-fix"), r"work-certificate\.py export", ""),
    ("/eco-fix: verify", SKILL.format("eco-fix"), r"work-certificate\.py verify", ""),
    ("/factory-delegate: run", SKILL.format("factory-delegate"), r"work-certificate\.py run", ""),
    ("/factory-delegate: REQUEST", SKILL.format("factory-delegate"), r"REQUEST ", ""),
    ("/eco-accept: verify --commit", SKILL.format("eco-accept"), r"work-certificate\.py verify .*--commit", ""),
    ("/eco-accept: count", SKILL.format("eco-accept"), r"work-certificate\.py count", ""),
    ("/eco-turn: R1〜R9", SKILL.format("eco-turn"), r"R1〜R9", ""),
]
FILES = [RULES] + [SKILL.format(s) for s in ("eco-fix", "factory-delegate", "eco-accept", "eco-turn")]

CHECK = 'import sys\nsys.exit(0 if open("out.txt", encoding="utf-8").read().strip() == "done" else 1)\n'
BUILD = "import sys\nsys.exit(0)\n"
WORKER = ('import sys\n'
          'open("out.txt", "w", encoding="utf-8", newline="\\n").write("done\\n")\n'
          'open(sys.argv[1], "w", encoding="utf-8", newline="\\n").write("built.\\nREQUEST ' + IID + '\\n")\n')

BAD, SAID = [], []


def say(line: str) -> None:
    print(line, flush=True)
    SAID.append(line)


def hold(arm: str, ok: bool, what: str) -> bool:
    say(f"{'HOLDS' if ok else 'DOES NOT HOLD'} {arm} — {what}")
    if not ok:
        BAD.append(arm)
    return ok


def part_of(lines: list, name: str) -> range:
    """The line numbers (0-based) of a part of the rule file; empty when the part is not there."""
    if not name:
        return range(len(lines))
    opens = r"^## 4\." if name == "S4" else r"^- \*\*" + name + " "
    closes = r"^## " if name == "S4" else r"^- \*\*R\d+ |^## "
    start = next((i for i, ln in enumerate(lines) if re.search(opens, ln)), None)
    if start is None:
        return range(0)
    end = next((i for i in range(start + 1, len(lines)) if re.search(closes, lines[i])), len(lines))
    return range(start, end)


def py() -> str:
    return f'"{sys.executable}"' if " " in sys.executable else sys.executable


def tool(product: Path, tool_path: Path, *args: str, log: Path):
    p = subprocess.run([sys.executable, str(tool_path), *args], cwd=str(product), **RUN_KW)
    log.write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8", newline="\n")
    return p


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

    # K1 — bomdd-init scaffolds a product that holds the tool, the rule file and the four skills
    p = subprocess.run([sys.executable, str(root / "method" / "tools" / "bomdd-init.py"), NAME, "--dir", str(scratch),
                        "--no-gui", "--no-qualify"], **RUN_KW)
    (scratch / "init-output.txt").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8", newline="\n")
    if p.returncode != 0 or not (product / ".git").exists():
        say(f"CANNOT MEASURE bomdd-init — exit {p.returncode}, or the product is not a repository")
        return 2
    missing = [f for f in [TOOL_IN_KIT] + FILES if not (product / f).is_file()]
    hold("K1", not missing, "the product holds the tool, the rule file and the four skills"
         + (f"; missing: {', '.join(missing)}" if missing else ""))
    text = {f: (product / f).read_text(encoding="utf-8").split("\n") for f in FILES if (product / f).is_file()}

    # K2 — the text, by file and line
    for what, f, pat, where in TEXT:
        lines = text.get(f, [])
        at = [i + 1 for i in part_of(lines, where) if re.search(pat, lines[i])]
        hold("K2", bool(at), f"{what}: {f}" + (f":{at[0]}" if at else " — no such line"))

    # K3 — no placeholder is left
    left = [f"{f}:{i + 1}" for f in FILES for i, ln in enumerate(text.get(f, [])) if "{{" in ln]
    hold("K3", not left, "no {{…}} is left in the five files" + (f"; left at {', '.join(left[:5])}" if left else ""))

    # K4 — every subcommand and option written beside the tool's name is in the tool's --help
    tool_path = product / TOOL_IN_KIT
    known_cmds, known_opts = set(), {"--selftest", "--place-check"}
    if tool_path.is_file():
        h = subprocess.run([sys.executable, str(tool_path), "--help"], **RUN_KW).stdout
        m = re.search(r"\{([a-z,]+)\}", h)
        known_cmds = set(m.group(1).split(",")) if m else set()
        for c in sorted(known_cmds):
            known_opts |= set(re.findall(r"(--[a-z][a-z-]*)", subprocess.run([sys.executable, str(tool_path), c, "--help"], **RUN_KW).stdout))
        known_opts.discard("--help")
    used_cmds, used_opts, where = set(), set(), {}
    for f in FILES:
        for i, ln in enumerate(text.get(f, [])):
            for part in re.findall(r"work-certificate\.py((?: +[^\s`]+)*)", ln):
                words = part.split()
                if words and re.fullmatch(r"[a-z]+", words[0]):
                    used_cmds.add(words[0])
                    where.setdefault(words[0], f"{f}:{i + 1}")
                for w in words:
                    if w == "--":
                        break
                    if re.fullmatch(r"--[a-z][a-z-]*", w):
                        used_opts.add(w)
                        where.setdefault(w, f"{f}:{i + 1}")
    unknown = sorted((used_cmds - known_cmds) | (used_opts - known_opts))
    hold("K4", bool(known_cmds) and bool(used_cmds) and not unknown,
         f"the text names {len(used_cmds)} subcommands and {len(used_opts)} options of the tool; not in its --help: "
         + (", ".join(f"{u}({where[u]})" for u in unknown) or "none")
         + ("" if used_cmds else " — the text names no subcommand"))

    # K5 — the block as /eco-fix shows it is taken by designate
    fix = text.get(SKILL.format("eco-fix"), [])
    start = next((i for i, ln in enumerate(fix) if ln.strip().startswith(HEADING)), None)
    designated = False
    if start is None:
        hold("K5", False, "/eco-fix shows no block (no line that starts with the block's heading)")
    else:
        indent = len(fix[start]) - len(fix[start].lstrip())
        shown = [fix[start][indent:]]
        for ln in fix[start + 1:]:
            if not ln[indent:].startswith("- "):
                break
            shown.append(ln[indent:])
        values = {"発行の理由": "first", "理由の引用": "", "作業者": "EQ-W", "責任者": "tool", "成果物": "out.txt",
                  "ビルド": f"`{py()} build.py`", "完了の確認": f"`{py()} check.py`", "完了の確認のファイル": "check.py",
                  "作業の上限": "報告 3 回, 30 分"}
        # the heading and the keys are taken as the text writes them; the id is the one form the text teaches
        head = re.sub(r"NNN|<NNN>", "012", shown[0])
        head = re.sub(r"<n>", "1", head)
        block, unknown_keys = [head], []
        for ln in shown[1:]:
            key = ln[2:].partition(":")[0]
            if key not in values:
                unknown_keys.append(key)
            block.append(f"- {key}: {values.get(key, '')}".rstrip())
        (product / "order.md").write_text("# order\n\n" + "\n".join(block) + "\n", encoding="utf-8", newline="\n")
        (product / "check.py").write_text(CHECK, encoding="utf-8", newline="\n")
        (product / "build.py").write_text(BUILD, encoding="utf-8", newline="\n")
        (product / "out.txt").write_text("todo\n", encoding="utf-8", newline="\n")
        p = tool(product, tool_path, "designate", "order.md", IID, "--place", "here", log=scratch / "designate-output.txt")
        lines = p.stdout.split("--- 作業者に渡す行 ---", 1)[-1].split("--- 依頼者から", 1)[0].strip().split("\n")
        lines = [ln for ln in lines if ln.strip()]
        designated = (p.returncode == 0 and len(lines) == 3 and any(f"REQUEST {IID}" in ln for ln in lines)
                      and any("build.py" in ln for ln in lines))
        hold("K5", designated and not unknown_keys and head == HEADING + IID,
             f"the block as /eco-fix shows it ({len(shown) - 1} lines, heading `{shown[0]}`), filled: designate exit "
             f"{p.returncode}, {len(lines)} lines for the worker"
             + (f"; keys the script does not know: {', '.join(unknown_keys)}" if unknown_keys else "")
             + ("" if head == HEADING + IID else f"; the id as taught does not become {IID}"))
        (scratch / "brief.md").write_text("# task\n\nwrite out.txt\n\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    # K6 — with bomdd-kit/ moved out of the product, the tool started from there runs a stand-in worker and certifies
    if not designated:
        hold("K6", False, "not run: nothing is designated (K5)")
    else:
        (scratch / "worker.py").write_text(WORKER, encoding="utf-8", newline="\n")
        away, kit = scratch / "moved-away", product / "bomdd-kit"
        away.mkdir()
        shutil.move(str(kit), str(away / "bomdd-kit"))
        try:
            gone = not tool_path.exists()
            p = tool(product, away / TOOL_IN_KIT, "run", "order.md", IID, "--brief", str(scratch / "brief.md"),
                     "--last-message", str(scratch / "last.txt"), "--place", "here", "--", sys.executable,
                     str(scratch / "worker.py"), str(scratch / "last.txt"), log=scratch / "run-output.txt")
        finally:
            shutil.move(str(away / "bomdd-kit"), str(kit))
        v = tool(product, tool_path, "verify", "ECO-012", log=scratch / "verify-output.txt")
        hold("K6", gone and p.returncode == 0 and "CERTIFIED" in p.stdout and v.returncode == 0
             and "CERTIFIED MATCH" in v.stdout and tool_path.is_file(),
             f"the kit moved away ({'gone from the product' if gone else 'still there'}): run exit {p.returncode}"
             f"{' CERTIFIED' if 'CERTIFIED' in p.stdout else ''}; moved back: verify exit {v.returncode}")

    arms = sorted(set(BAD))
    say("v1_kit: " + ("DOES NOT HOLD — " + ", ".join(arms) if arms else "K1-K6 hold"))
    (scratch / "v1-kit-output.txt").write_bytes(("\n".join(SAID) + "\n").encode("utf-8"))
    return 1 if arms else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"v1_kit: CANNOT MEASURE — the script itself failed ({e.__class__.__name__}: {str(e)[:120]})")
        sys.exit(2)
