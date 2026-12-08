# ECO-132 piece 1 — completion check (order section 5). Written and run on the filing tree (eae6107, exit 1) before the
# first edit of piece 1.
#
#   python bomdd/reports/eco-132-disk-floor/p1_check.py            (from the repository root)
#
# Items, each PASS or FAIL; exit 0 only when every item passes:
#   1. method/tools/disk-floor-hook.py exists; `--selftest` exits 0 and prints
#      "selftest PASS(N 腕: known-bad X・known-good Y)" with X > 0 and Y > 0 (arms on both sides).
#   2. Three planted defects (V1), each in a copy of the tool in a temporary folder, each make `--selftest` exit non-zero:
#      the comparison turned; "allow" printed above the floor; the temporary folder's drive dropped.
#   3. V2 on this machine: a SessionStart payload prints the free space of each watched drive equal to
#      shutil.disk_usage to 0.1 GiB; a PreToolUse payload with --floor-gib above today's free space prints the "ask"
#      decision; with the defaults it prints nothing; the median of 20 PreToolUse calls is recorded. The figures are
#      written to bomdd/reports/eco-132-disk-floor/v2-real-machine.json.
#   4. AGENTS.md names method/tools/disk-floor-hook.py.
#   5. `self-conformance.py --quick` exits 0 and prints "[C22] PASS".
#
# Reads the user's ~/.claude/settings.json only through the tool's SessionStart line (read only). Writes only the V2
# file above and a temporary folder it removes.

import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "method" / "tools" / "disk-floor-hook.py"
V2_OUT = Path(__file__).resolve().parent / "v2-real-machine.json"
GIB = 1024 ** 3
PASS_RE = r"selftest PASS.(\d+) 腕: known-bad (\d+)・known-good (\d+)"

DEFECTS = (
    ("comparison turned",
     "    return free_bytes < limit_gib * GIB\n",
     "    return free_bytes > limit_gib * GIB\n"),
    ("allow printed above the floor",
     '    return ""  # above the floor on every watched drive: print nothing (never "allow")\n',
     '    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}})\n'),
    ("temporary folder's drive dropped",
     "    candidates = [cwd, tempdir]\n",
     "    candidates = [cwd]\n"),
)

results = []
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def item(name, ok, detail):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}")


def run(args, stdin_text=None, timeout=300):
    return subprocess.run(args, input=stdin_text, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, cwd=str(ROOT))


def selftest(path):
    p = run([sys.executable, "-X", "utf8", str(path), "--selftest"])
    return p, re.search(PASS_RE, p.stdout)


# 1
if not TOOL.is_file():
    item("1 selftest", False, f"tool absent: {TOOL.relative_to(ROOT)}")
else:
    p, m = selftest(TOOL)
    ok = p.returncode == 0 and bool(m) and int(m.group(2)) > 0 and int(m.group(3)) > 0
    item("1 selftest", ok, m.group(0) if m else f"no PASS line (exit {p.returncode}): {(p.stdout + p.stderr).strip()[-200:]}")

# 2
if not TOOL.is_file():
    item("2 planted defects", False, "tool absent")
else:
    src = TOOL.read_text(encoding="utf-8")
    td = Path(tempfile.mkdtemp(prefix="eco132-p1-"))
    try:
        outcomes = []
        for name, old, new in DEFECTS:
            if src.count(old) != 1:
                outcomes.append((name, False, f"anchor found {src.count(old)} times"))
                continue
            copy = td / f"mutant-{len(outcomes)}.py"
            copy.write_text(src.replace(old, new), encoding="utf-8", newline="\n")
            p, m = selftest(copy)
            outcomes.append((name, p.returncode != 0, f"exit {p.returncode}"))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    item("2 planted defects", all(o[1] for o in outcomes),
         "; ".join(f"{n}: {'FAILS as required' if ok else 'NOT caught'} ({d})" for n, ok, d in outcomes))

# 3
if not TOOL.is_file():
    item("3 V2 real machine", False, "tool absent")
else:
    hook = [sys.executable, "-X", "utf8", str(TOOL)]
    start = json.dumps({"hook_event_name": "SessionStart", "source": "startup", "cwd": str(ROOT)})
    pre = json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(ROOT),
                      "tool_input": {"command": "echo eco-132-v2"}})
    ps = run(hook, start)
    lines = [ln for ln in ps.stdout.splitlines() if ln.startswith("disk: ")]
    compared, close = [], bool(lines)
    for ln in lines:
        mm = re.match(r"disk: (\S+) ([\d.]+) GiB free of ([\d.]+) GiB", ln)
        if not mm:
            close = False
            compared.append({"line": ln, "error": "not a measured line"})
            continue
        u = shutil.disk_usage(mm.group(1))
        printed, actual = float(mm.group(2)), u.free / GIB
        close = close and abs(printed - actual) <= 0.1
        compared.append({"drive": mm.group(1), "printed_free_gib": printed, "disk_usage_free_gib": round(actual, 3),
                         "printed_total_gib": float(mm.group(3)), "disk_usage_total_gib": round(u.total / GIB, 3)})
    min_free = min((c["disk_usage_free_gib"] for c in compared if "disk_usage_free_gib" in c), default=0.0)
    high = f"{min_free + 100:.0f}"
    pa = run(hook + ["--warn-gib", f"{min_free + 200:.0f}", "--floor-gib", high], pre)
    try:
        decision = json.loads(pa.stdout)["hookSpecificOutput"]["permissionDecision"]
    except (ValueError, KeyError, TypeError):
        decision = None
    pd = run(hook, pre)
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        run(hook, pre)
        times.append((time.perf_counter() - t0) * 1000)
    figures = {
        "measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "session_start_stdout": ps.stdout, "session_start_exit": ps.returncode, "compared": compared,
        "pretool_floor_above_free": {"floor_gib": float(high), "stdout": pa.stdout, "exit": pa.returncode,
                                     "decision": decision},
        "pretool_defaults": {"stdout": pd.stdout, "exit": pd.returncode},
        "pretool_20_calls_ms": [round(t, 1) for t in times], "pretool_median_ms": round(statistics.median(times), 1),
    }
    ok = (ps.returncode == 0 and close and pa.returncode == 0 and decision == "ask"
          and pd.returncode == 0 and pd.stdout == "")
    V2_OUT.write_text(json.dumps(figures, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    item("3 V2 real machine", ok,
         f"{len(compared)} drive line(s) within 0.1 GiB: {close}; floor {high} -> {decision!r}; defaults -> "
         f"{pd.stdout!r}; median {figures['pretool_median_ms']} ms; written {V2_OUT.relative_to(ROOT)}")

# 4
agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
item("4 AGENTS.md", "method/tools/disk-floor-hook.py" in agents, "names the tool" if "method/tools/disk-floor-hook.py" in agents
     else "does not name method/tools/disk-floor-hook.py")

# 5
if not TOOL.is_file():
    item("5 quick C22", False, "tool absent — quick not run")
else:
    q = run([sys.executable, str(ROOT / "method" / "tools" / "self-conformance.py"), "--quick"], timeout=1800)
    c22 = [ln for ln in q.stdout.splitlines() if ln.startswith("[C22]")]
    item("5 quick C22", q.returncode == 0 and any(ln.startswith("[C22] PASS") for ln in c22),
         f"quick exit {q.returncode}; " + (c22[0][:200] if c22 else "no [C22] line"))

print(f"p1_check: {sum(results)}/{len(results)} PASS")
sys.exit(0 if all(results) else 1)
