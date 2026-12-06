"""ECO-129 piece 14 (order 9.59) - the four findings the user named (G1, G3, G6, and G2 on Linux): are they still there?

usage: a_fix.py <BomDD root> [--tool <file>] [--inner]

The completion check of the piece. It was written, and run on the tool as it was (blob 948ff24), before the tool
was changed: there it exits 1.

R  Each finding is driven on the tool itself, in new repositories under the temporary folder, at the place `here`.
   Nothing of Codex is started. The fixtures end by themselves (40 s at most, 90 s for the two that wait for a bound).
     G1  a check, and a build, that do not come back, 6 s before the minutes: the answer is LIMIT (exit 3) within
         15 s and the child they left has stopped writing; a designation whose check does not come back, and one at a
         place whose probe does not come back, are refused (exit 2) within 80 s; a check that ends in time is
         certified
     G3  while one request waits in its check, a second request for the same instruction is refused with BUSY and
         one certificate is written; while one run waits for its worker, a second run is refused with BUSY and one
         worker was started; after the first call has ended, a request is answered
     G6  under another ECO id, on a deliverable ECO-1 names: `first` is refused after ECO-1's certificate, after its
         LIMIT, and where only ECO-1's copy is in the work tree (no ledger is made for ECO-1); any reason is refused
         while ECO-1's instruction is open; `choice` with a quotation after the certificate, and `first` on another
         deliverable, are designated
     G2  the tool is killed while it waits for its worker: 2 s later the worker's child has stopped writing, and a
         request after it is answered
   On Windows the same part is run once more in WSL (distribution Ubuntu), with the tool read from /mnt and the
   repositories under /tmp. WSL's git is not run inside BomDD.
S  The tool's selftest passes with 108 arms (known-bad 87, known-good 21), here and in WSL, and the source holds
   the eighteen arm names fixed in 9.59.
M  Each of the nine lines that mutants.py changes is still found exactly once in the tool.
A  a-mutants-output-windows.txt and a-mutants-output-linux.txt (what a_mutants.py printed) are of this tool's blob,
   the unchanged tool is GREEN in both, and every copy fixed for that system is RED at an arm named for it.

--tool   read this file as the tool (for the known-bad: the tool before the change)
--inner  R and S only, on this system, without WSL (what the Windows run starts in WSL)

exit 0  everything above holds
exit 1  something does not hold (each line says what)
exit 2  cannot measure (no git, no WSL, a fixture that did not get to its starting point)

What is printed is ASCII: labels, exit codes, seconds and counts. It cannot tell a careful fix from one that only
answers these cases: the selftest's arms and the copies are the other half, and both are the producer's.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

PY = sys.executable
PYQ = f'"{PY}"' if " " in PY else PY
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
TIME_FMT = "%Y-%m-%dT%H:%M:%SZ"
WANT_ARMS = (108, 87, 21)
ARMS = [("TL1", "bad"), ("TL2", "bad"), ("TL3", "good"), ("TL4", "bad"), ("TL5", "bad"),
        ("BZ1", "bad"), ("BZ2", "bad"), ("BZ3", "bad"), ("BZ4", "good"),
        ("OE1", "bad"), ("OE2", "good"), ("OE3", "bad"), ("OE4", "good"), ("OE5", "bad"), ("OE6", "bad"), ("OE7", "bad"),
        ("KT1", "bad"), ("KT2", "good")]
OLD_COPIES = {"windows": ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9"], "linux": []}
NEW_COPIES = {"windows": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A10"],
              "linux": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A9", "A10"]}
WSL = ["wsl.exe", "-d", "Ubuntu", "--cd", "/tmp", "--", "python3"]

BAD, UNMEASURED = [], []

BEAT = """import sys, time
end = time.time() + float(sys.argv[2])
while time.time() < end:
    with open(sys.argv[1], "a") as f:
        f.write("x")
    time.sleep(0.05)
"""

BUILD = """import os, subprocess, sys, time
if os.path.exists("build.flag"):       # does not come back for 25 s, with a child that writes
    subprocess.Popen([sys.executable, os.path.abspath("beat.py"), "build.log", "30"])
    time.sleep(25)
    sys.exit(9)
"""

CHECK = """import os, subprocess, sys, time
path, want = sys.argv[1], sys.argv[2]
if os.path.exists("check.flag"):       # does not come back for 25 s, with a child that writes
    subprocess.Popen([sys.executable, os.path.abspath("beat.py"), "check.log", "30"])
    time.sleep(25)
    sys.exit(9)
if os.path.exists("never.flag"):       # does not come back for 90 s
    time.sleep(90)
    sys.exit(9)
if os.path.exists("gate.flag"):        # waits to be let through (20 s at most)
    open("gate.in", "a").close()
    for _ in range(400):
        if os.path.exists("gate.go"):
            break
        time.sleep(0.05)
t = open(path, encoding="utf-8").read().strip() if os.path.exists(path) else ""
sys.exit(0 if t == want else 1)
"""

WORKER = """import os, subprocess, sys, time
mode, last, iid = sys.argv[1], sys.argv[2], sys.argv[3]
sys.stdin.buffer.read()
with open("started.log", "a") as f:
    f.write("s\\n")
if mode == "hang":                     # a child that writes, and no return for 40 s
    subprocess.Popen([sys.executable, os.path.abspath("beat.py"), "worker.log", "40"])
    time.sleep(40)
    sys.exit(9)
if mode == "gate":                     # waits to be let through (20 s at most)
    open("w.in", "a").close()
    for _ in range(400):
        if os.path.exists("w.go"):
            break
        time.sleep(0.05)
with open("out.txt", "w", encoding="utf-8", newline="\\n") as f:
    f.write("done\\n")
with open(last, "w", encoding="utf-8", newline="\\n") as f:
    f.write("REQUEST " + iid + "\\n")
"""

HANGRUNNER = "import sys, time\ntime.sleep(90)\nsys.exit(1)\n"


def say(line: str) -> None:
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def holds(label: str, ok: bool, detail: str) -> None:
    say(("ok   " if ok else "NOT  ") + label + " - " + detail)
    if not ok:
        BAD.append(label)


def cannot(label: str, why: str) -> None:
    say("CANNOT MEASURE " + label + " - " + why)
    UNMEASURED.append(label)


def block(iid, deliv="out.txt", want="done", reason="first", quote="", limit=(5, 60)):
    return (f"## 責任者と完了条件 — {iid}\n"
            f"- 発行の理由: {reason}\n"
            f"- 理由の引用: {quote}\n"
            f"- 作業者: EQ-W\n"
            f"- 責任者: tool\n"
            f"- 成果物: {deliv}\n"
            f"- ビルド: `{PYQ} build.py`\n"
            f"- 完了の確認: `{PYQ} check.py {deliv} {want}`\n"
            f"- 完了の確認のファイル: check.py\n"
            f"- 作業の上限: 報告 {limit[0]} 回, {limit[1]} 分\n")


class Bench:
    def __init__(self, tool: Path, top: Path):
        self.tool, self.top = str(tool), top

    def repo(self, name, *blocks):
        d = self.top / name
        d.mkdir()
        if subprocess.run(["git", "-C", str(d), "init", "-q"], env=ENV, **KW).returncode != 0:
            raise RuntimeError("git init failed")
        for fname, text in (("beat.py", BEAT), ("build.py", BUILD), ("check.py", CHECK), ("worker.py", WORKER)):
            (d / fname).write_text(text, encoding="utf-8", newline="\n")
        (d / "out.txt").write_text("todo\n", encoding="utf-8", newline="\n")
        self.order(d, *(blocks or (block("ECO-1/1"),)))
        return d

    @staticmethod
    def order(d, *blocks):
        (d / "order.md").write_text("# order\n\ntext\n\n" + "\n".join(blocks), encoding="utf-8", newline="\n")

    def argv(self, args, place):
        a = list(args)
        if a and a[0] in ("designate", "request", "run"):
            cut = a.index("--") if "--" in a else len(a)
            a[cut:cut] = ["--place", place]
        return [PY, self.tool, *a]

    def run(self, d, *args, place="here", timeout=200):
        return subprocess.run(self.argv(args, place), cwd=str(d), env=ENV, timeout=timeout, **KW)

    def spawn(self, d, *args, place="here"):
        """Start the tool and do not wait. Its output goes to a file (no pipe is left to anything it starts)."""
        log = self.top / f"spawn-{d.name}-{time.time_ns()}.txt"
        f = open(log, "wb")
        p = subprocess.Popen(self.argv(args, place), cwd=str(d), env=ENV, stdin=subprocess.DEVNULL, stdout=f,
                             stderr=subprocess.STDOUT)
        p.log, p.logfile = log, f
        return p

    @staticmethod
    def finish(p, timeout):
        """(exit code or None when it did not end, output)."""
        try:
            code = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            code = None
        p.logfile.close()
        return code, p.log.read_bytes().decode("utf-8", errors="replace")

    @staticmethod
    def rows(d, eco="ECO-1"):
        p = d / ".git" / "bomdd-cert" / f"{eco}.jsonl"
        if not p.exists():
            return []
        return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]

    @staticmethod
    def backdate(d, seconds):
        p = d / ".git" / "bomdd-cert" / "ECO-1.jsonl"
        lines = p.read_text(encoding="utf-8").splitlines()
        last = json.loads(lines[-1])
        last["time"] = (datetime.now(timezone.utc) - timedelta(seconds=seconds)).strftime(TIME_FMT)
        lines[-1] = json.dumps(last, ensure_ascii=False)
        p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    def brief(self, d, designate_stdout):
        text = designate_stdout.split("--- 作業者に渡す行 ---", 1)[-1].split("--- 依頼者から", 1)[0]
        b = self.top / f"{d.name}-brief.md"
        b.write_text("# task\n\nwrite out.txt\n" + text, encoding="utf-8", newline="\n")
        return b

    def worker(self, d, mode, last):
        return ["--", PY, str(d / "worker.py"), mode, str(last), "ECO-1/1"]


def out(d, text):
    (d / "out.txt").write_text(text + "\n", encoding="utf-8", newline="\n")


def touch(p):
    open(p, "a").close()


def size(p):
    return p.stat().st_size if p.exists() else 0


def wait_for(p, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if p.exists() and (p.stat().st_size > 0 or p.suffix in (".in",)):
            return True
        time.sleep(0.05)
    return False


def answer(rows):
    req = [r for r in rows if r.get("event") == "request"]
    return req[-1].get("answer") if req else "no request row"


# ---- G1 ----

def g1_bounds_start(b: Bench):
    """The two that wait for a bound of 60 s are started first and read at the end."""
    d = b.repo("g1d", block("ECO-1/1", limit=(5, 1)))
    touch(d / "never.flag")
    (b.top / "hangrunner.py").write_text(HANGRUNNER, encoding="utf-8", newline="\n")
    e = b.repo("g1p", block("ECO-1/1", limit=(5, 1)))
    t0 = time.monotonic()
    return (d, b.spawn(d, "designate", "order.md", "ECO-1/1"),
            e, b.spawn(e, "designate", "order.md", "ECO-1/1", place=f'prefix:{PYQ} "{b.top / "hangrunner.py"}"'), t0)


def g1_bounds_end(b: Bench, started):
    d, pd, e, pe, t0 = started
    code, text = b.finish(pd, max(1, 130 - (time.monotonic() - t0)))
    el = time.monotonic() - t0
    holds("G1 a designation whose check does not come back is refused within 80 s",
          code == 2 and "[refused]" in text and el < 80 and not b.rows(d),
          f"exit {code}, {el:.0f} s, ledger rows {len(b.rows(d))}")
    code, text = b.finish(pe, max(1, 130 - (time.monotonic() - t0)))
    el = time.monotonic() - t0
    holds("G1 a designation at a place whose probe does not come back is refused within 80 s",
          code == 2 and "[refused]" in text and el < 80 and not b.rows(e),
          f"exit {code}, {el:.0f} s, ledger rows {len(b.rows(e))}")


def g1_request(b: Bench, name, flag, log, what):
    d = b.repo(name, block("ECO-1/1", limit=(5, 1)))
    p1 = b.run(d, "designate", "order.md", "ECO-1/1")
    p2 = b.run(d, "request", "order.md", "ECO-1/1")
    if p1.returncode != 0 or p2.returncode != 1:
        return cannot(f"G1 {what}", f"the fixture did not start: designate exit {p1.returncode}, request exit {p2.returncode}")
    b.backdate(d, 54)
    out(d, "done")
    if flag:
        touch(d / flag)
    t0 = time.monotonic()
    p = b.run(d, "request", "order.md", "ECO-1/1")
    el = time.monotonic() - t0
    if not flag:
        return holds("G1 a check that ends in time, 6 s before the minutes, is certified",
                     p.returncode == 0 and answer(b.rows(d)) == "CERTIFIED", f"exit {p.returncode}, {el:.0f} s, answer {answer(b.rows(d))}")
    time.sleep(2.0)
    a = size(d / log)
    time.sleep(1.0)
    z = size(d / log)
    child = "never wrote" if a == 0 else ("still writes" if z > a else "stopped")
    holds(f"G1 {what} that does not come back, 6 s before the minutes: LIMIT within 15 s, its child stopped",
          p.returncode == 3 and answer(b.rows(d)) == "LIMIT" and el < 15 and child == "stopped",
          f"exit {p.returncode}, {el:.0f} s, answer {answer(b.rows(d))}, the child {child}")


# ---- G3 ----

def g3_requests(b: Bench):
    d = b.repo("g3r")
    if b.run(d, "designate", "order.md", "ECO-1/1").returncode != 0:
        return cannot("G3 requests", "the fixture did not start")
    out(d, "done")
    touch(d / "gate.flag")
    p1 = b.spawn(d, "request", "order.md", "ECO-1/1")
    if not wait_for(d / "gate.in", 20):
        b.finish(p1, 1)
        return cannot("G3 requests", "the first request did not get to its check")
    timer = threading.Timer(5.0, touch, [d / "gate.go"])
    timer.start()
    t0 = time.monotonic()
    p2 = b.run(d, "request", "order.md", "ECO-1/1")
    el = time.monotonic() - t0
    timer.cancel()
    touch(d / "gate.go")
    code1, _ = b.finish(p1, 60)
    rows = b.rows(d)
    certs = sum(1 for r in rows if r.get("answer") == "CERTIFIED")
    reqs = sum(1 for r in rows if r.get("event") == "request")
    holds("G3 a second request while the first waits in its check: BUSY, one certificate",
          p2.returncode == 2 and "BUSY" in p2.stdout and el < 5 and code1 == 0 and certs == 1 and reqs == 1,
          f"second exit {p2.returncode} after {el:.0f} s, first exit {code1}, request rows {reqs}, certificates {certs}")
    p3 = b.run(d, "request", "order.md", "ECO-1/1")
    holds("G3 a request after the first call has ended is answered", p3.returncode == 3 and "ALREADY CERTIFIED" in p3.stdout,
          f"exit {p3.returncode}")


def g3_runs(b: Bench):
    d = b.repo("g3w")
    p = b.run(d, "designate", "order.md", "ECO-1/1")
    if p.returncode != 0:
        return cannot("G3 runs", "the fixture did not start")
    brief = b.brief(d, p.stdout)
    touch(d / "w.flag")
    last1, last2 = b.top / "g3w-last1.txt", b.top / "g3w-last2.txt"
    p1 = b.spawn(d, "run", "order.md", "ECO-1/1", "--brief", str(brief), "--last-message", str(last1), *b.worker(d, "gate", last1))
    if not wait_for(d / "w.in", 20):
        b.finish(p1, 1)
        return cannot("G3 runs", "the first run's worker did not start")
    timer = threading.Timer(5.0, touch, [d / "w.go"])
    timer.start()
    t0 = time.monotonic()
    p2 = b.run(d, "run", "order.md", "ECO-1/1", "--brief", str(brief), "--last-message", str(last2), *b.worker(d, "gate", last2))
    el = time.monotonic() - t0
    timer.cancel()
    touch(d / "w.go")
    code1, _ = b.finish(p1, 60)
    started = len((d / "started.log").read_text(encoding="utf-8").splitlines()) if (d / "started.log").exists() else 0
    certs = sum(1 for r in b.rows(d) if r.get("answer") == "CERTIFIED")
    holds("G3 a second run while the first waits for its worker: BUSY, one worker started",
          p2.returncode == 2 and "BUSY" in p2.stdout and el < 5 and started == 1 and code1 == 0 and certs == 1,
          f"second exit {p2.returncode} after {el:.0f} s, workers started {started}, first exit {code1}, certificates {certs}")


# ---- G6 ----

def g6(b: Bench):
    one = block("ECO-1/1")
    first2 = block("ECO-2/1", want="done2")
    choice2 = block("ECO-2/1", want="done2", reason="choice", quote="「2 を直して」")

    def refused(label, d, eco1_ledger_wanted=True):
        p = b.run(d, "designate", "order.md", "ECO-2/1")
        made = (d / ".git" / "bomdd-cert" / "ECO-1.jsonl").exists()
        holds(label, p.returncode == 2 and "[refused]" in p.stdout and not b.rows(d, "ECO-2") and made == eco1_ledger_wanted,
              f"exit {p.returncode}, rows of ECO-2 {len(b.rows(d, 'ECO-2'))}, ECO-1's ledger {'is there' if made else 'is not there'}")

    def certified(name):
        d = b.repo(name)
        b.run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        return d if b.run(d, "request", "order.md", "ECO-1/1").returncode == 0 else None

    # after a certificate (a repository for each case: one case's designation is not the next one's start)
    d, e = certified("g6a"), certified("g6f")
    if d is None or e is None:
        return cannot("G6", "the fixture did not get its certificate")
    b.order(d, one, first2)
    refused("G6 `first` under another id after ECO-1's certificate on the same deliverable is refused", d)
    b.order(e, one, choice2)
    p = b.run(e, "designate", "order.md", "ECO-2/1")
    holds("G6 `choice` with a quotation under another id after the certificate is designated",
          p.returncode == 0 and len(b.rows(e, "ECO-2")) == 1, f"exit {p.returncode}, rows of ECO-2 {len(b.rows(e, 'ECO-2'))}")

    # after a LIMIT
    d = b.repo("g6b", block("ECO-1/1", limit=(1, 60)))
    b.run(d, "designate", "order.md", "ECO-1/1")
    if b.run(d, "request", "order.md", "ECO-1/1").returncode != 3:
        return cannot("G6", "the fixture did not get its LIMIT")
    b.order(d, block("ECO-1/1", limit=(1, 60)), first2)
    refused("G6 `first` under another id after ECO-1's LIMIT on the same deliverable is refused", d)

    # while open
    d = b.repo("g6c")
    b.run(d, "designate", "order.md", "ECO-1/1")
    b.order(d, one, choice2)
    refused("G6 any reason under another id while ECO-1's instruction on the same deliverable is open is refused", d)
    d = b.repo("g6d")
    b.run(d, "designate", "order.md", "ECO-1/1")
    b.order(d, one, block("ECO-2/1", deliv="other.txt"))
    p = b.run(d, "designate", "order.md", "ECO-2/1")
    holds("G6 `first` under another id on another deliverable is designated",
          p.returncode == 0 and len(b.rows(d, "ECO-2")) == 1, f"exit {p.returncode}, rows of ECO-2 {len(b.rows(d, 'ECO-2'))}")

    # only the copy of ECO-1 is in the work tree
    d = certified("g6e")
    if d is None or b.run(d, "export", "ECO-1").returncode != 0:
        return cannot("G6", "the fixture did not get its copy")
    shutil.rmtree(d / ".git" / "bomdd-cert")
    b.order(d, one, first2)
    refused("G6 `first` under another id where only ECO-1's copy is in the work tree is refused, and no ledger is made for ECO-1",
            d, eco1_ledger_wanted=False)


# ---- G2 ----

def g2(b: Bench):
    d = b.repo("g2")
    p = b.run(d, "designate", "order.md", "ECO-1/1")
    if p.returncode != 0:
        return cannot("G2", "the fixture did not start")
    brief, last = b.brief(d, p.stdout), b.top / "g2-last.txt"
    p1 = b.spawn(d, "run", "order.md", "ECO-1/1", "--brief", str(brief), "--last-message", str(last), *b.worker(d, "hang", last))
    end = time.monotonic() + 20
    while size(d / "worker.log") < 5 and time.monotonic() < end:
        time.sleep(0.05)
    if size(d / "worker.log") < 5:
        b.finish(p1, 1)
        return cannot("G2", "the worker's child did not start writing")
    p1.kill()
    p1.wait()
    p1.logfile.close()
    time.sleep(2.0)
    a = size(d / "worker.log")
    time.sleep(1.0)
    z = size(d / "worker.log")
    holds("G2 the tool is killed while it waits: 2 s later the worker's child has stopped writing", z == a,
          f"the child {'still writes' if z > a else 'stopped'} ({a} -> {z} bytes)")
    q = b.run(d, "request", "order.md", "ECO-1/1")
    holds("G2 a request after the killed run is answered", q.returncode == 1 and answer(b.rows(d)) == "NOT YET",
          f"exit {q.returncode}, answer {answer(b.rows(d))}")


def part_r(tool: Path) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        b = Bench(tool, Path(td))
        started = g1_bounds_start(b)
        g1_request(b, "g1c", "check.flag", "check.log", "a check")
        g1_request(b, "g1b", "build.flag", "build.log", "a build")
        g1_request(b, "g1g", None, None, "a check in time")
        g3_requests(b)
        g3_runs(b)
        g6(b)
        g2(b)
        g1_bounds_end(b, started)


def part_s(tool: Path) -> None:
    try:
        p = subprocess.run([PY, str(tool), "--selftest"], env=ENV, timeout=900, **KW)
    except subprocess.TimeoutExpired:
        return cannot("S selftest", "it did not end in 900 s")
    m = re.search(r"selftest PASS.(\d+) 腕: known-bad (\d+)・known-good (\d+)", p.stdout)
    got = tuple(int(x) for x in m.groups()) if m else None
    holds(f"S the selftest passes with {WANT_ARMS[0]} arms (known-bad {WANT_ARMS[1]}, known-good {WANT_ARMS[2]})",
          p.returncode == 0 and got == WANT_ARMS, f"exit {p.returncode}, arms {got}")
    src = tool.read_text(encoding="utf-8")
    missing = [n for n, kind in ARMS if f'"{n} known-{kind}: ' not in src]
    holds("S the source holds the eighteen arm names", not missing, "missing: " + (", ".join(missing) or "none"))


def part_m(tool: Path, here: Path) -> None:
    sys.path.insert(0, str(here))
    import mutants   # noqa: E402 - the nine copies of piece 5
    src = tool.read_text(encoding="utf-8")
    off = [f"{label} x{src.count(old)}" for label, _, old, _, _ in mutants.MUT if src.count(old) != 1]
    holds("M each of the nine lines mutants.py changes is found exactly once", not off, "off: " + (", ".join(off) or "none"))


def part_a(root: Path, tool: Path, here: Path) -> None:
    g = subprocess.run(["git", "-C", str(root), "hash-object", str(tool)], env=ENV, **KW)
    blob = g.stdout.strip()
    if g.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40}", blob):
        return cannot("A", "git hash-object did not give the tool's blob")
    for system in ("windows", "linux"):
        f = here / f"a-mutants-output-{system}.txt"
        if not f.is_file():
            holds(f"A {f.name}", False, "the file is not there")
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        want = OLD_COPIES[system] + NEW_COPIES[system]
        not_red = [c for c in want if not any(ln.startswith(f"RED {c} ") for ln in lines)]
        ok = (bool(lines) and lines[0] == f"tool blob {blob}" and any(ln.startswith("GREEN control") for ln in lines)
              and not not_red and lines[-1].startswith("mutants: every copy turns"))
        holds(f"A {f.name}: of this blob, the unchanged tool GREEN, {len(want)} copies RED at an arm of their own", ok,
              f"first line {'matches' if lines and lines[0] == f'tool blob {blob}' else 'does not match the blob'}, "
              f"not RED: {', '.join(not_red) or 'none'}")


def wsl_path(p: Path) -> str:
    s = str(p.resolve())
    return "/mnt/" + s[0].lower() + s[2:].replace("\\", "/")


def part_linux(root: Path, tool: Path, here: Path) -> None:
    try:
        p = subprocess.run([*WSL, wsl_path(here / "a_fix.py"), wsl_path(root), "--tool", wsl_path(tool), "--inner"],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=1500)
    except (OSError, subprocess.TimeoutExpired) as e:
        return cannot("linux", f"WSL did not run ({e.__class__.__name__})")
    text = p.stdout.decode("utf-8", errors="replace")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    for ln in lines:
        say("linux: " + ln)
    if p.returncode == 1 and any(ln.startswith("NOT  ") for ln in lines):
        BAD.append("linux")
    elif p.returncode != 0 or not any(ln.startswith("a_fix (inner): everything holds") for ln in lines):
        cannot("linux", f"the run in WSL ended with exit {p.returncode} and no closing line")


def main() -> int:
    args = sys.argv[1:]
    inner = "--inner" in args
    args = [a for a in args if a != "--inner"]
    tool_arg = None
    if "--tool" in args:
        i = args.index("--tool")
        tool_arg = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        say(__doc__)
        return 2
    root = Path(args[0]).resolve()
    here = Path(__file__).resolve().parent
    tool = Path(tool_arg).resolve() if tool_arg else root / "method" / "tools" / "work-certificate.py"
    if not tool.is_file():
        say(f"CANNOT MEASURE the tool is not there")
        return 2
    part_r(tool)
    part_s(tool)
    if not inner:
        part_m(tool, here)
        part_a(root, tool, here)
        if os.name == "nt":
            part_linux(root, tool, here)
        else:
            cannot("linux", "this run is not on Windows; the WSL part was not started")
    name = "a_fix (inner)" if inner else "a_fix"
    if UNMEASURED:
        say(f"{name}: CANNOT MEASURE " + "; ".join(UNMEASURED) + (f" / does not hold: {'; '.join(BAD)}" if BAD else ""))
        return 2
    if BAD:
        say(f"{name}: {len(BAD)} of the lines above do not hold")
        return 1
    say(f"{name}: everything holds")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - a traceback's exit 1 would read as a finding
        say(f"a_fix: CANNOT MEASURE - the script itself failed ({e.__class__.__name__}: {e})")
        sys.exit(2)
