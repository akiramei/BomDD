"""ECO-129 piece 9 (order 9.48) — thirteen findings of the reading of 9.47 (groups A, B, C), route by route.

usage: v3_kit.py <BomDD root> <scratch dir>

Scaffolds a scratch product with bomdd-init into the scratch folder (which must not exist yet and must be outside
the repository). For each finding it does two things, and both must hold:

  route  walks the route in the scratch product with the tool of the kit and a stand-in worker (a few lines of
         Python), and reads the exit code and the words the tool gives. This half reads the tool: it holds before
         the text is corrected too.
  text   reads, in the step or item of the kit that sends a session down that route, whether the text names what
         the route gave. This half is the one the correction turns.

No Codex and no sandbox is started: a call of `designate`, `request` or `run` that does not name `--place here` is
not started by this script at all (it is counted as a failure of the script, exit 2). Nothing is committed in the
scratch product.

F1   after LIMIT: no further start, no further instruction without the user's words, no certificate
F2   a session that writes the deliverable itself and calls `request`: certified, and how `count` shows it
F3   a deliverable changed after its certificate: `verify`, and where the user is shown it before the golden
F4   R4: who decides a repair after a certificate or a LIMIT                          (text only)
F5   the completion check holds no value the requester added on its own               (text only)
F6   the requester's time before the designation: `count` begins at the designation
F7   a red acceptance command the user does not name: declared as not decided         (text only)
F8   a second start after NOT YET: another last-message file, the failing output in the brief
F9   exit 2 after the worker was started (the worker changed the block)
F10  a test the check runs that is not a named check file can be weakened; a named one cannot
F12  `designate` takes a check that fails for any reason
F13  the place is written per line of the ledger; the text says to name it at `run` too
F19  a copy that no longer heads the ledger: which commands stop; a refusal that leaves a line
COPY the repository's copy of /factory-delegate differs from the kit's by its header and `{{METHOD}}/` only
TOOL the tool is the blob it was (948ff24)

exit 0  all hold
exit 1  one of them does not hold — each is named, with its half
exit 2  cannot measure

Prints file names inside the product, line numbers, arm names and exit codes only. The raw outputs stay in the
scratch folder.

What this does not show: that a session follows the text; the default place (`codex sandbox`), which is never
started here; `COMMAND_ESCAPES_PLACE`, which `here` never gives; `WORKER_NOT_STARTED`; the `--commit` forms of
`count` on a ledger's copy (nothing is committed here).
"""
import difflib
import re
import subprocess
import sys
from pathlib import Path

NAME = "Scratch129"
HEADING = "## 責任者と完了条件 — "
TOOL_IN_KIT = "bomdd-kit/method/tools/work-certificate.py"
TOOL_BLOB = "948ff24"
RULES = "bomdd/change-management.md"
FIX = ".claude/skills/eco-fix/SKILL.md"
ACCEPT = ".claude/skills/eco-accept/SKILL.md"
DELEGATE = ".claude/skills/factory-delegate/SKILL.md"
RUN_KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace")
NEEDS_PLACE = ("designate", "request", "run")

BUILD = "import sys\nsys.exit(0)\n"
CHECK = ('import sys\n'
         'ok = open("{d}/out.txt", encoding="utf-8").read().strip() == "done"\n'
         'print("CHECK-OK" if ok else "CHECK-FAILED {d}/out.txt is not done")\n'
         'sys.exit(0 if ok else 1)\n')
WORKER = ('import sys\n'
          'last, iid, mode, target = sys.argv[1:5]\n'
          'brief = sys.stdin.buffer.read().decode("utf-8", "replace")\n'
          'def w(p, t):\n'
          '    open(p, "w", encoding="utf-8", newline="\\n").write(t)\n'
          'if mode == "good":\n'
          '    w(target, "done\\n")\n'
          'elif mode == "bad":\n'
          '    w(target, "wrong\\n")\n'
          'elif mode == "aware":\n'
          '    w(target, "done\\n" if "FAILED-OUTPUT" in brief else "wrong\\n")\n'
          'elif mode == "edit-block":\n'
          '    w(target, "done\\n")\n'
          '    s = open(sys.argv[5], encoding="utf-8").read()\n'
          '    w(sys.argv[5], s.replace("報告 3 回", "報告 9 回"))\n'
          'elif mode == "weaken":\n'
          '    w(target, "import sys\\nsys.exit(0)\\n")\n'
          'w(last, "built.\\nREQUEST " + iid + "\\n")\n')

BAD, SAID, GUARDED = [], [], []


def say(line: str) -> None:
    print(line, flush=True)
    SAID.append(line)


def hold(arm: str, ok: bool, what: str) -> bool:
    say(f"{'HOLDS' if ok else 'DOES NOT HOLD'} {arm} — {what}")
    if not ok:
        BAD.append(arm)
    return ok


def py() -> str:
    return f'"{sys.executable}"' if " " in sys.executable else sys.executable


class Got:
    def __init__(self, code, out):
        self.code, self.out = code, out

    def has(self, *words) -> bool:
        return all(w in self.out for w in words)


class Product:
    def __init__(self, root: Path, scratch: Path):
        self.root, self.scratch, self.at = root, scratch, scratch / NAME
        self.tool_path = self.at / TOOL_IN_KIT
        self.calls = 0

    def tool(self, *args: str) -> Got:
        """One call of the kit's tool, from the product's root. A call that would start something in a place other
        than `here` is not started."""
        words = list(args)
        head = words[:words.index("--")] if "--" in words else words
        if head[0] in NEEDS_PLACE and not any(a == "--place" and b == "here" for a, b in zip(head, head[1:])):
            GUARDED.append(" ".join(head[:3]))
            return Got(None, "")
        self.calls += 1
        p = subprocess.run([sys.executable, str(self.tool_path), *words], cwd=str(self.at), **RUN_KW)
        (self.scratch / f"call-{self.calls:02d}-{head[0]}.txt").write_text(
            " ".join(head[:3]) + f"\nexit {p.returncode}\n" + p.stdout + "\n--- stderr ---\n" + p.stderr,
            encoding="utf-8", newline="\n")
        return Got(p.returncode, p.stdout)

    def write(self, rel: str, text: str) -> None:
        f = self.at / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8", newline="\n")

    def read(self, rel: str) -> str:
        return (self.at / rel).read_text(encoding="utf-8")

    def block(self, eco: str, n: int, d: str, reason="first", quote="", limit="報告 3 回, 30 分",
              check="check.py", files=None) -> str:
        return "\n".join([f"{HEADING}{eco}/{n}", f"- 発行の理由: {reason}", f"- 理由の引用: {quote}".rstrip(),
                          "- 作業者: EQ-W", "- 責任者: tool", f"- 成果物: {d}/out.txt",
                          f"- ビルド: `{py()} {d}/build.py`", f"- 完了の確認: `{py()} {d}/{check}`",
                          f"- 完了の確認のファイル: {files or d + '/check.py'}", f"- 作業の上限: {limit}"]) + "\n"

    def setup(self, d: str, eco: str, **kw) -> str:
        """A folder with a deliverable that is not done, a build that passes, a check that fails; the order."""
        self.write(f"{d}/out.txt", "todo\n")
        self.write(f"{d}/build.py", BUILD)
        self.write(f"{d}/check.py", CHECK.format(d=d))
        self.write(f"{d}/order.md", "# order\n\n" + self.block(eco, 1, d, **kw))
        return f"{d}/order.md"

    def brief(self, d: str, name: str, designated: Got, more: str = "") -> Path:
        lines = designated.out.split("--- 作業者に渡す行 ---", 1)[-1].split("--- 依頼者から", 1)[0].strip()
        f = self.scratch / f"{d}-{name}.md"
        f.write_text(f"# task\n\nwrite {d}/out.txt\n\n{lines}\n{more}", encoding="utf-8", newline="\n")
        return f

    def run(self, order: str, iid: str, brief: Path, last: str, mode: str, target: str, *more: str) -> Got:
        lastf = self.scratch / last
        return self.tool("run", order, iid, "--brief", str(brief), "--last-message", str(lastf), "--place", "here",
                         "--", sys.executable, str(self.scratch / "worker.py"), str(lastf), iid, mode, target, *more)


def runs_of(count: Got) -> int:
    return len(re.findall(r"(?m)^  run \d", count.out))


def asks_of(count: Got) -> int:
    return len(re.findall(r"(?m)^  依頼 ", count.out))


class Text:
    """A part of one of the kit's files in the product, as one string (line breaks and indents taken out)."""

    def __init__(self, product: Path):
        self.lines = {f: (product / f).read_text(encoding="utf-8").split("\n") for f in (RULES, FIX, ACCEPT, DELEGATE)}

    def part(self, f: str, opens: str, closes: str, within: range = None):
        """(joined text, 1-based line where it opens) — ("", None) when the part is not there."""
        lines = self.lines[f]
        rng = within if within is not None else range(len(lines))
        start = next((i for i in rng if re.search(opens, lines[i])), None)
        if start is None:
            return "", None, range(0)
        end = next((i for i in range(start + 1, rng.stop) if re.search(closes, lines[i])), rng.stop)
        return "".join(ln.strip() for ln in lines[start:end]), start + 1, range(start, end)


def reads(arm: str, checks: list) -> bool:
    """checks: (file, where it is, line it opens at, joined text, [phrases that must be there], [phrases that must not])."""
    ok, notes = True, []
    for f, where, at, text, must, must_not in checks:
        missing = [m for m in must if m not in text]
        left = [m for m in must_not if m in text]
        ok = ok and at is not None and not missing and not left
        notes.append(f"{where} ({f}:{at if at is not None else 'not there'}): "
                     + (f"{len(must) - len(missing)} of {len(must)} phrases there" if must else "")
                     + (f"; missing: {' / '.join(missing)}" if missing else "")
                     + (f"; still there: {' / '.join(left)}" if left else ""))
    return hold(f"{arm} text", ok, "; ".join(notes))


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    root, scratch = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if scratch.exists() or root == scratch or root in scratch.parents:
        say("CANNOT MEASURE the scratch folder is there already, or is inside the repository")
        return 2
    scratch.mkdir(parents=True)
    P = Product(root, scratch)
    p = subprocess.run([sys.executable, str(root / "method" / "tools" / "bomdd-init.py"), NAME, "--dir", str(scratch),
                        "--no-gui", "--no-qualify"], **RUN_KW)
    (scratch / "init-output.txt").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8", newline="\n")
    missing = [f for f in (TOOL_IN_KIT, RULES, FIX, ACCEPT, DELEGATE) if not (P.at / f).is_file()]
    if p.returncode != 0 or missing:
        say(f"CANNOT MEASURE bomdd-init — exit {p.returncode}; missing: {', '.join(missing) or 'none'}")
        return 2
    (scratch / "worker.py").write_text(WORKER, encoding="utf-8", newline="\n")
    T = Text(P.at)

    # the parts of the text the arms read
    r4, r4_at, _ = T.part(RULES, r"^- \*\*R4 ", r"^- \*\*R\d+ |^## ")
    _, _, r9_rng = T.part(RULES, r"^- \*\*R9 ", r"^- \*\*R\d+ |^## ")
    item = r"^\s+- \*\*"
    r9_des, r9_des_at, _ = T.part(RULES, r"^\s+- \*\*指定\*\*", item, r9_rng)
    r9_lim, r9_lim_at, _ = T.part(RULES, r"^\s+- \*\*上限\*\*", item, r9_rng)
    r9_aft, r9_aft_at, _ = T.part(RULES, r"^\s+- \*\*証明書の後\*\*", item, r9_rng)
    r9_rge, r9_rge_at, _ = T.part(RULES, r"^\s+- \*\*範囲と限界", item, r9_rng)
    s4, s4_at, _ = T.part(RULES, r"^## 4\.", r"^## ")
    f15, f15_at, _ = T.part(FIX, r"^1\.5\. ", r"^2\. ")
    f2, f2_at, _ = T.part(FIX, r"^2\. \*\*是正の裁定", r"^3\. ")
    f37, f37_at, _ = T.part(FIX, r"^3\.7\. ", r"^4\. ")
    fstop, fstop_at, _ = T.part(FIX, r"^## 停止点", r"^## ")
    acc_at0 = next((i for i, ln in enumerate(T.lines[ACCEPT]) if re.search(r"work-certificate\.py count .*--commit", ln)), None)
    if acc_at0 is None:
        acc, acc_at = "", None
    else:
        opens = max(i for i in range(acc_at0 + 1) if T.lines[ACCEPT][i].startswith("- "))
        closes = next((i for i in range(opens + 1, len(T.lines[ACCEPT])) if not T.lines[ACCEPT][i].startswith("  ")),
                      len(T.lines[ACCEPT]))
        acc, acc_at = "".join(ln.strip() for ln in T.lines[ACCEPT][opens:closes]), opens + 1
    dlg, dlg_at, _ = T.part(DELEGATE, r"^- \*\*R9 の指定がある製造", r"^- \*\*|^### ")

    # ---- F1: after LIMIT ----
    o = P.setup("r1", "ECO-021", limit="報告 1 回, 30 分")
    d = P.tool("designate", o, "ECO-021/1", "--place", "here")
    b = P.brief("r1", "brief", d)
    a1 = P.run(o, "ECO-021/1", b, "r1-last1.txt", "bad", "r1/out.txt")
    a2 = P.run(o, "ECO-021/1", b, "r1-last2.txt", "good", "r1/out.txt")
    still = P.read("r1/out.txt").strip() == "wrong"
    c = P.tool("count", "ECO-021")
    v = P.tool("verify", "ECO-021")
    P.write(o, P.read(o) + "\n" + P.block("ECO-021", 2, "r1"))
    n1 = P.tool("designate", o, "ECO-021/2", "--place", "here")
    P.write(o, P.read(o).split(HEADING + "ECO-021/2")[0] + P.block("ECO-021", 2, "r1", reason="choice"))
    n2 = P.tool("designate", o, "ECO-021/2", "--place", "here")
    P.write(o, P.read(o).split(HEADING + "ECO-021/2")[0] + P.block("ECO-021", 2, "r1", reason="choice", quote="「続ける」"))
    n3 = P.tool("designate", o, "ECO-021/2", "--place", "here")
    hold("F1 route", d.code == 0 and a1.code == 3 and a1.has("LIMIT ECO-021/1") and a2.code == 3 and a2.has("LIMIT")
         and still and runs_of(c) == 1 and v.code == 1 and v.has("NO CERTIFICATE")
         and n1.code == 2 and n1.has("FIRST_AGAIN") and n2.code == 2 and n2.has("NO_QUOTATION")
         and n3.code == 0 and n3.has("DESIGNATED ECO-021/2"),
         f"a limit of one request: run exit {a1.code}{' LIMIT' if a1.has('LIMIT') else ''}; run again exit {a2.code}, "
         f"the worker {'not started' if still else 'STARTED'}, {runs_of(c)} run line(s) in count; verify exit {v.code}"
         f"{' NO CERTIFICATE' if v.has('NO CERTIFICATE') else ''}; the next instruction: first exit {n1.code}"
         f"{' FIRST_AGAIN' if n1.has('FIRST_AGAIN') else ''}, choice with no words exit {n2.code}"
         f"{' NO_QUOTATION' if n2.has('NO_QUOTATION') else ''}, choice with the words exit {n3.code}")
    reads("F1", [
        (FIX, "step 2", f2_at, f2, ["`LIMIT` は、手順 3.7 の報告", "自分で直さず"], []),
        (FIX, "step 3.7", f37_at, f37, ["`LIMIT` で閉じた指示"], []),
        (RULES, "R9 上限", r9_lim_at, r9_lim, ["R9 の報告", "`choice`", "`FIRST_AGAIN`", "`NO_QUOTATION`", "`NO CERTIFICATE`"], []),
    ])

    # ---- F2: the session writes the deliverable itself and calls request; F3: a change after the certificate ----
    o = P.setup("r2", "ECO-022")
    d = P.tool("designate", o, "ECO-022/1", "--place", "here")
    P.write("r2/out.txt", "done\n")
    q = P.tool("request", o, "ECO-022/1", "--place", "here")
    c = P.tool("count", "ECO-022")
    hold("F2 route", d.code == 0 and q.code == 0 and q.has("CERTIFIED ECO-022/1") and c.code == 0 and c.has("by direct")
         and runs_of(c) == 0 and not c.has("NOT ASKED") and not c.has("NO LEDGER"),
         f"no worker started; the deliverable written by the script; request exit {q.code}"
         f"{' CERTIFIED' if q.has('CERTIFIED') else ''}; count exit {c.code}: `by direct` "
         f"{'there' if c.has('by direct') else 'not there'}, {runs_of(c)} run line(s), NOT ASKED "
         f"{'there' if c.has('NOT ASKED') else 'not there'}, NO LEDGER {'there' if c.has('NO LEDGER') else 'not there'}")
    reads("F2", [
        (RULES, "R9 範囲と限界", r9_rge_at, r9_rge, ["`request` を自分で呼ぶ", "`by direct`", "`run` の行が無い"], []),
        (ACCEPT, "the item that runs count", acc_at, acc, ["`by direct`", "`run` の行が無い"], []),
    ])
    P.write("r2/out.txt", "changed\n")
    v = P.tool("verify", "ECO-022")
    hold("F3 route", v.code == 1 and v.has("CHANGED AFTER CERTIFICATE r2/out.txt"),
         f"the deliverable changed after its certificate: verify exit {v.code}"
         f"{' CHANGED AFTER CERTIFICATE' if v.has('CHANGED AFTER CERTIFICATE') else ''}")
    reads("F3", [
        (FIX, "the golden stop", fstop_at, fstop, ["`CHANGED AFTER CERTIFICATE`", "`NO CERTIFICATE`", "R9 を使っていない"], []),
        (FIX, "step 1.5", f15_at, f15, ["「R9 を使っていない」とその理由"], []),
    ])

    # ---- F4, F5, F7: text only ----
    reads("F4", [(RULES, "R4", r4_at, r4, ["R9 の証明書か `LIMIT` の後は、何を直すかを AI が決めない", "R9 の報告に出す場合"], [])])
    reads("F5", [
        (RULES, "R9 指定", r9_des_at, r9_des, ["依頼者が自分で足した値"], []),
        (FIX, "step 1.5", f15_at, f15, ["依頼者が自分で足した値"], []),
    ])
    reads("F7", [(RULES, "R9 証明書の後", r9_aft_at, r9_aft, ["名指されなかった受入コマンドの赤", "この規則は決めていない"], [])])

    # ---- F8: a second start after NOT YET; F13 and F6 read the same ledger ----
    o = P.setup("r4", "ECO-023")
    d = P.tool("designate", o, "ECO-023/1", "--place", "here")
    b1 = P.brief("r4", "brief1", d)
    a1 = P.run(o, "ECO-023/1", b1, "r4-last1.txt", "aware", "r4/out.txt")
    a2 = P.run(o, "ECO-023/1", b1, "r4-last1.txt", "aware", "r4/out.txt")
    tail = "\n".join(a1.out.strip().split("\n")[-3:])
    b2 = P.brief("r4", "brief2", d, more="\nFAILED-OUTPUT of the last answer:\n" + tail + "\n")
    a3 = P.run(o, "ECO-023/1", b2, "r4-last2.txt", "aware", "r4/out.txt")
    c = P.tool("count", "ECO-023")
    hold("F8 route", d.code == 0 and a1.code == 1 and a1.has("NOT YET ECO-023/1", "CHECK-FAILED") and a2.code == 2
         and a2.has("LAST_MESSAGE_EXISTS") and a3.code == 0 and a3.has("CERTIFIED ECO-023/1") and runs_of(c) == 2
         and c.has("NOT YET by run", "CERTIFIED by run"),
         f"run exit {a1.code}{' NOT YET' if a1.has('NOT YET') else ''}; run with the same last-message file exit {a2.code}"
         f"{' LAST_MESSAGE_EXISTS' if a2.has('LAST_MESSAGE_EXISTS') else ''}; run with another file and the failing "
         f"output in the brief exit {a3.code}{' CERTIFIED' if a3.has('CERTIFIED') else ''}; {runs_of(c)} run lines in count")
    reads("F8", [
        (FIX, "step 2", f2_at, f2, ["落ちた出力をブリーフに足し", "`LAST_MESSAGE_EXISTS`", "分数は最初の `run` から数え続け"], []),
        (DELEGATE, "工程 2, the R9 item", dlg_at, dlg, ["落ちた出力をブリーフに足し", "`LAST_MESSAGE_EXISTS`"], []),
    ])
    places = re.findall(r"場所 (\S+)", c.out)
    hold("F13 route", len(places) == 5 and set(places) == {"here"},
         f"count writes the place on each line of the ledger it prints: {len(places)} lines (1 designation, 2 runs, "
         f"2 requests), {'all' if set(places) == {'here'} else 'NOT all'} `here`")
    reads("F13", [
        (FIX, "step 1.5", f15_at, f15, ["`run` にも同じ", "`COMMAND_ESCAPES_PLACE`"], []),
        (DELEGATE, "工程 2, the R9 item", dlg_at, dlg, ["この `run` にも同じ"], []),
    ])
    hold("F6 route", c.has("指定から最初の依頼まで:") and not re.search(r"指定の前|指定まで", c.out),
         "count gives the time from the designation to the first request, and no time before the designation")
    reads("F6", [(RULES, "R9 範囲と限界", r9_rge_at, r9_rge, ["指定の前の依頼者の時間", "測ってもいない"], [])])

    # ---- F9: exit 2 after the worker was started ----
    o = P.setup("r5", "ECO-024")
    d = P.tool("designate", o, "ECO-024/1", "--place", "here")
    a = P.run(o, "ECO-024/1", P.brief("r5", "brief", d), "r5-last.txt", "edit-block", "r5/out.txt", str(P.at / o))
    c = P.tool("count", "ECO-024")
    wrote = P.read("r5/out.txt").strip() == "done"
    hold("F9 route", d.code == 0 and a.code == 2 and a.has("[refused]", "BLOCK_CHANGED") and wrote and runs_of(c) == 1
         and asks_of(c) == 0,
         f"a worker that changes the block: run exit {a.code}{' BLOCK_CHANGED' if a.has('BLOCK_CHANGED') else ''}; the "
         f"worker {'was started (it wrote the deliverable)' if wrote else 'did NOT write'}; count: {runs_of(c)} run "
         f"line(s), {asks_of(c)} request(s)")
    reads("F9", [(DELEGATE, "工程 2, the R9 item", dlg_at, dlg, ["`BLOCK_CHANGED`", "`WORKER_NOT_STARTED`"],
                  ["拒否(exit 2・作業者は起動していない)"])])

    # ---- F10: a test the check runs, not named / named as a check file ----
    got = {}
    for d_, eco, files in (("r7", "ECO-026", "r7/probe.py"), ("r8", "ECO-027", f"r8/test_out.py")):
        o = P.setup(d_, eco, check="test_out.py", files=files)
        P.write(f"{d_}/test_out.py", CHECK.format(d=d_))
        P.write(f"{d_}/probe.py", BUILD)
        d = P.tool("designate", o, f"{eco}/1", "--place", "here")
        a = P.run(o, f"{eco}/1", P.brief(d_, "brief", d), f"{d_}-last.txt", "weaken", f"{d_}/test_out.py")
        got[d_] = (d.code, a.code, a.has("CERTIFIED " + eco), a.has("check altered"), P.read(f"{d_}/out.txt").strip())
    hold("F10 route", got["r7"] == (0, 0, True, False, "todo") and got["r8"][:2] == (0, 1) and got["r8"][3]
         and not got["r8"][2],
         f"the worker weakens the test and leaves the deliverable: the test not named as a check file — run exit "
         f"{got['r7'][1]}{' CERTIFIED' if got['r7'][2] else ''}; named — run exit {got['r8'][1]}"
         f"{' check altered' if got['r8'][3] else ''}")
    reads("F10", [
        (RULES, "R9 範囲と限界", r9_rge_at, r9_rge, ["作業者が弱めることができ", "`CERTIFIED`"], []),
        (FIX, "step 1.5", f15_at, f15, ["全部「完了の確認のファイル」に挙げる"], []),
    ])

    # ---- F12: a check that fails for another reason ----
    o = P.setup("r6", "ECO-025", check="no-such-file.py")
    d = P.tool("designate", o, "ECO-025/1", "--place", "here")
    hold("F12 route", d.code == 0 and d.has("DESIGNATED ECO-025/1") and not (P.at / "r6/no-such-file.py").exists(),
         f"a check whose file does not exist (a typing error): designate exit {d.code}"
         f"{' DESIGNATED' if d.has('DESIGNATED') else ''}")
    reads("F12", [(FIX, "step 1.5", f15_at, f15, ["確認が落ちた理由を読まない", "打ち間違えたコマンド"], [])])

    # ---- F19: the copy and the ledger ----
    o = P.setup("r9", "ECO-028")
    d = P.tool("designate", o, "ECO-028/1", "--place", "here")
    e = P.tool("export", "ECO-028")
    copy = P.at / "bomdd/certs/ECO-028.jsonl"
    if copy.is_file():
        copy.write_bytes(copy.read_bytes() + b'{"event": "by hand"}\n')
    v, c, vc = P.tool("verify", "ECO-028"), P.tool("count", "ECO-028"), P.tool("verify", "ECO-028", "--commit", "HEAD")
    o2 = P.setup("r10", "ECO-029")
    d2 = P.tool("designate", o2, "ECO-029/1", "--place", "here")
    e2 = P.tool("export", "ECO-029")
    common = subprocess.run(["git", "-C", str(P.at), "rev-parse", "--git-common-dir"], **RUN_KW).stdout.strip()
    ledger = (P.at / common / "bomdd-cert" / "ECO-029.jsonl")
    was = ledger.is_file()
    if was:
        ledger.unlink()
    P.write(o2, P.read(o2).replace("報告 3 回", "報告 9 回"))
    d3 = P.tool("designate", o2, "ECO-029/1", "--place", "here")
    line = ledger.is_file() and "started_from_copy" in ledger.read_text(encoding="utf-8")
    hold("F19 route", d.code == 0 and e.code == 0 and v.code == 2 and v.has("COPY_MISMATCH") and c.code == 0
         and c.has("COUNT ECO-028") and vc.code == 1 and vc.has("NO LEDGER") and d2.code == 0 and e2.code == 0 and was
         and d3.code == 2 and d3.has("[refused]") and line,
         f"a copy changed by hand: verify exit {v.code}{' COPY_MISMATCH' if v.has('COPY_MISMATCH') else ''}, count exit "
         f"{c.code}, verify --commit exit {vc.code}; a tree with the copy and no ledger: a refused designate (exit "
         f"{d3.code}) {'leaves' if line else 'does NOT leave'} a started_from_copy line")
    reads("F19", [
        (RULES, "section 4", s4_at, s4, ["`COPY_MISMATCH`", "`count` と `--commit` の形は止まらない"], ["道具のどのコマンドも exit 2 で止まる"]),
        (FIX, "step 1.5", f15_at, f15, ["`started_from_copy`"], ["なら何も記録されていない"]),
    ])

    # ---- COPY, TOOL ----
    kit = [ln.replace("{{METHOD}}/", "") for ln in (root / "method/templates/product-profile/skills/factory-delegate.md")
           .read_text(encoding="utf-8").split("\n")]
    rep = (root / ".claude/skills/factory-delegate/SKILL.md").read_text(encoding="utf-8").split("\n")
    diff = [ln for ln in difflib.unified_diff(kit, rep, lineterm="", n=0) if ln[:1] in "+-" and ln[:3] not in ("+++", "---")]
    minus, plus = [ln for ln in diff if ln[0] == "-"], [ln for ln in diff if ln[0] == "+"]
    hold("COPY", len(minus) == 1 and minus[0].startswith("-正典:") and len(plus) == 5 and all(ln.startswith("+> ") for ln in plus),
         f"the repository's copy of /factory-delegate against the kit's, `{{{{METHOD}}}}/` taken out: {len(minus)} line(s) "
         f"only in the kit's, {len(plus)} only in the copy (the header: 1 and 5)")
    blob = subprocess.run(["git", "-C", str(root), "hash-object", "method/tools/work-certificate.py"], **RUN_KW).stdout.strip()
    same = P.tool_path.read_bytes() == (root / "method/tools/work-certificate.py").read_bytes()
    hold("TOOL", blob.startswith(TOOL_BLOB) and same,
         f"the tool is blob {blob[:7]} (expected {TOOL_BLOB}); the product's copy is {'the same bytes' if same else 'NOT the same'}")

    if GUARDED:
        say(f"CANNOT MEASURE {len(GUARDED)} call(s) did not name `--place here` and were not started: {'; '.join(GUARDED)}")
        return 2
    arms = sorted(set(BAD))
    say("v3_kit: " + ("DOES NOT HOLD — " + ", ".join(arms) if arms else "all hold (13 findings, COPY, TOOL)"))
    (scratch / "v3-kit-output.txt").write_bytes(("\n".join(SAID) + "\n").encode("utf-8"))
    return 1 if arms else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"v3_kit: CANNOT MEASURE — the script itself failed ({e.__class__.__name__}: {str(e)[:160]})")
        sys.exit(2)
