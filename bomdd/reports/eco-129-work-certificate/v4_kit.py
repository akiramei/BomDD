"""ECO-129 piece 10 (order 9.50) — the two places piece 9 returned: F6's second half and F7's disposition.

usage: v4_kit.py <BomDD root> <scratch dir>

Uses the helpers of v3_kit.py (same folder; not changed): a scratch product from bomdd-init, the kit's tool, a
stand-in worker, and the same rule — a call of `designate`, `request` or `run` that does not name `--place here` is
not started. No Codex and no sandbox is started; nothing is committed in the scratch product.

F6 text   after a certificate the requester writes no probe for a finding before the report: said where the kit
          sends a session to a probe (R8's sentence for after a certificate), in R9's item and in /eco-fix step 3.7;
          the words "(赤いプローブは重さ)" are gone from both                               (text only — no route)
F7 route  the side "correct it": after a certificate, a red acceptance command becomes the check of the next
          instruction — refused as `first` and as `choice` without the user's words, designated with them, certified
          by a run. This half reads the tool and holds before the correction.
F7 text   a red acceptance command does not go on unnamed: for each red the user says "直す" or "打ち切る"; the tree
          is no fix commit and no turn's version; the words "この規則は決めていない" are gone. The side "does not go
          on" has no route: nothing in the tool stops it.                                   (text only)
V3        v3_kit.py, unchanged, run inside: its result differs from its pass in `F7 text` only — the declaration
          this piece replaces. Any other arm of it red is a finding.

exit 0  all hold
exit 1  one of them does not hold — each is named
exit 2  cannot measure

Prints file names inside the product, line numbers, arm names and exit codes only.

What this does not show: that a session follows the text, or that the text is right — both text arms read for
phrases in a named part of a file.
"""
import subprocess
import sys
from pathlib import Path

import v3_kit as k

V3_EXPECTED = "v3_kit: DOES NOT HOLD — F7 text"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    root, scratch = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if scratch.exists() or root == scratch or root in scratch.parents:
        k.say("CANNOT MEASURE the scratch folder is there already, or is inside the repository")
        return 2
    scratch.mkdir(parents=True)
    P = k.Product(root, scratch)
    p = subprocess.run([sys.executable, str(root / "method" / "tools" / "bomdd-init.py"), k.NAME, "--dir", str(scratch),
                        "--no-gui", "--no-qualify"], **k.RUN_KW)
    (scratch / "init-output.txt").write_text(p.stdout + "\n--- stderr ---\n" + p.stderr, encoding="utf-8", newline="\n")
    missing = [f for f in (k.TOOL_IN_KIT, k.RULES, k.FIX) if not (P.at / f).is_file()]
    if p.returncode != 0 or missing:
        k.say(f"CANNOT MEASURE bomdd-init — exit {p.returncode}; missing: {', '.join(missing) or 'none'}")
        return 2
    (scratch / "worker.py").write_text(k.WORKER, encoding="utf-8", newline="\n")
    T = k.Text(P.at)
    r8sub, r8sub_at, _ = T.part(k.RULES, r"^\s+\*\*R9 の証明書の後は", r"^\s*$")
    _, _, r9_rng = T.part(k.RULES, r"^- \*\*R9 ", r"^- \*\*R\d+ |^## ")
    r9_aft, r9_aft_at, _ = T.part(k.RULES, r"^\s+- \*\*証明書の後\*\*", r"^\s+- \*\*", r9_rng)
    f37, f37_at, _ = T.part(k.FIX, r"^3\.7\. ", r"^4\. ")

    # ---- F6, second half: text only ----
    k.reads("F6", [
        (k.RULES, "R8, the sentence for after a certificate", r8sub_at, r8sub, ["報告の前にその所見のプローブも書かない"], []),
        (k.RULES, "R9 証明書の後", r9_aft_at, r9_aft, ["報告のために新しくプローブを書かない", "人が名指した後に"], ["(赤いプローブは重さ)"]),
        (k.FIX, "step 3.7", f37_at, f37, ["報告のために新しくプローブを書かない", "名指された後にプローブを書き"], ["(赤いプローブは重さ)"]),
    ])

    # ---- F7: the side "correct it", walked ----
    o = P.setup("a1", "ECO-031")
    d = P.tool("designate", o, "ECO-031/1", "--place", "here")
    a = P.run(o, "ECO-031/1", P.brief("a1", "brief", d), "a1-last.txt", "good", "a1/out.txt")
    P.write("a2/out.txt", "todo\n")
    P.write("a2/build.py", k.BUILD)
    P.write("a2/accept.py", k.CHECK.format(d="a2"))
    red = subprocess.run([sys.executable, "a2/accept.py"], cwd=str(P.at), **k.RUN_KW).returncode
    first = P.read(o)
    kw = dict(check="accept.py", files="a2/accept.py")
    P.write(o, first + "\n" + P.block("ECO-031", 2, "a2", **kw))
    n1 = P.tool("designate", o, "ECO-031/2", "--place", "here")
    P.write(o, first + "\n" + P.block("ECO-031", 2, "a2", reason="choice", **kw))
    n2 = P.tool("designate", o, "ECO-031/2", "--place", "here")
    P.write(o, first + "\n" + P.block("ECO-031", 2, "a2", reason="choice", quote="「a2 の赤を直す」", **kw))
    n3 = P.tool("designate", o, "ECO-031/2", "--place", "here")
    a2 = P.run(o, "ECO-031/2", P.brief("a2", "brief", n3), "a2-last.txt", "good", "a2/out.txt")
    green = subprocess.run([sys.executable, "a2/accept.py"], cwd=str(P.at), **k.RUN_KW).returncode
    c = P.tool("count", "ECO-031")
    k.hold("F7 route", d.code == 0 and a.code == 0 and a.has("CERTIFIED ECO-031/1") and red == 1
           and n1.code == 2 and n1.has("FIRST_AGAIN") and n2.code == 2 and n2.has("NO_QUOTATION")
           and n3.code == 0 and n3.has("DESIGNATED ECO-031/2") and a2.code == 0 and a2.has("CERTIFIED ECO-031/2")
           and green == 0 and c.has("理由 choice「a2 の赤を直す」") and c.has("証明書 2"),
           f"after a certificate (run exit {a.code}) an acceptance command outside the check is red (exit {red}); as the "
           f"check of the next instruction: first exit {n1.code}{' FIRST_AGAIN' if n1.has('FIRST_AGAIN') else ''}, choice "
           f"with no words exit {n2.code}{' NO_QUOTATION' if n2.has('NO_QUOTATION') else ''}, choice with the words exit "
           f"{n3.code}; run exit {a2.code}{' CERTIFIED' if a2.has('CERTIFIED') else ''}; the command then exit {green}")
    k.reads("F7", [
        (k.RULES, "R9 証明書の後", r9_aft_at, r9_aft, ["赤ごとに「直す」か「打ち切る」", "fix コミットにも周の版にもしない"], ["この規則は決めていない"]),
        (k.FIX, "step 3.7", f37_at, f37, ["赤ごとに「直す」か「打ち切る」", "手順 4 へ進まない"], []),
    ])

    # ---- V3: the check of piece 9, unchanged, differs from its pass in F7 text only ----
    v3 = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "v3_kit.py"), str(root), str(scratch / "v3")],
                        **k.RUN_KW)
    last = (v3.stdout.strip().split("\n") or [""])[-1].strip()
    k.hold("V3", v3.returncode == 1 and last == V3_EXPECTED,
           f"v3_kit.py exit {v3.returncode}; its last line: `{last[:140]}` (expected: `{V3_EXPECTED}`)")

    if k.GUARDED:
        k.say(f"CANNOT MEASURE {len(k.GUARDED)} call(s) did not name `--place here` and were not started")
        return 2
    arms = sorted(set(k.BAD))
    k.say("v4_kit: " + ("DOES NOT HOLD — " + ", ".join(arms) if arms else "all hold (F6 text, F7 route, F7 text, V3)"))
    (scratch / "v4-kit-output.txt").write_bytes(("\n".join(k.SAID) + "\n").encode("utf-8"))
    return 1 if arms else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — a traceback's exit 1 would read as "does not hold"
        print(f"v4_kit: CANNOT MEASURE — the script itself failed ({e.__class__.__name__}: {str(e)[:160]})")
        sys.exit(2)
