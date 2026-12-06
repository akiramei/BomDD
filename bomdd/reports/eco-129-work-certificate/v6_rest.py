"""ECO-129 piece 13 (order 9.56) — the completion check of V6's remainder: the record of one review and a calibrate receipt.

usage: v6_rest.py <BomDD root>

It reads; it writes nothing. It runs `git` (status, diff) and `method/tools/bomdd-job.py ECO-129 --json`, and it
imports `method/tools/self-conformance.py` for `c17_verdict` and the receipt's body — the detection that C17 will
use when this ECO's status becomes `verified`, not a pattern of this script's own.

  U1  bomdd-job.py: `skills_observed` of ECO-129 holds `calibrate` and `skills_missing` does not
  U2  c17_verdict("verified", <the order>, 129) is ok — a heading C17 takes and, in one body, its four labels
  U3  in that body, a line for each of Q1..Q11 that holds `asked` or `NA`
  U4  the heading says trigger ③ and `receipt_author_role = producer`; the body names every instrument 9.56 fixed
  U5  the order has a section 9.57 that holds the review's record: what was read, and findings or "no finding"
  U6  nothing differs from commit BASE but the order, the register, the brief and this file; `method/` and
      `.claude/` are as in BASE; the untracked survey folder is still untracked
  U7  ECO-129's status in the register is still `filed`
  U8  the order: no CR, one line `required_gates:`, no line that starts `## 責任者と完了条件`

Coarse, and said so in 9.56: U3 and U4 find words, not whether a question was really asked; U5 finds a section and
three phrases, not whether the review happened or what it found.

exit 0  U1-U8 hold
exit 1  one of them does not (each is named)
exit 2  cannot measure (git or bomdd-job fails, the register cannot be read, the import fails)
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = "4795a03e8ee2daacbd973e11476bd28736b10ca2"
ORDER = "bomdd/60-change-order-eco-129.md"
REGISTER = "bomdd/60-change-register.yaml"
MAY_DIFFER = {ORDER, REGISTER,
              "bomdd/reports/eco-129-work-certificate/review-brief-v6.md",
              "bomdd/reports/eco-129-work-certificate/v6_rest.py"}
SURVEY = "bomdd/reports/count-survey-20261110/"
INSTRUMENTS = ("work-certificate.py", "C20c", "mutants.py", "mutants_check.py",
               "v1_kit.py", "v2_kit.py", "v3_kit.py", "v4_kit.py", "v5_playbook.py", "v6_item.py")


def say(line: str) -> None:
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))


class Unmeasurable(Exception):
    pass


def run(root: Path, *args: str) -> str:
    p = subprocess.run(list(args), cwd=str(root), capture_output=True)
    if p.returncode != 0:
        raise Unmeasurable(f"{' '.join(args[:4])} … exit {p.returncode}")
    return p.stdout.decode("utf-8", errors="replace")


def main() -> int:
    if len(sys.argv) != 2:
        say("usage: v6_rest.py <BomDD root>")
        return 2
    root = Path(sys.argv[1]).resolve()
    red = []
    try:
        raw = (root / ORDER).read_bytes()
        text = raw.decode("utf-8")

        # U1 — bomdd-job's own detection
        job = json.loads(run(root, sys.executable, "method/tools/bomdd-job.py", "ECO-129", "--json"))
        j = job["jobs"][0]
        observed = j["skills_observed"]["value"] or []
        missing = j["skills_missing"]["value"] or []
        if "calibrate" not in observed or "calibrate" in missing:
            red.append(f"U1 bomdd-job: observed {observed}, missing {missing}")

        # U2-U4 — C17's own detection
        spec = importlib.util.spec_from_file_location("v6rest_selfconf", root / "method/tools/self-conformance.py")
        sc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sc)
        ok, why, _ = sc.c17_verdict("verified", text, 129)
        if not ok:
            red.append("U2 c17_verdict: " + why[:120])
        unfenced = sc._C17_FENCE_RE.sub("", text)
        heads = [m.group(2) for m in sc.C17_RECEIPT_RE.finditer(unfenced)]
        bodies = sc._c17_receipt_bodies(unfenced)
        full = [(h, b) for h, b in zip(heads, bodies) if all(rx.search(b) for _, rx in sc._C17_LABELS)]
        if not full:
            red.append("U3 no receipt body to read")
            red.append("U4 no receipt heading to read")
        else:
            head, body = full[-1]
            lines = body.split("\n")
            noq = [n for n in range(1, 12)
                   if not any(re.search(rf"\bQ{n}\b", ln) and re.search(r"\basked\b|\bNA\b", ln) for ln in lines)]
            if noq:
                red.append("U3 no asked/NA line for: " + ", ".join(f"Q{n}" for n in noq))
            lacks = [w for w in ("trigger ③", "receipt_author_role = producer") if w not in head]
            lacks += [i for i in INSTRUMENTS if i not in body]
            if lacks:
                red.append("U4 the receipt lacks: " + ", ".join(lacks))

        # U5 — the review's record
        m = re.search(r"(?m)^### 9\.57 .*$", text)
        if not m:
            red.append("U5 no section 9.57")
        else:
            nxt = re.search(r"(?m)^#{2,3} ", text[m.end():])
            sec = text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]
            lacks = [w for w in ("one start", "What it read") if w not in sec]
            if "| # |" not in sec and "no finding" not in sec:
                lacks.append("a table of findings or 'no finding'")
            if lacks:
                red.append("U5 section 9.57 lacks: " + ", ".join(lacks))

        # U6 — nothing else differs
        changed = set(n for n in run(root, "git", "diff", "--name-only", BASE).split("\n") if n)
        status = [ln for ln in run(root, "git", "status", "--porcelain").split("\n") if ln]
        untracked = set(ln[3:] for ln in status if ln.startswith("??"))
        other = sorted((changed | (untracked - {SURVEY})) - MAY_DIFFER)
        if other:
            red.append("U6 differs from BASE: " + ", ".join(other))
        if SURVEY not in untracked:
            red.append("U6 the survey folder is not untracked any more")
        p = subprocess.run(["git", "diff", "--quiet", BASE, "--", "method", ".claude"], cwd=str(root))
        if p.returncode != 0:
            red.append("U6 method/ or .claude/ differs from BASE")

        # U7 — the status
        import yaml
        reg = yaml.safe_load((root / REGISTER).read_text(encoding="utf-8"))

        def find(node):
            if isinstance(node, dict):
                if node.get("id") == "ECO-129":
                    return node
                node = list(node.values())
            if isinstance(node, list):
                for v in node:
                    r = find(v)
                    if r:
                        return r
            return None

        entry = find(reg)
        if entry is None:
            raise Unmeasurable("ECO-129 is not in the register")
        if str(entry.get("status")).strip() != "filed":
            red.append(f"U7 status is {entry.get('status')}")

        # U8 — the order's bytes
        if b"\r" in raw:
            red.append("U8 the order holds CR")
        if len(re.findall(r"(?m)^required_gates:", text)) != 1:
            red.append("U8 required_gates: is not on exactly one line")
        if re.search(r"(?m)^## 責任者と完了条件", text):
            red.append("U8 a line starts '## 責任者と完了条件'")
    except Unmeasurable as e:
        say(f"CANNOT MEASURE — {e}")
        return 2
    except Exception as e:  # a fault of this script or of what it imports is not a finding
        say(f"CANNOT MEASURE — {type(e).__name__}: {e}")
        return 2
    if red:
        for r in red:
            say("RED " + r)
        say(f"v6_rest: {len(red)} red")
        return 1
    say("v6_rest: U1-U8 hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
