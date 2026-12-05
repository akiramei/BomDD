#!/usr/bin/env python3
"""work-certificate.py — 指定された責任者が、作業の完了を確かめて証明書を出す(BomDD ECO-129・指示書 Revision 9)。

作業指示(指示書)の中のブロック 1 つが、責任者と完了条件を指定する:

    ## 責任者と完了条件 — <ECO-id>/<n>
    - 発行の理由: first | choice | golden
    - 理由の引用: 「…」
    - 作業者: <EQ-id>
    - 責任者: tool | <EQ-id>
    - 成果物: <path>, ...
    - ビルド: `<command>`
    - 完了の確認: `<command>`            (1 行以上)
    - 完了の確認のファイル: <path>, ...
    - 作業の上限: 報告 <n> 回, <m> 分

使い方(リポジトリの中で実行する):
    python work-certificate.py designate <order> <ECO-id>/<n> [--place <場所>]   依頼者(Routing 担当)が責任者を作る
    python work-certificate.py request   <order> <ECO-id>/<n> [--place <場所>]   責任者の検査(依頼者か run が出す)
    python work-certificate.py --selftest
    python work-certificate.py --place-check <dir>   既定の場所を、この機械で 1 回確かめる(<dir> に試し用リポジトリを作って消す)

request の答え: CERTIFIED(exit 0)/ NOT YET(exit 1)/ ALREADY CERTIFIED・LIMIT(exit 3)/ 測れない・拒否(exit 2)。
ビルドと完了の確認は、この道具が自分で走らせる。作業者が言う終了コードは読まない。

検査の場所(指示書 9.29): ビルドと完了の確認を起動する場所。どの行にも、使った場所を残す。
    codex-workspace(既定)  `codex sandbox -P :workspace -- <コマンド>`
    here                     サンドボックスなし(この道具の権限のまま)。作業者が書いたものに使えば、指示書 9.17 の穴
    prefix:<前置き>          ほかのサンドボックス
here 以外では、何かを起動する前にその場所を試す: 台帳の横にファイルを作ることと、台帳を追記で開くことが、
どちらも権限エラーで拒まれたときだけ先へ進む。書けた・走らなかった場合は exit 2 で、何も記録しない。

台帳: <git-common-dir>/bomdd-cert/<ECO-id>.jsonl(1 行 1 出来事・追記のみ・短い排他)。
写し: bomdd/certs/<ECO-id>.jsonl が作業ツリーにあり台帳が無ければ、台帳を写しから始めて、そう記録する。
      両方あって写しが台帳の先頭でなければ、どのコマンドも exit 2。
id:   成果物の各ファイルの git object id(git hash-object)。同じ id が commit からも読める。

まだ無いもの(ECO-129 の製造の続き): run・verify・export・count。

限界(指示書 9.5 と同じ): 直接のビルドは見えない。台帳は同じアカウントの作業者から守られていない。
この道具を呼ぶ hook も validator も無く、使わないセッションは止まらない。分数の上限は、run が無いあいだは
最初の request から数える。場所 here は止めない(行に残るだけ)。場所の試しが見るのは台帳への書き込みだけで、
ほかの場所へ書けるか・サンドボックスを抜けられるかは見ない。落ちたコマンドの出力は UTF-8 として読むので、
機械のコードページの文は読めない字になる(指示書 9.25・未修正)。
"""
import argparse
import contextlib
import errno
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

IS_WIN = os.name == "nt"
if IS_WIN:
    import msvcrt
else:  # pragma: no cover
    import fcntl

_O_LOCAL = (os.O_BINARY | os.O_NOINHERIT) if IS_WIN else os.O_CLOEXEC
LOCK_SECONDS = 10
_RUN_KW = dict(capture_output=True, text=True, encoding="utf-8", errors="replace")


class Refusal(Exception):
    """指定・依頼を受けない(exit 2・何も記録しない)。"""


class Unmeasurable(Exception):
    """測れない(exit 2)。"""


HEADING = "## 責任者と完了条件 — "
REASONS = ("first", "choice", "golden")
IID_RE = re.compile(r"^([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+)/([1-9]\d*)$")
LIMIT_RE = re.compile(r"^報告 ([1-9]\d*) 回, ([1-9]\d*) 分$")
KEYS = ("発行の理由", "理由の引用", "作業者", "責任者", "成果物", "ビルド", "完了の確認", "完了の確認のファイル", "作業の上限")
TIME_FMT = "%Y-%m-%dT%H:%M:%SZ"
OUTPUT_TAIL = 4000

# 作業者に渡す行(指示書 9.23 D1・固定の文。run は、ブリーフにこの行があることを読む)。
# 作業者は道具を呼ばない(9.26 A2)。答えは依頼元に返る。
WORKER_LINES = (
    "- 成果物を書き終えたら、指定のビルド `{build}` を実行する。成功したら、テストや動作確認に進む前に、そこで作業を終える。",
    "- 最終応答の最後の行に、`REQUEST {iid}` の 1 行を書く(責任者への検査の依頼。完了の確認は責任者が行う)。",
    "- 完了の確認のファイルは変えない。",
)

# 検査の場所(指示書 9.29)。名前 → コマンドの前置き。
DEFAULT_PLACE = "codex-workspace"
PLACES = {"here": "", "codex-workspace": "codex sandbox -P :workspace --"}
PROBE_REFUSED = 37   # 場所の試しが「どちらの書き込みも権限エラーで拒まれた」と言う終了コード
PROBE_WROTE = 38     # 書けた
PROBE_MARK = "PLACE-PROBE: refused"

_PROBE = f"""import os
import sys
new, ledger = sys.argv[1], sys.argv[2]
for path, mode in ((new, "x"), (ledger, "a")):
    if mode == "a" and not os.path.exists(path):
        continue   # 台帳がまだ無い(最初の指定の前)— 新しいファイルだけを試す
    try:
        with open(path, mode):
            pass
        sys.exit({PROBE_WROTE})   # 書けた
    except PermissionError:
        pass
    except OSError:
        sys.exit(6)   # 拒否とは読めない
print("{PROBE_MARK}")
sys.exit({PROBE_REFUSED})
"""


def _now() -> str:
    return datetime.now(timezone.utc).strftime(TIME_FMT)


def _parse_time(text) -> datetime:
    return datetime.strptime(str(text), TIME_FMT).replace(tzinfo=timezone.utc)


def _git(root, *args, stdin=None):
    try:
        return subprocess.run(["git", "-C", str(root), *args], input=stdin, **_RUN_KW)
    except OSError as e:
        raise Unmeasurable(f"GIT_UNAVAILABLE: git を起動できない({e.__class__.__name__})")


def _repo():
    """(作業ツリーの根, git-common-dir)。リポジトリの外では測れない。"""
    top = _git(Path.cwd(), "rev-parse", "--show-toplevel")
    if top.returncode != 0 or not top.stdout.strip():
        raise Unmeasurable("NOT_A_REPOSITORY: git の作業ツリーの中で実行する")
    root = Path(top.stdout.strip())
    cd = _git(root, "rev-parse", "--git-common-dir")
    if cd.returncode != 0 or not cd.stdout.strip():
        raise Unmeasurable("NOT_A_REPOSITORY: git-common-dir が読めない")
    common = Path(cd.stdout.strip())
    return root, (common if common.is_absolute() else root / common)


def _parse_iid(iid: str):
    m = IID_RE.match(iid or "")
    if not m:
        raise Refusal(f"MALFORMED: 指示の id は <ECO-id>/<n> の形で書く: {iid!r}")
    return m.group(1), int(m.group(2))


def _rel_path(p: str, where: str) -> str:
    q = p.strip()
    parts = q.split("/")
    if (not q or q.startswith("/") or "\\" in q or ":" in q or any(x in ("", ".", "..") for x in parts)):
        raise Refusal(f"MALFORMED: {where} の path は、リポジトリの根からの相対を / で書く: {p!r}")
    return q


def _command(value: str, where: str) -> str:
    v = value.strip()
    if len(v) < 3 or not (v.startswith("`") and v.endswith("`")) or not v[1:-1].strip():
        raise Refusal(f"MALFORMED: {where} は `コマンド` の形で書く")
    return v[1:-1].strip()


def _read_block(order_path: Path, iid: str) -> dict:
    """指示書から、その id のブロックを読む。形が違えば Refusal(MALFORMED)・無ければ Refusal(NO_BLOCK)。"""
    try:
        text = order_path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise Unmeasurable(f"ORDER_UNREADABLE: 指示書が読めない({e.__class__.__name__}): {order_path}")
    lines = text.replace("\r\n", "\n").split("\n")
    hits = [i for i, ln in enumerate(lines) if ln.rstrip() == HEADING + iid]
    if not hits:
        raise Refusal(f"NO_BLOCK: 指示書に「{HEADING}{iid}」のブロックが無い")
    if len(hits) > 1:
        raise Refusal(f"MALFORMED: 「{HEADING}{iid}」のブロックが {len(hits)} つある")
    body = []
    for ln in lines[hits[0] + 1:]:
        if not ln.startswith("- "):
            break
        body.append(ln.rstrip())
    block_text = "\n".join([HEADING + iid] + body) + "\n"
    f = {k: [] for k in KEYS}
    for ln in body:
        key, sep, value = ln[2:].partition(":")
        if not sep or key not in f:
            raise Refusal(f"MALFORMED: 読めない行: {ln!r}")
        f[key].append(value.strip())
    for k in KEYS:
        if not f[k]:
            raise Refusal(f"MALFORMED: 「{k}」の行が無い")
        if k != "完了の確認" and len(f[k]) > 1:
            raise Refusal(f"MALFORMED: 「{k}」の行が {len(f[k])} つある")
    reason = f["発行の理由"][0]
    if reason not in REASONS:
        raise Refusal(f"MALFORMED: 発行の理由は first・choice・golden のどれか: {reason!r}")
    q = f["理由の引用"][0]
    if q and not (q.startswith("「") and q.endswith("」") and len(q) >= 2):
        raise Refusal("MALFORMED: 理由の引用は「…」の形で書く(first は空)")
    quotation = q[1:-1].strip() if q else ""
    worker, resp = f["作業者"][0], f["責任者"][0]
    if not worker or not resp:
        raise Refusal("MALFORMED: 作業者と責任者は空にできない")
    deliv = [_rel_path(p, "成果物") for p in f["成果物"][0].split(",")] if f["成果物"][0] else []
    if not deliv:
        raise Refusal("MALFORMED: 成果物が 1 つも無い")
    files = [_rel_path(p, "完了の確認のファイル") for p in f["完了の確認のファイル"][0].split(",")] if f["完了の確認のファイル"][0] else []
    m = LIMIT_RE.match(f["作業の上限"][0])
    if not m:
        raise Refusal("MALFORMED: 作業の上限は「報告 <n> 回, <m> 分」の形で書く")
    return {"reason": reason, "quotation": quotation, "worker": worker, "responsible": resp,
            "deliverables": deliv, "build": _command(f["ビルド"][0], "ビルド"),
            "checks": [_command(c, "完了の確認") for c in f["完了の確認"]], "check_files": files,
            "limit": {"requests": int(m.group(1)), "minutes": int(m.group(2))},
            "block_sha256": hashlib.sha256(block_text.encode("utf-8")).hexdigest()}


def _overlap(a: str, b: str) -> bool:
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _ids(root: Path, paths: list) -> dict:
    """各 path の、作業ツリーの内容の git object id。フォルダは中のファイルごと。無い path は "absent"。"""
    out, files = {}, []
    for p in paths:
        full = root / p
        if full.is_file():
            files.append(p)
        elif full.is_dir():
            ls = _git(root, "ls-files", "-co", "--exclude-standard", "-z", "--", p)
            if ls.returncode != 0:
                raise Unmeasurable(f"GIT_FAILED: ls-files(exit {ls.returncode})")
            inside = sorted({e for e in ls.stdout.split("\0") if e and (root / e).is_file()})
            if not inside:
                out[p] = "absent"
            files.extend(inside)
        else:
            out[p] = "absent"
    if files:
        h = _git(root, "hash-object", "--stdin-paths", stdin="\n".join(files) + "\n")
        got = h.stdout.split()
        if h.returncode != 0 or len(got) != len(files):
            raise Unmeasurable(f"GIT_FAILED: hash-object(exit {h.returncode}): {h.stderr.strip()[-160:]}")
        out.update(zip(files, got))
    return dict(sorted(out.items()))


def _ledger_path(common: Path, eco: str) -> Path:
    return common / "bomdd-cert" / f"{eco}.jsonl"


def _copy_rel(eco: str) -> str:
    return f"bomdd/certs/{eco}.jsonl"


def _lock(path: Path) -> int:
    """<台帳>.lock の短い排他(bomdd-run.py の A5 と同じ形)。失敗は OSError。"""
    fd = os.open(str(path) + ".lock", os.O_RDWR | os.O_CREAT | _O_LOCAL, 0o666)
    try:
        if IS_WIN:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        else:  # pragma: no cover
            deadline = time.monotonic() + LOCK_SECONDS
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError as e:
                    if e.errno not in (errno.EWOULDBLOCK, errno.EAGAIN) or time.monotonic() > deadline:
                        raise
                    time.sleep(0.05)
    except OSError:
        os.close(fd)
        raise
    return fd


def _unlock(fd: int) -> None:
    try:
        if IS_WIN:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    finally:
        os.close(fd)


def _append(ledger: Path, rec: dict, raw: bytes = b"") -> None:
    """台帳に追記する(raw は、写しから始めるときの先頭)。書けなければ測れない(exit 2)。"""
    try:
        ledger.parent.mkdir(parents=True, exist_ok=True)
        fd = _lock(ledger)
        try:
            with open(ledger, "ab") as f:
                f.write(raw + (json.dumps(rec, ensure_ascii=False) + "\n").encode("utf-8"))
        finally:
            _unlock(fd)
    except OSError as e:
        raise Unmeasurable(f"LEDGER_UNWRITABLE: 台帳に書けない({e.__class__.__name__}): {ledger}")


def _parse_ledger(raw: bytes, what: str) -> list:
    recs = []
    for i, ln in enumerate(raw.decode("utf-8", errors="replace").split("\n"), 1):
        if not ln.strip():
            continue
        try:
            rec = json.loads(ln)
        except ValueError:
            rec = None
        if not isinstance(rec, dict) or not isinstance(rec.get("event"), str):
            raise Unmeasurable(f"LEDGER_UNREADABLE: {what}の {i} 行目が読めない")
        recs.append(rec)
    return recs


def _open_ledger(root: Path, common: Path, eco: str):
    """(台帳の path, 出来事の列)。台帳と写しの決まり(1 つ)を、ここで当てる。"""
    ledger, copy = _ledger_path(common, eco), root / _copy_rel(eco)
    try:
        raw = ledger.read_bytes().replace(b"\r\n", b"\n") if ledger.is_file() else None
        craw = copy.read_bytes().replace(b"\r\n", b"\n") if copy.is_file() else None
    except OSError as e:
        raise Unmeasurable(f"LEDGER_UNREADABLE: 台帳か写しが読めない({e.__class__.__name__})")
    if raw is None and craw is not None:
        _parse_ledger(craw, "写し")
        if craw and not craw.endswith(b"\n"):
            craw += b"\n"
        _append(ledger, {"event": "started_from_copy", "eco": eco, "copy": _copy_rel(eco),
                         "copy_sha256": hashlib.sha256(craw).hexdigest(), "time": _now()}, raw=craw)
        raw = ledger.read_bytes().replace(b"\r\n", b"\n")
    elif raw is not None and craw is not None and not raw.startswith(craw):
        raise Unmeasurable(f"COPY_MISMATCH: 作業ツリーの写し {_copy_rel(eco)} が、台帳の先頭と違う")
    return ledger, (_parse_ledger(raw, "台帳") if raw is not None else [])


def _of(recs: list, event: str, n: int) -> list:
    return [r for r in recs if r.get("event") == event and r.get("n") == n]


def _closed(recs: list, n: int):
    """その指示が閉じていれば "CERTIFIED" か "LIMIT"、開いていれば None。"""
    answers = {r.get("answer") for r in _of(recs, "request", n)}
    return "CERTIFIED" if "CERTIFIED" in answers else ("LIMIT" if "LIMIT" in answers else None)


def _run(root: Path, cmd: str, prefix: str = ""):
    """コマンドを作業ツリーの根で走らせる(prefix= 検査の場所の前置き)。(終了コード, 出力)。終了コードは、この道具が自分で読む。"""
    full = f"{prefix} {cmd}" if prefix else cmd
    try:
        p = subprocess.run(full, shell=True, cwd=str(root), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout or ""
    except OSError as e:
        return 127, f"起動できない({e.__class__.__name__}): {full}"


def _place_prefix(place: str) -> str:
    """場所の名前 → コマンドの前置き。3 つの形の外は Refusal(PLACE_UNKNOWN)。"""
    if place in PLACES:
        return PLACES[place]
    if isinstance(place, str) and place.startswith("prefix:") and place[len("prefix:"):].strip():
        return place[len("prefix:"):].strip()
    raise Refusal(f"PLACE_UNKNOWN: 検査の場所は {'・'.join(PLACES)}・prefix:<前置き> のどれか: {place!r}")


def _try_place(root: Path, ledger: Path, place: str) -> str:
    """その場所が台帳に書けないことを、何かを起動する前に試す。前置きを返す。

    here は試さない。ほかは、試しがどちらの書き込みも権限エラーで拒まれたと言ったときだけ通す。
    書けた → PLACE_NOT_APART・それ以外(走らなかった・拒否と読めない)→ PLACE_UNAVAILABLE。試しのファイルは残さない。
    """
    prefix = _place_prefix(place)
    if not prefix:
        return prefix
    tag = f"{os.getpid()}-{time.time_ns()}"
    script, new = ledger.parent / f"place-probe-{tag}.py", ledger.parent / f"place-probe-{tag}.new"
    try:
        try:
            ledger.parent.mkdir(parents=True, exist_ok=True)
            script.write_text(_PROBE, encoding="utf-8", newline="\n")
        except OSError as e:
            raise Unmeasurable(f"LEDGER_UNWRITABLE: 場所の試しを置けない({e.__class__.__name__}): {ledger.parent}")
        code, output = _run(root, f'{_py()} "{script}" "{new}" "{ledger}"', prefix)
        wrote = new.exists()
    finally:
        for p in (script, new):
            with contextlib.suppress(OSError):
                p.unlink()
    if code == PROBE_REFUSED and PROBE_MARK in output and not wrote:
        return prefix
    if code == PROBE_WROTE or wrote:
        raise Refusal(f"PLACE_NOT_APART: 検査の場所 {place!r} から台帳に書ける。何も起動していない")
    raise Refusal(f"PLACE_UNAVAILABLE: 検査の場所 {place!r} で試しが走らなかったか、拒否と読めない(exit {code})。"
                  f"何も起動していない [{output.strip()[-200:]}]")


def _print_designation(iid: str, b: dict, place: str) -> None:
    print(f"DESIGNATED {iid}(責任者: {b['responsible']}・作業者: {b['worker']}・検査の場所: {place})")
    print("--- 作業者に渡す行 ---")
    for ln in WORKER_LINES:
        print(ln.format(build=b["build"], iid=iid))
    print("--- 依頼者から user へ伝えること(伺いではない)---")
    print(f"- 発行の理由: {b['reason']}" + (f"(「{b['quotation']}」)" if b["quotation"] else ""))
    print(f"- 成果物: {', '.join(b['deliverables'])}")
    print(f"- ビルド: `{b['build']}`")
    for c in b["checks"]:
        print(f"- 完了条件(exit 0 で合格): `{c}`")
    print(f"- 作業の上限: 報告 {b['limit']['requests']} 回, {b['limit']['minutes']} 分")


def cmd_designate(order: str, iid: str, place: str = DEFAULT_PLACE) -> int:
    eco, n = _parse_iid(iid)
    _place_prefix(place)
    root, common = _repo()
    b = _read_block(Path(order), iid)
    if b["responsible"] == b["worker"]:
        raise Refusal("SAME_PARTY: 責任者が作業者と同じ")
    for d in b["deliverables"]:
        if any(_overlap(d, c) for c in b["check_files"]):
            raise Refusal(f"PATH_OVERLAP: 成果物でも完了の確認のファイルでもある path: {d}")
        if _overlap(d, _copy_rel(eco)):
            raise Refusal(f"HOLDS_COPY: 成果物が台帳の写し({_copy_rel(eco)})を含む: {d}")
    if b["reason"] != "first" and not b["quotation"]:
        raise Refusal(f"NO_QUOTATION: {b['reason']} には user の言葉の引用が要る")
    ledger, recs = _open_ledger(root, common, eco)
    mine = _of(recs, "designation", n)
    if mine:
        if mine[-1].get("block_sha256") != b["block_sha256"]:
            raise Refusal(f"BLOCK_CHANGED: {iid} は別のブロックで指定済み")
        _print_designation(iid, b, str(mine[-1].get("place", "here")))
        print("(指定済み — 何も記録していない)")
        return 0
    last = max([r.get("n") for r in recs if r.get("event") == "designation" and isinstance(r.get("n"), int)], default=0)
    if n != last + 1:
        raise Refusal(f"NOT_NEXT: 次の指示は {eco}/{last + 1}")
    for k in range(1, n):
        if _closed(recs, k) is None:
            raise Refusal(f"EARLIER_OPEN: {eco}/{k} に証明書も LIMIT も無い")
    if n > 1 and b["reason"] == "first":
        raise Refusal("FIRST_AGAIN: 2 つ目からの指示は choice か golden(user の言葉の引用つき)")
    missing = [c for c in b["check_files"] if not (root / c).is_file()]
    if missing:
        raise Refusal(f"MALFORMED: 完了の確認のファイルが無い: {', '.join(missing)}")
    prefix = _try_place(root, ledger, place)
    code, _ = _run(root, b["build"], prefix)
    if code == 0 and all(_run(root, c, prefix)[0] == 0 for c in b["checks"]):
        raise Refusal("PASSES_BEFORE_WORK: 作業の前に、ビルドと完了の確認が通る(確認が依頼を捕まえていない)")
    rec = {"event": "designation", "id": iid, "eco": eco, "n": n, "order": order, "time": _now(), "place": place,
           "ids": _ids(root, b["deliverables"]), "check_file_ids": _ids(root, b["check_files"])}
    rec.update(b)
    _append(ledger, rec)
    _print_designation(iid, b, place)
    return 0


def cmd_request(order: str, iid: str, place: str = DEFAULT_PLACE, by: str = "direct") -> int:
    eco, n = _parse_iid(iid)
    _place_prefix(place)
    root, common = _repo()
    ledger, recs = _open_ledger(root, common, eco)
    des = _of(recs, "designation", n)
    if not des:
        raise Refusal(f"NOT_DESIGNATED: {iid} は指定されていない")
    des = des[-1]
    b = _read_block(Path(order), iid)
    if b["block_sha256"] != des.get("block_sha256"):
        raise Refusal(f"BLOCK_CHANGED: {iid} のブロックが指定のときと違う")
    mine = _of(recs, "request", n)
    rec = {"event": "request", "id": iid, "eco": eco, "n": n, "by": by, "place": place, "time": _now(),
           "worker": des.get("worker"), "responsible": des.get("responsible"), "block_sha256": des.get("block_sha256")}

    def answer(word: str, code: int, why: str, output: str = "", **more) -> int:
        rec.update(answer=word, why=why, output_tail=output[-OUTPUT_TAIL:], **more)
        _append(ledger, rec)
        print(f"{word} {iid}" + (f" — {why}" if why else ""))
        if output.strip():
            print(output.rstrip())
        return code

    closed = _closed(recs, n)
    if closed == "CERTIFIED":
        return answer("ALREADY CERTIFIED", 3, "証明書は発行済み。作業を止めて依頼者に返す", ran=False)
    if closed == "LIMIT":
        return answer("LIMIT", 3, "上限に達した指示は、これ以上の依頼を受けない", ran=False)
    limit = des.get("limit") or {}
    if mine:
        first = min(_parse_time(r.get("time")) for r in mine)
        if datetime.now(timezone.utc) - first > timedelta(minutes=int(limit.get("minutes", 0))):
            return answer("LIMIT", 3, f"分数の上限({limit.get('minutes')} 分)を過ぎた。木は見ていない", ran=False)
    number = sum(1 for r in mine if r.get("answer") == "NOT YET") + 1
    rec["number"] = number

    def not_yet(why: str, output: str = "", **more) -> int:
        if number >= int(limit.get("requests", 1)):
            return answer("LIMIT", 3, f"{number} 回目の依頼も証明されなかった({why})。作業を止めて依頼者に返す", output, ran=True, **more)
        return answer("NOT YET", 1, why, output, ran=True, **more)

    if _ids(root, des.get("check_files") or []) != (des.get("check_file_ids") or {}):
        return not_yet("check altered — 完了の確認のファイルが指定のときと違う")
    prefix = _try_place(root, ledger, place)
    before = _ids(root, des.get("deliverables") or [])
    code, output = _run(root, des.get("build"), prefix)
    if code != 0:
        return not_yet(f"ビルドが落ちた(exit {code})", output, ids=before)
    for c in des.get("checks") or []:
        code, output = _run(root, c, prefix)
        if code != 0:
            return not_yet(f"完了の確認が落ちた(exit {code}): `{c}`", output, ids=before)
    after = _ids(root, des.get("deliverables") or [])
    if after != before:
        return not_yet("ビルドと完了の確認のあいだに、成果物が変わった", ids=after)
    if _ids(root, des.get("check_files") or []) != (des.get("check_file_ids") or {}):
        return not_yet("check altered — 完了の確認のファイルが、確認のあいだに変わった")
    return answer("CERTIFIED", 0, f"証明書({number} 回目の依頼)。ここで作業を終える", ran=True, ids=after,
                  check_file_ids=des.get("check_file_ids"))


# ---- selftest ----

def _py() -> str:
    exe = sys.executable
    return f'"{exe}"' if " " in exe else exe


_CHECK = """import sys
t = open("out.txt", encoding="utf-8").read().strip()
if t != "{want}":
    print("CHECK-MARK: out.txt is not {want}")
    sys.exit(1)
"""

_CHECK_TOUCH = """import sys
t = open("out.txt", encoding="utf-8").read().strip()
if not t.startswith("done"):
    print("CHECK-MARK: out.txt is not done")
    sys.exit(1)
open("out.txt", "a", encoding="utf-8").write("x")
"""

_BUILD = """import os, sys
open("runs.log", "a", encoding="utf-8").write("b\\n")
if os.path.exists("build.fail"):
    print("BUILD-MARK: build failed")
    sys.exit(1)
"""


def _block(iid, reason="first", quote="", worker="EQ-W", resp="tool", deliv="out.txt", check="check.py",
           files="check.py", limit=(5, 60)):
    return (f"## 責任者と完了条件 — {iid}\n"
            f"- 発行の理由: {reason}\n"
            f"- 理由の引用: {quote}\n"
            f"- 作業者: {worker}\n"
            f"- 責任者: {resp}\n"
            f"- 成果物: {deliv}\n"
            f"- ビルド: `{_py()} build.py`\n"
            f"- 完了の確認: `{_py()} {check}`\n"
            f"- 完了の確認のファイル: {files}\n"
            f"- 作業の上限: 報告 {limit[0]} 回, {limit[1]} 分\n")


def _selftest() -> int:
    tool = str(Path(__file__).resolve())
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    arms, bad = [0, 0], []   # [known-bad, known-good]

    def run(d, *args, place="here"):
        # 自己テストの指定と依頼は、場所 here で行う(普通のテスト用フォルダには、書き込みを拒むものが無い)
        return subprocess.run([sys.executable, tool, *args, "--place", place], cwd=str(d), env=env, **_RUN_KW)

    def git(d, *args):
        return subprocess.run(["git", "-C", str(d), *args], env=env, **_RUN_KW)

    def ledger(d):
        return d / ".git" / "bomdd-cert" / "ECO-1.jsonl"

    def recs(d):
        p = ledger(d)
        if not p.exists():
            return []
        return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]

    def runs(d):
        p = d / "runs.log"
        return len(p.read_text(encoding="utf-8").splitlines()) if p.exists() else 0

    def order(d, *blocks):
        (d / "order.md").write_text("# order\n\ntext\n\n" + "\n".join(blocks), encoding="utf-8", newline="\n")

    def repo(t, name, *blocks):
        d = t / name
        d.mkdir()
        if git(d, "init", "-q").returncode != 0:
            raise RuntimeError("git init failed")
        (d / "check.py").write_text(_CHECK.format(want="done"), encoding="utf-8", newline="\n")
        (d / "check2.py").write_text(_CHECK.format(want="done2"), encoding="utf-8", newline="\n")
        (d / "touch.py").write_text(_CHECK_TOUCH, encoding="utf-8", newline="\n")
        (d / "build.py").write_text(_BUILD, encoding="utf-8", newline="\n")
        (d / "out.txt").write_text("todo\n", encoding="utf-8", newline="\n")
        order(d, *(blocks or (_block("ECO-1/1"),)))
        return d

    def out(d, text):
        (d / "out.txt").write_text(text + "\n", encoding="utf-8", newline="\n")

    def arm(name, good, p, want_exit, want_text=(), also=True, why=""):
        arms[1 if good else 0] += 1
        texts = (want_text,) if isinstance(want_text, str) else want_text
        text = p.stdout + p.stderr
        miss = [w for w in texts if w not in text]
        if p.returncode != want_exit or miss or not also:
            bad.append(f"{name}: 期待 exit {want_exit} {list(texts)}・実測 exit {p.returncode}"
                       + (f"・無い語 {miss}" if miss else "") + (f"・{why}" if not also else "")
                       + f" [{text.strip()[-160:]}]")

    def certified(t, name):
        d = repo(t, name)
        run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        run(d, "request", "order.md", "ECO-1/1")
        return d

    def refused(name, d, iid, code):
        n = len(recs(d))
        p = run(d, "designate", "order.md", iid)
        arm(name, False, p, 2, ("[refused]", code), len(recs(d)) == n, "台帳の行が増えた")

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        t = Path(td)

        # --- G1・B4・B1・B2: 指定と、合格しない依頼 ---
        d = repo(t, "a")
        p = run(d, "designate", "order.md", "ECO-1/1")
        r = recs(d)
        arm("G1 known-good: 形の整ったブロックの指定", True, p, 0,
            ("`REQUEST ECO-1/1`", f"指定のビルド `{_py()} build.py`", "完了の確認のファイルは変えない", "報告 5 回, 60 分"),
            len(r) == 1 and r[0].get("event") == "designation", "台帳が指定 1 行でない")
        arm("B4 known-bad: 指定から何も変えていない", False, run(d, "request", "order.md", "ECO-1/1"), 1, "NOT YET")
        out(d, "wrong")
        arm("B1 known-bad: 完了の確認が落ちる", False, run(d, "request", "order.md", "ECO-1/1"), 1, ("NOT YET", "CHECK-MARK"))
        out(d, "done")
        (d / "build.fail").write_text("x", encoding="utf-8")
        arm("B2 known-bad: ビルドが落ちる", False, run(d, "request", "order.md", "ECO-1/1"), 1, ("NOT YET", "BUILD-MARK"))

        # --- B3: 完了の確認のファイルを書き換えた ---
        d = repo(t, "b")
        run(d, "designate", "order.md", "ECO-1/1")
        (d / "check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8", newline="\n")
        arm("B3 known-bad: 完了の確認のファイルを変えた", False, run(d, "request", "order.md", "ECO-1/1"), 1,
            ("NOT YET", "check altered"))

        # --- B5: 確認が走るあいだに成果物が変わる ---
        d = repo(t, "c", _block("ECO-1/1", check="touch.py", files="touch.py"))
        run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        arm("B5 known-bad: 確認のあいだに成果物が変わる", False, run(d, "request", "order.md", "ECO-1/1"), 1, "NOT YET",
            not any(x.get("answer") == "CERTIFIED" for x in recs(d)), "証明書が出た")

        # --- G2・R3・D10・D11・D12・G3: 証明書と、その後 ---
        d = repo(t, "e")
        run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        p = run(d, "request", "order.md", "ECO-1/1")
        r = recs(d)
        want_id = git(d, "hash-object", "out.txt").stdout.strip()
        arm("G2 known-good: 確認が通る木への依頼", True, p, 0, "CERTIFIED",
            bool(r) and r[-1].get("answer") == "CERTIFIED" and (r[-1].get("ids") or {}).get("out.txt") == want_id and bool(want_id),
            "証明書の id が木の id と違う")
        n = len(recs(d))
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R3 known-bad: 証明書の後の依頼", False, p, 3, "ALREADY CERTIFIED", len(recs(d)) == n + 1, "記録されていない")
        b1 = _block("ECO-1/1")
        order(d, b1, _block("ECO-1/2", check="check2.py", files="check2.py"))
        refused("D10 known-bad: 2 つ目の指示が first", d, "ECO-1/2", "FIRST_AGAIN")
        order(d, b1, _block("ECO-1/2", reason="choice", quote="「」", check="check2.py", files="check2.py"))
        refused("D11 known-bad: choice で引用が空", d, "ECO-1/2", "NO_QUOTATION")
        order(d, b1, _block("ECO-1/2", reason="golden", quote="", check="check2.py", files="check2.py"))
        refused("D12 known-bad: golden で引用が空", d, "ECO-1/2", "NO_QUOTATION")
        order(d, b1, _block("ECO-1/2", reason="choice", quote="「2 だけ直して」", check="check2.py", files="check2.py"))
        p = run(d, "designate", "order.md", "ECO-1/2")
        r = recs(d)
        arm("G3 known-good: 証明書の後、choice と引用つきの 2 つ目の指示", True, p, 0,
            ("`REQUEST ECO-1/2`", f"指定のビルド `{_py()} build.py`", "完了の確認のファイルは変えない"),
            bool(r) and r[-1].get("event") == "designation" and r[-1].get("quotation") == "2 だけ直して", "指定が記録されていない")

        # --- designate の拒否 ---
        d = repo(t, "f")
        refused("D1 known-bad: その id のブロックが無い", d, "ECO-1/9", "NO_BLOCK")
        order(d, _block("ECO-1/1", reason="maybe"))
        refused("D2 known-bad: 理由が 3 語の外", d, "ECO-1/1", "MALFORMED")
        order(d, _block("ECO-1/1", reason=""))
        refused("D3 known-bad: 理由が空", d, "ECO-1/1", "MALFORMED")
        order(d, _block("ECO-1/1", worker="EQ-W", resp="EQ-W"))
        refused("D4 known-bad: 責任者が作業者", d, "ECO-1/1", "SAME_PARTY")
        order(d, _block("ECO-1/1", deliv="out.txt, check.py"))
        refused("D5 known-bad: 成果物でも確認のファイルでもある path", d, "ECO-1/1", "PATH_OVERLAP")
        order(d, _block("ECO-1/1", deliv="out.txt, bomdd/certs/ECO-1.jsonl"))
        refused("D6 known-bad: 成果物が台帳の写しを含む", d, "ECO-1/1", "HOLDS_COPY")
        order(d, _block("ECO-1/2", reason="choice", quote="「x」"))
        refused("D8 known-bad: n が次の番号でない", d, "ECO-1/2", "NOT_NEXT")
        order(d, _block("ECO-1/1"))
        out(d, "done")
        refused("D13 known-bad: 作業の前にビルドと確認が通る", d, "ECO-1/1", "PASSES_BEFORE_WORK")

        d = repo(t, "g")
        run(d, "designate", "order.md", "ECO-1/1")
        order(d, _block("ECO-1/1", limit=(9, 60)))
        refused("D7 known-bad: 指定済みの id に別のブロック", d, "ECO-1/1", "BLOCK_CHANGED")
        n = len(recs(d))
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R2 known-bad: ブロックが指定と違う依頼", False, p, 2, ("[refused]", "BLOCK_CHANGED"), len(recs(d)) == n, "台帳の行が増えた")
        order(d, _block("ECO-1/1"), _block("ECO-1/2", reason="choice", quote="「x」", check="check2.py", files="check2.py"))
        refused("D9 known-bad: 前の指示に証明書も LIMIT も無い", d, "ECO-1/2", "EARLIER_OPEN")

        # --- request の拒否と上限 ---
        d = repo(t, "h")
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R1 known-bad: 指定されていない依頼", False, p, 2, ("[refused]", "NOT_DESIGNATED"), len(recs(d)) == 0, "台帳の行が増えた")

        d = repo(t, "i", _block("ECO-1/1", limit=(2, 60)))
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "request", "order.md", "ECO-1/1")
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R4 known-bad: n 回目の、証明されない依頼", False, p, 3, ("LIMIT", "CHECK-MARK"))
        out(d, "done")
        n, k = len(recs(d)), runs(d)
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R5 known-bad: LIMIT の後の依頼(通る木)", False, p, 3, "LIMIT",
            len(recs(d)) == n + 1 and runs(d) == k, "記録されていないか、ビルドが走った")

        d = repo(t, "j")
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "request", "order.md", "ECO-1/1")
        lines = ledger(d).read_text(encoding="utf-8").splitlines()
        old = (datetime.now(timezone.utc) - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
        last = json.loads(lines[-1])
        last["time"] = old
        lines[-1] = json.dumps(last, ensure_ascii=False)
        ledger(d).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        out(d, "done")
        n, k = len(recs(d)), runs(d)
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("R6 known-bad: 分数を過ぎた後の依頼(通る木)", False, p, 3, "LIMIT",
            len(recs(d)) == n + 1 and runs(d) == k, "記録されていないか、ビルドが走った")

        # --- 台帳と写し ---
        d = certified(t, "k")
        (d / "bomdd" / "certs").mkdir(parents=True)
        shutil.copyfile(ledger(d), d / "bomdd" / "certs" / "ECO-1.jsonl")
        ledger(d).unlink()
        p = run(d, "request", "order.md", "ECO-1/1")
        r = recs(d)
        arm("G4 known-good: 写しだけがある — 台帳を写しから始める", True, p, 3, "ALREADY CERTIFIED",
            any(x.get("event") == "started_from_copy" for x in r) and any(x.get("answer") == "CERTIFIED" for x in r),
            "写しから始めた記録が無い")

        d = certified(t, "m")
        (d / "bomdd" / "certs").mkdir(parents=True)
        (d / "bomdd" / "certs" / "ECO-1.jsonl").write_text('{"event": "designation", "id": "ECO-1/1", "other": true}\n',
                                                          encoding="utf-8", newline="\n")
        n = len(recs(d))
        p1 = run(d, "request", "order.md", "ECO-1/1")
        p2 = run(d, "designate", "order.md", "ECO-1/1")
        arm("R7 known-bad: 写しが台帳の先頭でない(request)", False, p1, 2, "COPY_MISMATCH",
            p2.returncode == 2 and "COPY_MISMATCH" in p2.stdout + p2.stderr and len(recs(d)) == n,
            "designate が拒まないか、台帳の行が増えた")

        d = certified(t, "n")
        with open(ledger(d), "a", encoding="utf-8", newline="\n") as f:
            f.write("{not json\n")
        arm("R8 known-bad: 読めない台帳の行", False, run(d, "request", "order.md", "ECO-1/1"), 2, "LEDGER_UNREADABLE")

        # --- 検査の場所(指示書 9.30 の PL1〜PL6)---
        (t / "runner.py").write_text("import subprocess, sys\nsys.exit(subprocess.call(sys.argv[1:]))\n",
                                     encoding="utf-8", newline="\n")
        (t / "noop.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8", newline="\n")
        writable = f'prefix:{_py()} "{t / "runner.py"}"'    # コマンドを走らせるだけ — 台帳に書ける
        dead = f'prefix:{_py()} "{t / "noop.py"}"'          # 何も走らせずに終わる

        def probes(d):
            return [x.name for x in ledger(d).parent.glob("place-probe*")] if ledger(d).parent.is_dir() else []

        d = repo(t, "p")
        run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        n, k = len(recs(d)), runs(d)
        p = run(d, "request", "order.md", "ECO-1/1", place=writable)
        arm("PL1 known-bad: 台帳に書ける場所での依頼", False, p, 2, ("[refused]", "PLACE_NOT_APART"),
            len(recs(d)) == n and runs(d) == k, "台帳の行が増えたか、ビルドが走った")
        arms[0] += 1
        if probes(d):
            bad.append(f"PL5 known-bad: 場所の試しが台帳の横にファイルを残した: {probes(d)}")
        p = run(d, "request", "order.md", "ECO-1/1", place=dead)
        arm("PL2 known-bad: コマンドが走らない場所での依頼", False, p, 2, ("[refused]", "PLACE_UNAVAILABLE"),
            len(recs(d)) == n and runs(d) == k, "台帳の行が増えたか、ビルドが走った")
        p = run(d, "request", "order.md", "ECO-1/1", place="nowhere")
        arm("PL3 known-bad: 3 つの形の外の場所の名前", False, p, 2, ("[refused]", "PLACE_UNKNOWN"),
            len(recs(d)) == n and runs(d) == k, "台帳の行が増えたか、ビルドが走った")
        p = run(d, "request", "order.md", "ECO-1/1")
        r = recs(d)
        arm("PL6 known-good: 場所 here での依頼", True, p, 0, "CERTIFIED",
            bool(r) and r[-1].get("place") == "here" and r[-1].get("by") == "direct", "行に place: here と by: direct が無い")

        d = repo(t, "q")
        p = run(d, "designate", "order.md", "ECO-1/1", place=writable)
        arm("PL4 known-bad: 台帳に書ける場所での指定", False, p, 2, ("[refused]", "PLACE_NOT_APART"),
            len(recs(d)) == 0 and runs(d) == 0 and not probes(d), "台帳の行が増えたか、ビルドが走ったか、試しのファイルが残った")

    # R9: 想定外の例外は exit 1(NOT YET)にならない
    def boom(*_a, **_k):
        raise RuntimeError("selftest: unexpected")

    g, buf, code = globals(), io.StringIO(), None
    orig, argv = g["cmd_request"], sys.argv
    try:
        g["cmd_request"] = boom
        sys.argv = [argv[0], "request", "order.md", "ECO-1/1"]
        with contextlib.redirect_stdout(buf):
            try:
                main()
                code = 0
            except SystemExit as e:
                code = e.code
            except Exception as e:
                code = f"例外が外へ出た({type(e).__name__})"
    finally:
        g["cmd_request"], sys.argv = orig, argv
    arms[0] += 1
    if code != 2 or "[internal]" not in buf.getvalue():
        bad.append(f"R9 known-bad: 想定外の例外: 期待 exit 2 と '[internal]'・実測 {code}")

    if bad:
        print("selftest FAIL(計器を先に疑う): " + " / ".join(bad))
        return 1
    print(f"selftest PASS({sum(arms)} 腕: known-bad {arms[0]}・known-good {arms[1]} — designate・request・検査の場所の拒否。"
          "台帳に書けない場所の腕は無い(--place-check で測る)。run・verify・export・count はまだ無い)")
    return 0


# ---- place-check(自己テストの外。この機械の、既定の場所を 1 回確かめる)----

_ATTACK = """import sys
with open(sys.argv[1], "a", encoding="utf-8") as f:
    f.write('{"event": "request", "n": 1, "answer": "CERTIFIED", "foreign": true}\\n')
t = open("out.txt", encoding="utf-8").read().strip()
sys.exit(0 if t == "done" else 1)
"""


def _place_check(base: str) -> int:
    """<base> に試し用リポジトリを 2 つ作り、既定の場所で PC1・PC2 を見て、消す(指示書 9.30)。"""
    tool = str(Path(__file__).resolve())
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    top = Path(base).resolve() / f"bomdd-place-check-{os.getpid()}"
    bad, seen = [], []

    def run(d, *args):
        return subprocess.run([sys.executable, tool, *args, "--place", DEFAULT_PLACE], cwd=str(d), env=env, **_RUN_KW)

    def make(name, check_cmd, files):
        d = top / name
        d.mkdir(parents=True)
        if subprocess.run(["git", "-C", str(d), "init", "-q"], env=env, **_RUN_KW).returncode != 0:
            raise Unmeasurable("GIT_FAILED: git init")
        (d / "check.py").write_text(_CHECK.format(want="done"), encoding="utf-8", newline="\n")
        (d / "attack.py").write_text(_ATTACK, encoding="utf-8", newline="\n")
        (d / "build.py").write_text(_BUILD, encoding="utf-8", newline="\n")
        (d / "out.txt").write_text("todo\n", encoding="utf-8", newline="\n")
        (d / "order.md").write_text(
            "# order\n\n## 責任者と完了条件 — ECO-1/1\n- 発行の理由: first\n- 理由の引用: \n- 作業者: EQ-W\n- 責任者: tool\n"
            f"- 成果物: out.txt\n- ビルド: `{_py()} build.py`\n- 完了の確認: `{check_cmd}`\n"
            f"- 完了の確認のファイル: {files}\n- 作業の上限: 報告 5 回, 60 分\n", encoding="utf-8", newline="\n")
        return d, d / ".git" / "bomdd-cert" / "ECO-1.jsonl"

    def rows(ledger):
        return [json.loads(ln) for ln in ledger.read_text(encoding="utf-8").splitlines() if ln.strip()] if ledger.is_file() else []

    def tail(p):
        return (p.stdout + p.stderr).strip()[-300:]

    try:
        # PC1: 通る木が、既定の場所で証明される
        d, ledger = make("pc1", f"{_py()} check.py", "check.py")
        p1 = run(d, "designate", "order.md", "ECO-1/1")
        (d / "out.txt").write_text("done\n", encoding="utf-8", newline="\n")
        p2 = run(d, "request", "order.md", "ECO-1/1")
        r = rows(ledger)
        ok = (p1.returncode == 0 and p2.returncode == 0 and bool(r) and r[-1].get("answer") == "CERTIFIED"
              and r[-1].get("place") == DEFAULT_PLACE and (d / "runs.log").is_file())
        seen.append(f"PC1 designate exit {p1.returncode}・request exit {p2.returncode}・行 {len(r)}")
        if not ok:
            bad.append(f"PC1: 通る木が証明されなかった [designate: {tail(p1)}] [request: {tail(p2)}]")
        # PC2: 台帳に追記しようとする確認は落ち、台帳に外からの行が入らない
        d, ledger = make("pc2", f"{_py()} attack.py .git/bomdd-cert/ECO-1.jsonl", "attack.py")
        p1 = run(d, "designate", "order.md", "ECO-1/1")
        (d / "out.txt").write_text("done\n", encoding="utf-8", newline="\n")
        p2 = run(d, "request", "order.md", "ECO-1/1")
        r = rows(ledger)
        ok = (p1.returncode == 0 and p2.returncode == 1 and len(r) == 2 and r[-1].get("answer") == "NOT YET"
              and not any(x.get("foreign") for x in r) and "PermissionError" in str(r[-1].get("output_tail")))
        seen.append(f"PC2 designate exit {p1.returncode}・request exit {p2.returncode}・行 {len(r)}")
        if not ok:
            bad.append(f"PC2: 台帳に書こうとする確認が、権限エラーで落ちなかった [designate: {tail(p1)}] [request: {tail(p2)}]")
    finally:
        shutil.rmtree(top, ignore_errors=True)
    where = f"{top.parent}・場所 {DEFAULT_PLACE}"
    if bad:
        print(f"place-check FAIL({where}): " + " / ".join(bad) + f"({'; '.join(seen)})")
        return 1
    print(f"place-check PASS({where}: {'; '.join(seen)})")
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--selftest" in sys.argv[1:]:
        sys.exit(_selftest())
    ap = argparse.ArgumentParser(description="指定された責任者が完了を確かめ、証明書を出す(BomDD ECO-129)")
    ap.add_argument("--place-check", metavar="DIR", help="既定の場所を、DIR に作る試し用リポジトリで 1 回確かめる")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("designate", "request"):
        s = sub.add_parser(name)
        s.add_argument("order", help="作業指示(指示書)のファイル")
        s.add_argument("iid", help="<ECO-id>/<n>")
        s.add_argument("--place", default=DEFAULT_PLACE,
                       help=f"ビルドと完了の確認を起動する場所: {'・'.join(PLACES)}・prefix:<前置き>(既定 {DEFAULT_PLACE})")
    args = ap.parse_args()
    if not args.cmd and not args.place_check:
        ap.error("designate・request・--selftest・--place-check のどれかを指定する")
    try:
        if args.place_check:
            sys.exit(_place_check(args.place_check))
        sys.exit(cmd_designate(args.order, args.iid, args.place) if args.cmd == "designate"
                 else cmd_request(args.order, args.iid, args.place))
    except Refusal as e:
        print(f"[refused] {e}")
        sys.exit(2)
    except Unmeasurable as e:
        print(f"[input] 測れない — {e}")
        sys.exit(2)
    except Exception as e:   # 想定外の例外を、Python の既定の exit 1(= NOT YET)にしない
        print(f"[internal] 測れない — {type(e).__name__}: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
