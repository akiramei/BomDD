# disk-floor-hook — Claude Code hook: free disk space shown at every session start, and a floor under which the writing
# tools wait for the human (ECO-132)
#
# Why: working images and raw outputs kept after a verdict twice brought a drive near full (OBS-20261208-03). Free space
# is the one signal that can be read at once (shutil.disk_usage, under a millisecond); folder sizes cannot be read
# within a hook's time, so this tool reads only free space. It deletes nothing.
#
# What it does (the event comes from the hook input on standard input, JSON):
#   - SessionStart: one line per watched drive —
#       disk: C:\ 130.3 GiB free of 951.6 GiB (warn under 50, floor 30; PreToolUse entry in ~/.claude/settings.json: yes)
#     Under the warning level a DECIDE line asks for the working outputs that may be deleted to be reported in the
#     session's first handoff, named by place or by a committed verdict, without walking them for sizes. Under the floor
#     also a floor line. A failure prints "disk: not measured — <reason>". Always exit 0.
#   - PreToolUse: under the floor on any watched drive, prints permissionDecision "ask" (the call waits for the human's
#     yes at the permission prompt). Above the floor it prints nothing. It never prints "allow" (that would skip the
#     user's own permission prompts). Its own failure prints nothing, so the call proceeds.
#   - Watched drives: the drive of the session's working folder (the input's cwd, else the process's) and the drive of
#     the temporary folder (tempfile.gettempdir(); Claude Code's scratchpad is under it). One line per distinct drive.
#   - Thresholds: --warn-gib (default 50) and --floor-gib (default 30), in GiB — the binary unit Windows shows as "GB".
#
# Usage:
#   python disk-floor-hook.py [--warn-gib N] [--floor-gib N]      # as a hook (Claude Code's JSON on standard input)
#   python disk-floor-hook.py --check [--settings PATH]           # both entries in ~/.claude/settings.json? (0 yes / 1 no / 2 unreadable)
#   python disk-floor-hook.py --selftest
#
# Installation (once per machine, user settings; on the user's word — ECO-132 V3): two groups in ~/.claude/settings.json "hooks":
#   "SessionStart": [{"matcher": "startup|resume|clear|compact|fork",
#                     "hooks": [{"type": "command", "command": "python -X utf8 \"<BomDD>/method/tools/disk-floor-hook.py\" --warn-gib 50 --floor-gib 30", "timeout": 10}]}]
#   "PreToolUse":   [{"matcher": "^(Bash|PowerShell|Write|Edit|NotebookEdit|mcp__filesystem__.*|mcp__terminal__.*)$",
#                     "hooks": [{"type": "command", "command": "python -X utf8 \"<BomDD>/method/tools/disk-floor-hook.py\" --warn-gib 50 --floor-gib 30", "timeout": 10}]}]
#   (each a group of its own beside any group already there)
#
# Limits (declared): only Claude Code sessions (and their sub-agents) on a machine with the entries. Not: processes
#   already running (a capture or a factory run started above the floor keeps writing), other harnesses (codex exec),
#   the human's own commands, tools outside the matcher, drives other than the two watched. Whether "ask" holds a call in
#   auto mode, and what it does under bypassPermissions, is not measured here (ECO-132 V4). Under -p an "ask" becomes a
#   refusal. The reason of an "ask" is shown to the user; whether the model sees it is not documented.

import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

GIB = 1024 ** 3
HOOK_NAME = "disk-floor-hook.py"
WARN_DEFAULT = 50.0
FLOOR_DEFAULT = 30.0
SESSION_MATCHER = "startup|resume|clear|compact|fork"
PRETOOL_MATCHER = "^(Bash|PowerShell|Write|Edit|NotebookEdit|mcp__filesystem__.*|mcp__terminal__.*)$"
USER_SETTINGS = Path.home() / ".claude" / "settings.json"
DECIDE_TEXT = ("DECIDE: free space is under {warn:g} GiB on {drives}. In this session's first handoff, report the working "
               "outputs that may be deleted, named by place (a folder declared deletable, listed by its direct entries) or "
               "by a committed verdict that no longer needs them, without walking them for sizes. This hook deletes nothing.")
FLOOR_TEXT = ("floor: {drives} under the floor of {floor:g} GiB: write-capable tool calls wait for the human's yes at the "
              "permission prompt until free space is above it.")


def below(free_bytes, limit_gib):
    return free_bytes < limit_gib * GIB


def drive_of(path):
    """The drive a path is on: "C:\\" (or "\\\\SERVER\\SHARE\\") on Windows; the mount point elsewhere."""
    p = os.path.abspath(path)
    d = os.path.splitdrive(p)[0]
    if d:
        return d.upper().rstrip("\\/") + "\\"
    p = os.path.realpath(p)
    while not os.path.ismount(p):
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    return p


def watched(cwd, tempdir=None, drive=drive_of):
    """[(drive, a path on it)] for the working folder and the temporary folder, one per distinct drive."""
    tempdir = tempfile.gettempdir() if tempdir is None else tempdir
    candidates = [cwd, tempdir]
    seen = {}
    for p in candidates:
        seen.setdefault(drive(p), p)
    return list(seen.items())


def measure(drives, usage=shutil.disk_usage):
    """[(drive, total, free, error)]; error is None when the drive was read."""
    out = []
    for d, p in drives:
        try:
            u = usage(p)
            out.append((d, u.total, u.free, None))
        except Exception as e:  # noqa: BLE001 — an unreadable drive is reported, not raised
            out.append((d, None, None, f"{type(e).__name__}: {str(e)[:120]}"))
    return out


def entry_state(settings):
    """The PreToolUse entry in a settings file: "yes" / "yes, other matcher" / "no" / "unreadable"."""
    try:
        data = json.loads(Path(settings).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return "no"
    except (OSError, ValueError):
        return "unreadable"
    found = _entries(data).get("PreToolUse")
    if found is None:
        return "no"
    return "yes" if PRETOOL_MATCHER in found else "yes, other matcher"


def _entries(data):
    """{event: [matcher, ...]} for the groups that run this tool."""
    out = {}
    hooks = data.get("hooks") if isinstance(data, dict) else None
    for event, groups in (hooks.items() if isinstance(hooks, dict) else []):
        for g in groups if isinstance(groups, list) else []:
            for h in (g.get("hooks") or []) if isinstance(g, dict) else []:
                cmd = h.get("command", "") if isinstance(h, dict) else ""
                if isinstance(cmd, str) and HOOK_NAME in cmd:
                    out.setdefault(event, []).append(g.get("matcher", ""))
    return out


def session_text(measured, warn, floor, entry):
    lines, under_warn, under_floor = [], [], []
    for d, total, free, err in measured:
        if err is not None:
            lines.append(f"disk: not measured — {d} {err}")
            continue
        lines.append(f"disk: {d} {free / GIB:.1f} GiB free of {total / GIB:.1f} GiB (warn under {warn:g}, floor {floor:g}; "
                     f"PreToolUse entry in ~/.claude/settings.json: {entry})")
        if below(free, warn) or below(free, floor):
            under_warn.append(d)
        if below(free, floor):
            under_floor.append(d)
    if under_warn:
        lines.append(DECIDE_TEXT.format(warn=warn, drives=", ".join(under_warn)))
    if under_floor:
        lines.append(FLOOR_TEXT.format(floor=floor, drives=", ".join(under_floor)))
    return "".join(ln + "\n" for ln in lines)


def pretool_text(measured, floor):
    for d, total, free, err in measured:
        if err is None and below(free, floor):
            reason = (f"Disk floor (ECO-132): {d} has {free / GIB:.1f} GiB free, under the floor of {floor:g} GiB. "
                      "Free space first: a cleanup command may be allowed here, or free space in your own terminal.")
            return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                                      "permissionDecisionReason": reason}})
    return ""  # above the floor on every watched drive: print nothing (never "allow")


def thresholds(argv):
    warn, floor = WARN_DEFAULT, FLOOR_DEFAULT
    i = 0
    while i < len(argv):
        if argv[i] in ("--warn-gib", "--floor-gib"):
            if i + 1 >= len(argv):
                raise ValueError(f"{argv[i]} needs a value")
            v = float(argv[i + 1])
            if v < 0:
                raise ValueError(f"{argv[i]} is negative")
            if argv[i] == "--warn-gib":
                warn = v
            else:
                floor = v
            i += 2
        else:
            raise ValueError(f"unknown argument {argv[i]!r}")
    return warn, floor


def hook_main(stdin_text, argv, usage=shutil.disk_usage, tempdir=None, drive=drive_of, settings=USER_SETTINGS):
    event = ""
    try:
        data = json.loads(stdin_text) if stdin_text.strip() else {}
        if not isinstance(data, dict):
            data = {}
        event = data.get("hook_event_name") if isinstance(data.get("hook_event_name"), str) else ""
        if event not in ("SessionStart", "PreToolUse"):
            return ""
        warn, floor = thresholds(argv)
        cwd = data.get("cwd")
        cwd = cwd if isinstance(cwd, str) and cwd and os.path.isdir(cwd) else os.getcwd()
        measured = measure(watched(cwd, tempdir, drive), usage)
        if event == "PreToolUse":
            return pretool_text(measured, floor)
        return session_text(measured, warn, floor, entry_state(settings))
    except Exception as e:  # noqa: BLE001 — the hook's own failure: SessionStart says so, PreToolUse lets the call proceed
        if event == "SessionStart":
            return f"disk: not measured — {type(e).__name__}: {str(e)[:160]}\n"
        return ""


def check_install(settings):
    """(exit, lines). 0 = both entries with the designed matchers; 1 = not; 2 = unreadable."""
    try:
        data = json.loads(Path(settings).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return 1, [f"not installed: {settings} does not exist"]
    except (OSError, ValueError) as e:
        return 2, [f"settings unreadable: {settings}: {type(e).__name__}: {str(e)[:120]}"]
    found = _entries(data)
    rc, lines = 0, []
    for event, matcher in (("SessionStart", SESSION_MATCHER), ("PreToolUse", PRETOOL_MATCHER)):
        got = found.get(event)
        if got is None:
            rc = 1
            lines.append(f"{event}: no entry runs {HOOK_NAME} in {settings}")
        elif matcher not in got:
            rc = 1
            lines.append(f"{event}: an entry runs {HOOK_NAME} with matcher {got!r}, not {matcher!r}")
        else:
            lines.append(f"{event}: installed (matcher {matcher!r})")
    return rc, lines


class _U:
    def __init__(self, total_gib, free_gib):
        self.total, self.free = int(total_gib * GIB), int(free_gib * GIB)


def selftest():
    """ECO-132 V1: free and total space injected; known-bad = the tool must react, known-good = it must stay as it is."""
    bad, good, fails = [], [], []

    def arm(kind, name, ok, got=""):
        (bad if kind == "bad" else good).append(name)
        if not ok:
            fails.append(f"{kind}: {name}: got {got!r}"[:300])

    def fake_drive(p):
        # the real work folder (the input's cwd must exist) is drive C; fake "C:/..", "D:/.." strings are their letter
        s = str(p).replace("\\", "/")
        if s.lower().startswith(work_s.lower()):
            return "C:\\"
        if len(s) > 2 and s[1] == ":" and s[2] == "/":
            return s[0].upper() + ":\\"
        return "?:\\"

    def usage_of(table):
        def u(p):
            v = table[fake_drive(p)]
            if isinstance(v, Exception):
                raise v
            return v
        return u

    def hook(event, table, argv=(), temp="C:/tmp", settings=None):
        stdin_text = json.dumps({"hook_event_name": event, "cwd": str(work)})
        return hook_main(stdin_text, list(argv), usage=usage_of(table), tempdir=temp, drive=fake_drive,
                         settings=settings or s_yes)

    def decision(out):
        try:
            return json.loads(out)["hookSpecificOutput"]["permissionDecision"]
        except (ValueError, KeyError, TypeError):
            return None

    try:
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            work = t / "work"
            work.mkdir()
            work_s = str(work).replace("\\", "/")

            def settings_file(name, groups):
                p = t / name
                p.write_text(json.dumps({"hooks": groups}), encoding="utf-8")
                return p

            cmd = {"type": "command", "command": f"python -X utf8 \"x/{HOOK_NAME}\" --warn-gib 50 --floor-gib 30", "timeout": 10}
            other = {"matcher": "Bash", "hooks": [{"type": "command", "command": "python no-heredoc-hook.py"}]}
            s_yes = settings_file("yes.json", {"SessionStart": [{"matcher": SESSION_MATCHER, "hooks": [cmd]}],
                                               "PreToolUse": [other, {"matcher": PRETOOL_MATCHER, "hooks": [cmd]}]})
            s_start_only = settings_file("start-only.json", {"SessionStart": [{"matcher": SESSION_MATCHER, "hooks": [cmd]}],
                                                             "PreToolUse": [other]})
            s_matcher = settings_file("matcher.json", {"SessionStart": [{"matcher": SESSION_MATCHER, "hooks": [cmd]}],
                                                       "PreToolUse": [{"matcher": "Bash|Edit", "hooks": [cmd]}]})
            s_bad = t / "bad.json"
            s_bad.write_text("{not json", encoding="utf-8")

            # --- known-bad: the tool must react ---
            out = hook("PreToolUse", {"C:\\": _U(951.6, 10)})
            arm("bad", "under the floor -> ask", decision(out) == "ask" and "C:\\" in out and "30 GiB" in out, out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 100), "D:\\": _U(500, 10)}, temp="D:/tmp")
            arm("bad", "the temporary folder's drive under the floor -> ask", decision(out) == "ask" and "D:\\" in out, out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 29.99)})
            arm("bad", "just under the floor -> ask", decision(out) == "ask", out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 70)}, argv=["--warn-gib", "90", "--floor-gib", "80"])
            arm("bad", "the floor from the command line -> ask", decision(out) == "ask" and "80 GiB" in out, out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 40)})
            lines = out.splitlines()
            arm("bad", "under the warning level -> disk and DECIDE lines, no floor line",
                len(lines) == 2 and lines[1].startswith("DECIDE: ") and "without walking them for sizes" in lines[1], out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 10)})
            lines = out.splitlines()
            arm("bad", "under the floor -> disk, DECIDE and floor lines",
                len(lines) == 3 and lines[1].startswith("DECIDE: ") and lines[2].startswith("floor: C:\\"), out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100), "D:\\": _U(500, 10)}, temp="D:/tmp")
            lines = out.splitlines()
            arm("bad", "two drives, the temporary one under the floor -> two disk lines and its floor line",
                len([ln for ln in lines if ln.startswith("disk: ")]) == 2 and "floor: D:\\" in out, out)
            out = hook("SessionStart", {"C:\\": OSError("device not ready")})
            arm("bad", "an unreadable drive -> not measured", out.startswith("disk: not measured — C:\\ OSError"), out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100)}, argv=["--floor-gib"])
            arm("bad", "a broken command line -> not measured", out.startswith("disk: not measured — ValueError"), out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100)}, settings=s_start_only)
            arm("bad", "no PreToolUse entry -> the line says no", "PreToolUse entry in ~/.claude/settings.json: no)" in out, out)
            got = [check_install(p)[0] for p in (s_start_only, s_matcher, s_bad)]
            arm("bad", "--check: no PreToolUse entry / other matcher / unreadable -> 1, 1, 2", got == [1, 1, 2], got)

            # --- known-good: it must stay as it is ---
            out = hook("PreToolUse", {"C:\\": _U(951.6, 100)})
            arm("good", "above the warning level -> PreToolUse prints nothing (never allow)", out == "", out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 40)})
            arm("good", "between the floor and the warning level -> PreToolUse prints nothing", out == "", out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 30)})
            arm("good", "exactly at the floor -> nothing (under means below)", out == "", out)
            out = hook("PreToolUse", {"C:\\": OSError("device not ready")})
            arm("good", "an unreadable drive -> PreToolUse prints nothing (the call proceeds)", out == "", out)
            out = hook("PreToolUse", {"C:\\": RuntimeError("boom")})
            arm("good", "an unexpected error -> PreToolUse prints nothing", out == "", out)
            out = hook("PreToolUse", {"C:\\": _U(951.6, 10)}, argv=["--floor-gib", "x"])
            arm("good", "a broken command line -> PreToolUse prints nothing", out == "", out)
            for s in ("", "not json", "[1]", json.dumps({"hook_event_name": "Stop", "cwd": str(work)})):
                o = hook_main(s, [], usage=usage_of({"C:\\": _U(951.6, 10)}), tempdir="C:/tmp", drive=fake_drive,
                              settings=s_yes)
                arm("good", f"input {s[:20]!r} -> nothing", o == "", o)
            out = hook("SessionStart", {"C:\\": _U(951.6, 130.3)})
            arm("good", "above the warning level -> one line with the values in effect",
                out == "disk: C:\\ 130.3 GiB free of 951.6 GiB (warn under 50, floor 30; "
                       "PreToolUse entry in ~/.claude/settings.json: yes)\n", out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100)}, argv=["--warn-gib", "80", "--floor-gib", "60"])
            arm("good", "thresholds from the command line are printed", "(warn under 80, floor 60;" in out
                and out.count("\n") == 1, out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100)}, temp="c:/b")
            arm("good", "one drive named twice -> one line", out.count("\n") == 1 and out.startswith("disk: C:\\ "), out)
            out = hook("SessionStart", {"C:\\": _U(951.6, 100)}, settings=s_matcher)
            arm("good", "a PreToolUse entry with another matcher is named so", "entry in ~/.claude/settings.json: yes, other "
                "matcher)" in out, out)
            arm("good", "--check: both entries -> 0", check_install(s_yes)[0] == 0, check_install(s_yes))
            real_tmp = tempfile.gettempdir()
            arm("good", "the real drive of a folder and of a path inside it are one",
                drive_of(real_tmp) == drive_of(os.path.join(real_tmp, "x")), (drive_of(real_tmp),))
            r = watched(str(work))
            arm("good", "by default the real temporary folder's drive is watched", drive_of(real_tmp) in dict(r), r)
    except Exception as e:  # noqa: BLE001 — building the fixtures failed: not measured
        print(f"disk-floor-hook selftest UNMEASURABLE: {type(e).__name__}: {str(e)[:160]}")
        return 2
    if fails:
        print("disk-floor-hook selftest FAILED:\n  " + "\n  ".join(fails))
        return 1
    print(f"disk-floor-hook selftest PASS({len(bad) + len(good)} 腕: known-bad {len(bad)}・known-good {len(good)})"
          "(ECO-132 V1: 下限で ask・一時フォルダのドライブ・警告で DECIDE・下限で floor・読めない/壊れた引数= not measured・"
          "PreToolUse の失敗と下限より上= 無言(allow を出さない)・同じドライブ 2 度= 1 行・--check 4 種)")
    return 0


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", newline="\n")
    if "--selftest" in argv:
        return selftest()
    if "--check" in argv:
        settings = USER_SETTINGS
        if "--settings" in argv:
            i = argv.index("--settings")
            if i + 1 >= len(argv):
                print("settings unreadable: --settings needs a value")
                return 2
            settings = Path(argv[i + 1])
        rc, lines = check_install(settings)
        print("\n".join(lines))
        return rc
    try:
        stdin_text = sys.stdin.buffer.read().decode("utf-8", "replace") if sys.stdin and not sys.stdin.isatty() else ""
    except (OSError, ValueError, AttributeError):
        stdin_text = ""
    print(hook_main(stdin_text, argv), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
