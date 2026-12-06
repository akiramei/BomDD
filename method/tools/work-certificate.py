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
    python work-certificate.py run       <order> <ECO-id>/<n> --brief <file> --last-message <file> [--place <場所>] -- <作業者のコマンド>
                                         作業者を起動し、終わったら(または分数の上限で終わらせて)検査を 1 回出す
    python work-certificate.py verify    <ECO-id> [--commit <rev>]   次の工程のために: 成果物が証明書のままかを見る(確認は走らせない)
    python work-certificate.py export    <ECO-id>                    台帳を bomdd/certs/<ECO-id>.jsonl に写す(是正の commit に入れる)
    python work-certificate.py count     <ECO-id | 台帳のファイル> [--commit <rev>]   数える(何も書かない)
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
here 以外では、ビルドと完了の確認に & | ; < > ` $( 改行 があれば受けない(シェルが先に読み、その後ろが場所の外で走る)。
そういうコマンドはスクリプトのファイルにする。

run(指示書 9.23・9.32): 作業者は自分でビルドまで行い、最終応答の最後の行 `REQUEST <id>` で終わる。道具を呼ばない。
    - 拒否と、閉じた指示への答えは、どれも作業者を起動する前に出る。
    - ブリーフは designate が出す 3 行を含むこと。作業者の標準入力になる。最終応答のファイルは、起動の前には無いこと。
    - 作業者はシェル経由で起動する。出力は台帳の横(git ディレクトリの中)の <ECO-id>-<n>.run<k>.out に入る。
    - 分数の上限(その指示の最初の run か request から数える)で、作業者と子孫を全部終わらせて LIMIT を書く。
      自分で終わったら、残したプロセスを終わらせてから、検査を 1 回出す(by: run)。依頼の行があったかは asked に残る。
    - NOT YET なら exit 1 で返る。作業者を起動し直さない。次の run は、同じ回数と分数の下の次の依頼になる。
    - 起動できずにすぐ終わった作業者は、依頼の行なしで終わった作業者と区別できず、依頼を 1 回使う(行に worker_exit が残る)。

上限と排他(指示書 9.59):
    - この道具が起動するものは、どれも上限で、子孫ごと終わらせる。request のビルドと完了の確認は、その指示の分数の残りまで
      (過ぎたら LIMIT・行の ended に、終わらせたもの)。designate が作業の前に走らせるビルドと確認は、合わせてブロックの分数まで
      (過ぎたら NOT_FINISHED_BEFORE_WORK)。場所の試しは 60 秒まで(過ぎたら PLACE_UNAVAILABLE)。
    - designate・request・run は、ECO ごとに 1 度に 1 つ。ほかの呼び出しが進んでいれば BUSY(exit 2・何も記録しない)で、待たない。
    - designate は、ほかの ECO の台帳(台帳が無ければ作業ツリーの写し)も読む。成果物を名指す指示がそこにあって、開いていれば
      OTHER_ECO_OPEN。閉じていれば、first は FIRST_AFTER_OTHER_ECO — choice か golden と引用で指定する(行に named_before)。

台帳: <git-common-dir>/bomdd-cert/<ECO-id>.jsonl(1 行 1 出来事・追記のみ・短い排他)。
写し: bomdd/certs/<ECO-id>.jsonl が作業ツリーにあり台帳が無ければ、台帳を写しから始めて、そう記録する。
      両方あって写しが台帳の先頭でなければ、どのコマンドも exit 2。
id:   成果物の各ファイルの git object id(git hash-object)。同じ id が commit からも読める。

verify(指示書 9.3・9.36): 成果物の path ごとに CERTIFIED MATCH / NO CERTIFICATE / CHANGED AFTER CERTIFICATE。
    その path を名指す最後の指示の証明書と比べる。全部が CERTIFIED MATCH のときだけ exit 0。ほかは exit 1。
    指定が 1 つも無い・台帳が無い・commit に写しが無い場合は NO LEDGER で exit 1(合格にしない)。
export: 写しはリポジトリの一部になる。落ちた出力の末尾を持つ行と、order を絶対 path で持つ行の数を出す(commit の前に読む)。
count:  指示ごとに、理由と引用・作業者と責任者・場所・run・依頼(時刻・答え・by・asked・場所)・閉じた後の依頼・
    指定から最初の依頼までの時間・依頼の間の最長・結果。ECO ごとに、証明書と次の指定のあいだの変更。
    --commit では、verify がその commit について言うことと、依頼なしで成果物が変わった指示(NOT ASKED)。

自己テストは self-conformance.py の C20c が走らせる。製品での使い方は、キットの変更管理手順(R9)と、スキル eco-fix・factory-delegate・
eco-accept に書いてある(method/templates/product-profile/)。

限界(指示書 9.5 と同じ): 直接のビルドは見えない。台帳は同じアカウントの作業者から守られていない。
この道具を呼ぶ hook も validator も無く、使わないセッションは止まらない。場所 here は止めない(行に残るだけ)。
終わらせ方は、Windows は Job Object、Linux はプロセスグループ(Linux の分岐が走ったのは、自己テストと指示書 9.59 の確認だけ)。
待っている道具そのものが殺されると、Windows は Job Object が閉じて木が終わり、Linux は道具の外の見張りが終わらせる
(グループを起動してから見張りに伝えるまでの間は、見張れない)。既定の場所(codex sandbox)の中まで上限が届くかは、測っていない。
ほかの ECO の id の決まりは、名前を変えた path・誰も確かめない引用・この機械に写しの無い台帳を止めない。
自分から Job Object やセッションを抜ける作業者は見ていない。作業者のコマンドの引数にシェルが読む字があれば、シェルが読む。場所の試しが見るのは台帳への書き込みだけで、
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
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

IS_WIN = os.name == "nt"
if IS_WIN:
    import ctypes
    import msvcrt
    from ctypes import wintypes as _wt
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
# here 以外の場所では、ビルドと完了の確認にこの字があれば受けない(シェルが先に読み、その後ろが場所の外で走る)
ESCAPES = ("&", "|", ";", "<", ">", "`", "$(", "\n", "\r")
END_WAIT_SECONDS = 10   # 作業者が残したものが終わるのを待つ上限
PROBE_SECONDS = 60      # 場所の試しを待つ上限(過ぎたら終わらせて、PLACE_UNAVAILABLE)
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


_HELD = {}   # この過程が持っている .busy(path → fd)。run は、中で request を呼ぶ


@contextlib.contextmanager
def _busy(common: Path, eco: str):
    """その ECO の指定・依頼・run を、1 度に 1 つにする(指示書 9.59): <台帳>.busy を、呼び出しが終わるまで持つ。

    ほかの呼び出しが持っていれば Refusal(BUSY)— 待たない・何も記録しない。持つのは OS の排他で、持っていた過程が
    死ねば外れる。この呼び出しが台帳のフォルダを作り、台帳ができなかったときは、ファイルもフォルダも残さない。
    """
    ledger = _ledger_path(common, eco)
    key = str(ledger) + ".busy"
    if key in _HELD:
        yield
        return
    made = not ledger.parent.exists()
    try:
        ledger.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(key, os.O_RDWR | os.O_CREAT | _O_LOCAL, 0o666)
    except OSError as e:
        raise Unmeasurable(f"LEDGER_UNWRITABLE: 台帳の横に書けない({e.__class__.__name__}): {ledger.parent}")
    try:
        if IS_WIN:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:  # pragma: no cover
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if os.fstat(fd).st_ino != os.stat(key).st_ino:   # 持つ前に、持っていた呼び出しがファイルを消した
                raise OSError(errno.EAGAIN, "busy file replaced")
    except OSError:
        os.close(fd)
        raise Refusal(f"BUSY: {eco} の指定・依頼・run が、ほかの呼び出しで進んでいる。何も記録していない")
    _HELD[key] = fd
    try:
        yield
    finally:
        del _HELD[key]
        empty = made and not ledger.exists()
        if empty and not IS_WIN:  # pragma: no cover
            with contextlib.suppress(OSError):   # 持ったまま消す(消した後に持つ呼び出しは、上の st_ino で気づく)
                os.unlink(key)
        _unlock(fd)
        if empty:
            with contextlib.suppress(OSError):
                if IS_WIN:
                    os.unlink(key)   # ほかの呼び出しが開いていれば消せず、フォルダも残る
                ledger.parent.rmdir()


def _named_elsewhere(root: Path, common: Path, eco: str, deliverables: list) -> list:
    """ほかの ECO の指示のうち、この成果物と重なる path を名指すもの(指示書 9.59)。[(指示の id, "CERTIFIED"・"LIMIT"・None)]。

    読むのは、ほかの ECO の台帳と、台帳の無い ECO の作業ツリーの写し。読むだけで、写しから台帳を始めない。
    """
    files = {}
    for folder in (root / "bomdd" / "certs", common / "bomdd-cert"):   # 台帳があれば、写しより台帳
        if folder.is_dir():
            files.update({p.stem: p for p in folder.glob("*.jsonl")})
    out = []
    for name in sorted(files):
        if name == eco or not ECO_RE.match(name):
            continue
        try:
            recs = _parse_ledger(files[name].read_bytes(), f"{name} の台帳")
        except OSError as e:
            raise Unmeasurable(f"LEDGER_UNREADABLE: {name} の台帳が読めない({e.__class__.__name__})")
        for n, d in sorted(_designations(recs).items()):
            if any(_overlap(a, str(b)) for a in deliverables for b in (d.get("deliverables") or [])):
                out.append((str(d.get("id") or f"{name}/{n}"), _closed(recs, n)))
    return out


def _run(root: Path, cmd: str, prefix: str, seconds: float):
    """コマンドを作業ツリーの根で走らせる(prefix= 検査の場所の前置き)。(終了コード, 出力, 時間で終わらせたか)。

    seconds が過ぎたら、起動したものとその子孫を全部終わらせる(作業者と同じ終わらせ方・指示書 9.59)。残りが無ければ
    起動しない。出力はファイルに取る(パイプだと、残った子孫が持つあいだ読み終わらない)。終了コードは、この道具が自分で読む。
    """
    full = f"{prefix} {cmd}" if prefix else cmd
    if seconds <= 0:
        return None, "", True
    fd, tmp = tempfile.mkstemp(prefix="bomdd-cert-", suffix=".out")
    os.close(fd)
    try:
        try:
            code, timed = _start_and_wait(full, root, None, Path(tmp), seconds)
        except OSError as e:
            return 127, f"起動できない({e.__class__.__name__}): {full}", False
        with open(tmp, "rb") as f:
            output = f.read().decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
        return code, output, timed
    finally:
        with contextlib.suppress(OSError):
            os.unlink(tmp)


def _place_prefix(place: str) -> str:
    """場所の名前 → コマンドの前置き。3 つの形の外は Refusal(PLACE_UNKNOWN)。"""
    if place in PLACES:
        return PLACES[place]
    if isinstance(place, str) and place.startswith("prefix:") and place[len("prefix:"):].strip():
        return place[len("prefix:"):].strip()
    raise Refusal(f"PLACE_UNKNOWN: 検査の場所は {'・'.join(PLACES)}・prefix:<前置き> のどれか: {place!r}")


def _try_place(root: Path, ledger: Path, place: str, cmds: list) -> str:
    """その場所で cmds を起動してよいかを、何かを起動する前に確かめる。前置きを返す。

    here は確かめない。ほかは、(1) cmds に場所の外へ出る字が無いこと(COMMAND_ESCAPES_PLACE)、
    (2) 試しがどちらの書き込みも権限エラーで拒まれたと言うこと。書けた → PLACE_NOT_APART・それ以外(走らなかった・
    拒否と読めない)→ PLACE_UNAVAILABLE。試しのファイルも、試しのために作ったフォルダも残さない。
    """
    prefix = _place_prefix(place)
    if not prefix:
        return prefix
    for c in cmds:
        hit = [x for x in ESCAPES if x in str(c)]
        if hit:
            raise Refusal(f"COMMAND_ESCAPES_PLACE: 検査の場所 {place!r} では、{hit[0]!r} を含むコマンドは受けない"
                          f"(その後ろが場所の外で走る)。スクリプトのファイルにする: {c!r}")
    made = not ledger.parent.exists()
    tag = f"{os.getpid()}-{time.time_ns()}"
    script, new = ledger.parent / f"place-probe-{tag}.py", ledger.parent / f"place-probe-{tag}.new"
    try:
        try:
            ledger.parent.mkdir(parents=True, exist_ok=True)
            script.write_text(_PROBE, encoding="utf-8", newline="\n")
        except OSError as e:
            raise Unmeasurable(f"LEDGER_UNWRITABLE: 場所の試しを置けない({e.__class__.__name__}): {ledger.parent}")
        code, output, timed = _run(root, f'{_py()} "{script}" "{new}" "{ledger}"', prefix, PROBE_SECONDS)
        wrote = new.exists()
    finally:
        for p in (script, new):
            with contextlib.suppress(OSError):
                p.unlink()
        if made:
            with contextlib.suppress(OSError):
                ledger.parent.rmdir()
    if code == PROBE_REFUSED and PROBE_MARK in output and not wrote:
        return prefix
    if code == PROBE_WROTE or wrote:
        raise Refusal(f"PLACE_NOT_APART: 検査の場所 {place!r} から台帳に書ける。何も起動していない")
    how = f"{PROBE_SECONDS} 秒で終わらなかったので終わらせた" if timed else f"exit {code}"
    raise Refusal(f"PLACE_UNAVAILABLE: 検査の場所 {place!r} で試しが走らなかったか、拒否と読めない({how})。"
                  f"何も起動していない [{output.strip()[-200:]}]")


def _worker_lines(build: str, iid: str) -> list:
    return [ln.format(build=build, iid=iid) for ln in WORKER_LINES]


def _print_designation(iid: str, b: dict, place: str, named_before=()) -> None:
    print(f"DESIGNATED {iid}(責任者: {b['responsible']}・作業者: {b['worker']}・検査の場所: {place})")
    print("--- 作業者に渡す行 ---")
    for ln in _worker_lines(b["build"], iid):
        print(ln)
    print("--- 依頼者から user へ伝えること(伺いではない)---")
    print(f"- 発行の理由: {b['reason']}" + (f"(「{b['quotation']}」)" if b["quotation"] else ""))
    print(f"- 成果物: {', '.join(b['deliverables'])}")
    for other, result in named_before or ():
        print(f"- この成果物を先に名指した、ほかの ECO の指示: {other}({result})")
    print(f"- ビルド: `{b['build']}`")
    for c in b["checks"]:
        print(f"- 完了条件(exit 0 で合格): `{c}`")
    print(f"- 作業の上限: 報告 {b['limit']['requests']} 回, {b['limit']['minutes']} 分")


def cmd_designate(order: str, iid: str, place: str = DEFAULT_PLACE) -> int:
    eco, _ = _parse_iid(iid)
    _place_prefix(place)
    with _busy(_repo()[1], eco):
        return _do_designate(order, iid, place)


def _do_designate(order: str, iid: str, place: str) -> int:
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
        _print_designation(iid, b, str(mine[-1].get("place", "here")), mine[-1].get("named_before"))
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
    elsewhere = _named_elsewhere(root, common, eco, b["deliverables"])
    still = [other for other, result in elsewhere if result is None]
    if still:
        raise Refusal(f"OTHER_ECO_OPEN: 成果物を名指す、ほかの ECO の指示 {still[0]} に、証明書も LIMIT も無い")
    if elsewhere and b["reason"] == "first":
        raise Refusal(f"FIRST_AFTER_OTHER_ECO: 成果物は {elsewhere[0][0]}({elsewhere[0][1]})がすでに名指している。"
                      "first では指定できない(choice か golden と、user の言葉の引用で指定する)")
    missing = [c for c in b["check_files"] if not (root / c).is_file()]
    if missing:
        raise Refusal(f"MALFORMED: 完了の確認のファイルが無い: {', '.join(missing)}")
    prefix = _try_place(root, ledger, place, [b["build"], *b["checks"]])
    end, passes = time.monotonic() + 60 * b["limit"]["minutes"], True
    for what, c in [("ビルド", b["build"]), *(("完了の確認", c) for c in b["checks"])]:
        code, _, timed = _run(root, c, prefix, end - time.monotonic())
        if timed:
            raise Refusal(f"NOT_FINISHED_BEFORE_WORK: 作業の前の{what}が、作業の上限の {b['limit']['minutes']} 分のうちに"
                          f"終わらなかった(終わらせた)。指定していない: `{c}`")
        if code != 0:
            passes = False
            break
    if passes:
        raise Refusal("PASSES_BEFORE_WORK: 作業の前に、ビルドと完了の確認が通る(確認が依頼を捕まえていない)")
    rec = {"event": "designation", "id": iid, "eco": eco, "n": n, "order": order, "time": _now(), "place": place,
           "ids": _ids(root, b["deliverables"]), "check_file_ids": _ids(root, b["check_files"])}
    rec.update(b)
    if elsewhere:
        rec["named_before"] = [list(x) for x in elsewhere]
    _append(ledger, rec)
    _print_designation(iid, b, place, elsewhere)
    return 0


def _first_time(recs: list, n: int):
    """分数を数え始める時刻: その指示の最初の run か最初の request の、早いほう。どちらも無ければ None。"""
    times = [_parse_time(r.get("time")) for r in recs if r.get("n") == n and r.get("event") in ("request", "run")]
    return min(times) if times else None


def _minutes_over(recs: list, des: dict, n: int) -> bool:
    first = _first_time(recs, n)
    minutes = int((des.get("limit") or {}).get("minutes", 0))
    return first is not None and datetime.now(timezone.utc) - first > timedelta(minutes=minutes)


def cmd_request(order: str, iid: str, place: str = DEFAULT_PLACE, by: str = "direct", extra: dict = None,
                ended_at_minutes: bool = False) -> int:
    """責任者の検査。by= direct(依頼者が直接)/ run。extra は run が行に足すもの。
    ended_at_minutes= run が分数の上限で作業者を終わらせた(木を見ずに LIMIT を書く)。"""
    eco, _ = _parse_iid(iid)
    _place_prefix(place)
    with _busy(_repo()[1], eco):
        return _do_request(order, iid, place, by, extra, ended_at_minutes)


def _do_request(order: str, iid: str, place: str, by: str, extra: dict, ended_at_minutes: bool) -> int:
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
    rec.update(extra or {})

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
    if ended_at_minutes:
        return answer("LIMIT", 3, f"分数の上限({limit.get('minutes')} 分)で作業者を終わらせた。木は見ていない", ran=False)
    if _minutes_over(recs, des, n):
        return answer("LIMIT", 3, f"分数の上限({limit.get('minutes')} 分)を過ぎた。木は見ていない", ran=False)
    number = sum(1 for r in mine if r.get("answer") == "NOT YET") + 1
    rec["number"] = number

    def not_yet(why: str, output: str = "", **more) -> int:
        if number >= int(limit.get("requests", 1)):
            return answer("LIMIT", 3, f"{number} 回目の依頼も証明されなかった({why})。作業を止めて依頼者に返す", output, ran=True, **more)
        return answer("NOT YET", 1, why, output, ran=True, **more)

    # ビルドと完了の確認に渡す時間: その指示の分数の残り(最初の依頼なら、この依頼から数える)。指示書 9.59
    end = (_first_time(recs, n) or _parse_time(rec["time"])) + timedelta(minutes=int(limit.get("minutes", 0)))

    def left() -> float:
        return (end - datetime.now(timezone.utc)).total_seconds()

    def over(what: str, output: str, ids: dict) -> int:
        return answer("LIMIT", 3, f"分数の上限({limit.get('minutes')} 分)で、{what}を終わらせた(残りが無ければ、起動していない)。"
                      "成果物は証明されていない", output, ran=True, ids=ids, ended=what)

    if _ids(root, des.get("check_files") or []) != (des.get("check_file_ids") or {}):
        return not_yet("check altered — 完了の確認のファイルが指定のときと違う")
    prefix = _try_place(root, ledger, place, [des.get("build"), *(des.get("checks") or [])])
    before = _ids(root, des.get("deliverables") or [])
    code, output, timed = _run(root, des.get("build"), prefix, left())
    if timed:
        return over("ビルド", output, before)
    if code != 0:
        return not_yet(f"ビルドが落ちた(exit {code})", output, ids=before)
    for c in des.get("checks") or []:
        code, output, timed = _run(root, c, prefix, left())
        if timed:
            return over(f"完了の確認 `{c}`", output, before)
        if code != 0:
            return not_yet(f"完了の確認が落ちた(exit {code}): `{c}`", output, ids=before)
    after = _ids(root, des.get("deliverables") or [])
    if after != before:
        return not_yet("ビルドと完了の確認のあいだに、成果物が変わった", ids=after)
    if _ids(root, des.get("check_files") or []) != (des.get("check_file_ids") or {}):
        return not_yet("check altered — 完了の確認のファイルが、確認のあいだに変わった")
    return answer("CERTIFIED", 0, f"証明書({number} 回目の依頼)。ここで作業を終える", ran=True, ids=after,
                  check_file_ids=des.get("check_file_ids"))


# ---- run: 作業者を起動し、終わらせ、最終応答を依頼として受ける(指示書 9.23・9.32)----

CREATE_SUSPENDED = 0x00000004

if IS_WIN:
    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    for _n, _res, _args in (
            ("CreateJobObjectW", _wt.HANDLE, [ctypes.c_void_p, _wt.LPCWSTR]),
            ("SetInformationJobObject", _wt.BOOL, [_wt.HANDLE, ctypes.c_int, ctypes.c_void_p, _wt.DWORD]),
            ("AssignProcessToJobObject", _wt.BOOL, [_wt.HANDLE, _wt.HANDLE]),
            ("TerminateJobObject", _wt.BOOL, [_wt.HANDLE, _wt.UINT]),
            ("QueryInformationJobObject", _wt.BOOL, [_wt.HANDLE, ctypes.c_int, ctypes.c_void_p, _wt.DWORD, ctypes.c_void_p]),
            ("CloseHandle", _wt.BOOL, [_wt.HANDLE]),
            ("CreateToolhelp32Snapshot", _wt.HANDLE, [_wt.DWORD, _wt.DWORD]),
            ("OpenThread", _wt.HANDLE, [_wt.DWORD, _wt.BOOL, _wt.DWORD]),
            ("ResumeThread", _wt.DWORD, [_wt.HANDLE])):
        getattr(_k32, _n).restype, getattr(_k32, _n).argtypes = _res, _args

    class _BASIC(ctypes.Structure):   # JOBOBJECT_BASIC_LIMIT_INFORMATION
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64), ("LimitFlags", _wt.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", _wt.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", _wt.DWORD), ("SchedulingClass", _wt.DWORD)]

    class _EXT(ctypes.Structure):     # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
        _fields_ = [("Basic", _BASIC), ("IoInfo", ctypes.c_uint64 * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    class _ACCT(ctypes.Structure):    # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION
        _fields_ = [("Times", ctypes.c_int64 * 4), ("TotalPageFaultCount", _wt.DWORD), ("TotalProcesses", _wt.DWORD),
                    ("ActiveProcesses", _wt.DWORD), ("TotalTerminatedProcesses", _wt.DWORD)]

    class _THREADENTRY32(ctypes.Structure):
        _fields_ = [("dwSize", _wt.DWORD), ("cntUsage", _wt.DWORD), ("th32ThreadID", _wt.DWORD), ("th32OwnerProcessID", _wt.DWORD),
                    ("tpBasePri", _wt.LONG), ("tpDeltaPri", _wt.LONG), ("dwFlags", _wt.DWORD)]

    _k32.Thread32First.restype = _k32.Thread32Next.restype = _wt.BOOL
    _k32.Thread32First.argtypes = _k32.Thread32Next.argtypes = [_wt.HANDLE, ctypes.POINTER(_THREADENTRY32)]
    _INVALID_HANDLE = ctypes.c_void_p(-1).value


def _winerr(where: str) -> OSError:
    return OSError(errno.EIO, f"{where} failed (winerror {ctypes.get_last_error()})")


def _job_new():
    """閉じると中の全プロセスが終わる Job Object(bomdd-run.py の W1 と同じ設定・名前なし)。"""
    h = _k32.CreateJobObjectW(None, None)
    if not h:
        raise _winerr("CreateJobObjectW")
    ext = _EXT()
    ext.Basic.LimitFlags = 0x00002000   # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE(breakaway は許さない)
    if not _k32.SetInformationJobObject(h, 9, ctypes.byref(ext), ctypes.sizeof(ext)):
        _k32.CloseHandle(h)
        raise _winerr("SetInformationJobObject")
    return h


def _job_resume(proc) -> None:
    """停止状態で作ったプロセスのスレッドを再開する(bomdd-run.py の S1.5 と同じ)。"""
    snap = _k32.CreateToolhelp32Snapshot(0x00000004, 0)   # TH32CS_SNAPTHREAD
    if not snap or snap == _INVALID_HANDLE:
        raise _winerr("CreateToolhelp32Snapshot")
    tids = []
    try:
        te = _THREADENTRY32()
        te.dwSize = ctypes.sizeof(te)
        ok = _k32.Thread32First(snap, ctypes.byref(te))
        while ok:
            if te.th32OwnerProcessID == proc.pid:
                tids.append(te.th32ThreadID)
            ok = _k32.Thread32Next(snap, ctypes.byref(te))
    finally:
        _k32.CloseHandle(snap)
    if not tids:
        raise OSError(errno.ESRCH, "no thread to resume")
    for tid in tids:
        th = _k32.OpenThread(0x0002, False, tid)   # THREAD_SUSPEND_RESUME
        if not th:
            raise _winerr("OpenThread")
        try:
            if _k32.ResumeThread(th) == 0xFFFFFFFF:
                raise _winerr("ResumeThread")
        finally:
            _k32.CloseHandle(th)


def _job_end(h) -> None:
    """job の中に残る全プロセスを終わらせ、居なくなるのを待ってから(上限つき)ハンドルを閉じる。"""
    try:
        _k32.TerminateJobObject(h, 1)
        deadline = time.monotonic() + END_WAIT_SECONDS
        acct = _ACCT()
        while time.monotonic() < deadline:
            if not _k32.QueryInformationJobObject(h, 1, ctypes.byref(acct), ctypes.sizeof(acct), None):
                break
            if acct.ActiveProcesses == 0:
                break
            time.sleep(0.05)
    finally:
        _k32.CloseHandle(h)


def _group_end(pgid: int, proc=None) -> None:  # pragma: no cover
    """プロセスグループに残る全プロセスを終わらせ、居なくなるのを待つ(上限つき)。

    proc= グループのリーダー。終わったリーダーは、引き取るまでグループに在ることになるので、ここで引き取る
    (引き取らないと、時間で終わらせたときに、上限いっぱいまで待つ — 指示書 9.60)。
    """
    deadline = time.monotonic() + END_WAIT_SECONDS
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            return
        if proc is not None:
            proc.poll()
        time.sleep(0.05)


# Linux で、待っている道具そのものが殺されたときに、起動したものを終わらせる見張り(指示書 9.59)。道具の外の過程で、
# 道具からのパイプを読む。グループの番号を受け取り、「done」を受け取らないままパイプが閉じたら、そのグループを終わらせる。
_WATCH = """import os, signal, sys, time
group, done = None, False
for line in sys.stdin.buffer:
    word = line.strip()
    if word == b"done":
        done = True
    elif word.isdigit():
        group = int(word)
if group and not done:
    end = time.monotonic() + 10
    while time.monotonic() < end:
        try:
            os.killpg(group, signal.SIGKILL)
        except OSError:
            break
        time.sleep(0.05)
"""


def _watch_start():  # pragma: no cover
    """見張りを、自分のセッションで起動する(起動の失敗は OSError)。"""
    return subprocess.Popen([sys.executable, "-c", _WATCH], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True)


def _watch_tell(watch, word: bytes, last: bool = False) -> None:  # pragma: no cover
    with contextlib.suppress(OSError, ValueError):
        watch.stdin.write(word + b"\n")
        watch.stdin.flush()
    if last:
        with contextlib.suppress(OSError, ValueError):
            watch.stdin.close()
        with contextlib.suppress(subprocess.TimeoutExpired):
            watch.wait(timeout=END_WAIT_SECONDS)


def _start_and_wait(cmdline: str, root: Path, brief, out_path: Path, seconds: float):
    """シェル経由で起動し、自分で終わるか seconds が過ぎるまで待つ。作業者(ブリーフが標準入力)と、ビルド・完了の確認・
    場所の試し(brief= None・標準入力はこの道具のもの)が通る。

    どちらの場合も、返る前に、起動したものとその子孫を全部終わらせる。(終了コード, 時間で終わらせたか)。
    起動の失敗は OSError。
    """
    with (open(brief, "rb") if brief else contextlib.nullcontext()) as fin, open(out_path, "wb") as fout:
        kw = dict(shell=True, cwd=str(root), stdin=fin, stdout=fout, stderr=subprocess.STDOUT)
        if IS_WIN:
            job = _job_new()
            try:
                proc = subprocess.Popen(cmdline, creationflags=CREATE_SUSPENDED, **kw)
                try:
                    if not _k32.AssignProcessToJobObject(job, int(proc._handle)):
                        raise _winerr("AssignProcessToJobObject")
                    _job_resume(proc)
                except OSError:
                    proc.kill()
                    proc.wait()
                    raise
                try:
                    code, timed = proc.wait(timeout=max(seconds, 0)), False
                except subprocess.TimeoutExpired:
                    code, timed = None, True
            finally:
                _job_end(job)
            proc.wait()
        else:  # pragma: no cover
            watch = _watch_start()
            try:
                proc = subprocess.Popen(cmdline, start_new_session=True, **kw)
                _watch_tell(watch, str(proc.pid).encode())
                try:
                    code, timed = proc.wait(timeout=max(seconds, 0)), False
                except subprocess.TimeoutExpired:
                    code, timed = None, True
                finally:
                    _group_end(proc.pid, proc)
                proc.wait()
            finally:
                _watch_tell(watch, b"done", last=True)
    return code, timed


def _read_last(path: Path, iid: str):
    """最終応答のファイル → (依頼の行があったか, ファイルの sha256)。ファイルが無ければ (False, None)。

    依頼の行(指示書 9.23 D3): 空でない最後の行がちょうど `REQUEST <id>` で、その行が 1 つだけ。
    """
    try:
        raw = path.read_bytes()
    except OSError:
        return False, None
    lines = [ln.strip() for ln in raw.decode("utf-8-sig", errors="replace").splitlines()]
    lines = [ln for ln in lines if ln]
    want = f"REQUEST {iid}"
    return bool(lines) and lines[-1] == want and lines.count(want) == 1, hashlib.sha256(raw).hexdigest()


def cmd_run(order: str, iid: str, brief: str, last_message: str, worker: list, place: str = DEFAULT_PLACE) -> int:
    eco, _ = _parse_iid(iid)
    _place_prefix(place)
    with _busy(_repo()[1], eco):
        return _do_run(order, iid, brief, last_message, worker, place)


def _do_run(order: str, iid: str, brief: str, last_message: str, worker: list, place: str) -> int:
    eco, n = _parse_iid(iid)
    _place_prefix(place)
    if not worker:
        raise Refusal("NO_WORKER: `--` の後ろに作業者のコマンドが無い")
    if shutil.which(worker[0]) is None:
        raise Refusal(f"WORKER_NOT_FOUND: 作業者のコマンドが見つからない: {worker[0]!r}")
    root, common = _repo()
    ledger, recs = _open_ledger(root, common, eco)
    des = _of(recs, "designation", n)
    if not des:
        raise Refusal(f"NOT_DESIGNATED: {iid} は指定されていない")
    des = des[-1]
    b = _read_block(Path(order), iid)
    if b["block_sha256"] != des.get("block_sha256"):
        raise Refusal(f"BLOCK_CHANGED: {iid} のブロックが指定のときと違う")
    try:
        braw = Path(brief).read_bytes()
    except OSError as e:
        raise Unmeasurable(f"BRIEF_UNREADABLE: ブリーフが読めない({e.__class__.__name__}): {brief}")
    btext = braw.decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    missing = [ln for ln in _worker_lines(b["build"], iid) if ln not in btext]
    if missing:
        raise Refusal(f"BRIEF_WITHOUT_LINES: ブリーフに、作業者に渡す行が {len(missing)} つ無い(designate が出す行をそのまま入れる): {missing[0]}")
    last = Path(last_message)
    if last.exists():
        raise Refusal(f"LAST_MESSAGE_EXISTS: 最終応答のファイルが、起動の前からある: {last_message}")
    if _closed(recs, n) is not None or _minutes_over(recs, des, n):
        return cmd_request(order, iid, place, by="run", extra={"worker_started": False})
    _try_place(root, ledger, place, [des.get("build"), *(des.get("checks") or [])])

    k = len(_of(recs, "run", n)) + 1
    cmdline = subprocess.list2cmdline(worker) if IS_WIN else shlex.join(worker)
    started = _now()
    _append(ledger, {"event": "run", "id": iid, "eco": eco, "n": n, "k": k, "time": started, "place": place,
                     "block_sha256": des.get("block_sha256"), "brief_sha256": hashlib.sha256(braw).hexdigest(),
                     "command_sha256": hashlib.sha256(cmdline.encode("utf-8")).hexdigest()})
    first = _first_time(recs, n) or _parse_time(started)
    minutes = int((des.get("limit") or {}).get("minutes", 0))
    seconds = (first + timedelta(minutes=minutes) - datetime.now(timezone.utc)).total_seconds()
    try:
        code, timed = _start_and_wait(cmdline, root, Path(brief), ledger.parent / f"{eco}-{n}.run{k}.out", seconds)
    except OSError as e:
        raise Unmeasurable(f"WORKER_NOT_STARTED: 作業者を起動できない({e})。run の行は残る(分数は数え始めている)。依頼は使っていない")
    extra = {"run": k, "worker_started": True, "worker_exit": code}
    if timed:
        return cmd_request(order, iid, place, by="run", extra=extra, ended_at_minutes=True)
    asked, sha = _read_last(last, iid)
    extra.update(asked=asked, last_message_sha256=sha)
    return cmd_request(order, iid, place, by="run", extra=extra)


# ---- verify・export・count(指示書 9.3・9.36)----

ECO_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+$")


def _parse_eco(eco: str) -> str:
    if not ECO_RE.match(eco or ""):
        raise Refusal(f"MALFORMED: ECO の id の形でない: {eco!r}")
    return eco


def _rev(root: Path, rev: str) -> str:
    p = _git(root, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")
    if p.returncode != 0 or not p.stdout.strip():
        raise Unmeasurable(f"BAD_REVISION: commit として読めない: {rev!r}")
    return p.stdout.strip()


def _ids_at(root: Path, rev: str, paths: list) -> dict:
    """その commit の中の、各 path の git object id(_ids と同じ形。無い path は "absent")。"""
    out = {}
    for p in paths:
        ls = _git(root, "ls-tree", "-r", "-z", rev, "--", p)
        if ls.returncode != 0:
            raise Unmeasurable(f"GIT_FAILED: ls-tree(exit {ls.returncode})")
        got = {}
        for e in ls.stdout.split("\0"):
            if e:
                meta, _, path = e.partition("\t")
                parts = meta.split()
                if len(parts) == 3 and parts[1] == "blob":
                    got[path] = parts[2]
        out.update(got or {p: "absent"})
    return dict(sorted(out.items()))


def _copy_at(root: Path, rev: str, eco: str):
    """その commit の中の写しの出来事の列。写しが無ければ None。"""
    p = _git(root, "show", f"{rev}:{_copy_rel(eco)}")
    if p.returncode != 0:
        return None
    return _parse_ledger(p.stdout.encode("utf-8"), "commit の写し")


def _designations(recs: list) -> dict:
    return {r.get("n"): r for r in recs if r.get("event") == "designation" and isinstance(r.get("n"), int)}


def _verify(recs: list, ids_of) -> list:
    """成果物の path(ブロックに書かれた形)ごとの判定。[(判定, path, その path を名指す最後の指示の id)]。

    名指す= 同じ path・名指されたフォルダの中の path・名指された path を含むフォルダ。確認は走らせない。
    """
    des = _designations(recs)
    out = []
    for p in sorted({q for d in des.values() for q in (d.get("deliverables") or [])}):
        n = max(k for k, d in des.items() if any(_overlap(p, q) for q in (d.get("deliverables") or [])))
        cert = [r for r in _of(recs, "request", n) if r.get("answer") == "CERTIFIED"]
        if not cert:
            out.append(("NO CERTIFICATE", p, des[n].get("id")))
            continue
        want = {k: v for k, v in (cert[-1].get("ids") or {}).items() if k == p or k.startswith(p + "/")}
        out.append(("CERTIFIED MATCH" if ids_of([p]) == want else "CHANGED AFTER CERTIFICATE", p, des[n].get("id")))
    return out


def cmd_verify(eco: str, rev: str = None) -> int:
    _parse_eco(eco)
    root, common = _repo()
    if rev:
        full = _rev(root, rev)
        recs, where = _copy_at(root, full, eco), f"commit {full[:12]}"

        def ids_of(paths):
            return _ids_at(root, full, paths)
    else:
        recs, where = _open_ledger(root, common, eco)[1], "作業ツリー"

        def ids_of(paths):
            return _ids(root, paths)
    lines = _verify(recs, ids_of) if recs else []
    if not lines:   # 「どの path も一致」は、path が 1 つも無いときにも真になる — 合格にしない
        print(f"NO LEDGER {eco} — {where}: 台帳(commit では写し)が無いか、指定が 1 つも無い")
        print(f"NOT VERIFIED {eco} — {where}")
        return 1
    for verdict, p, iid in lines:
        print(f"{verdict} {p}({iid})")
    ok = all(v == "CERTIFIED MATCH" for v, _, _ in lines)
    print(("VERIFIED" if ok else "NOT VERIFIED") + f" {eco} — {where}")
    return 0 if ok else 1


def _is_full_path(v) -> bool:
    return isinstance(v, str) and bool(os.path.isabs(v) or re.match(r"^[A-Za-z]:", v) or v.startswith(("/", "\\")))


def cmd_export(eco: str) -> int:
    _parse_eco(eco)
    root, common = _repo()
    ledger, _ = _open_ledger(root, common, eco)   # 写しが台帳の先頭でなければ、ここで COPY_MISMATCH
    if not ledger.is_file():
        raise Refusal(f"NO_LEDGER: {eco} の台帳が無い")
    raw = ledger.read_bytes().replace(b"\r\n", b"\n")
    recs = _parse_ledger(raw, "台帳")
    copy = root / _copy_rel(eco)
    try:
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(raw)
    except OSError as e:
        raise Unmeasurable(f"COPY_UNWRITABLE: 写しを書けない({e.__class__.__name__}): {_copy_rel(eco)}")
    tails = sum(1 for r in recs if str(r.get("output_tail") or "").strip())
    full = sum(1 for r in recs if _is_full_path(r.get("order")))
    print(f"EXPORTED {_copy_rel(eco)}({len(recs)} 行)")
    print(f"commit の前に読むもの(写しはリポジトリの一部になる): 落ちた出力の末尾を持つ行 {tails}・order を絶対 path で持つ行 {full}")
    return 0


def cmd_count(target: str, rev: str = None) -> int:
    """数える(何も書かない — 写しから台帳を始める決まりも通らない)。"""
    root = full = None
    if ECO_RE.match(target or ""):
        eco = target
        root, common = _repo()
        if rev:
            full = _rev(root, rev)
            recs, src = _copy_at(root, full, eco), f"commit {full[:12]} の写し"
        else:
            ledger, copy = _ledger_path(common, eco), root / _copy_rel(eco)
            f, src = (ledger, "台帳") if ledger.is_file() else ((copy, "作業ツリーの写し") if copy.is_file() else (None, "台帳"))
            try:
                recs = _parse_ledger(f.read_bytes(), src) if f else None
            except OSError as e:
                raise Unmeasurable(f"LEDGER_UNREADABLE: {src}が読めない({e.__class__.__name__})")
    else:
        try:
            recs = _parse_ledger(Path(target).read_bytes(), "台帳のファイル")
        except OSError as e:
            raise Unmeasurable(f"LEDGER_UNREADABLE: 台帳のファイルが読めない({e.__class__.__name__}): {target}")
        eco = next((str(r.get("eco")) for r in recs if r.get("eco")), Path(target).stem)
        src = "ファイル"
        if rev:
            root, _ = _repo()
            full = _rev(root, rev)
    if recs is None:
        print(f"NO LEDGER {eco} — {src}が無い")
        return 0
    des = _designations(recs)
    results = {n: _closed(recs, n) for n in des}
    print(f"COUNT {eco}({src})— 指示 {len(des)}・証明書 {sum(1 for v in results.values() if v == 'CERTIFIED')}"
          f"・LIMIT {sum(1 for v in results.values() if v == 'LIMIT')}")
    for n in sorted(des):
        d = des[n]
        quote = f"「{d.get('quotation')}」" if d.get("quotation") else ""
        print(f"{d.get('id')} 理由 {d.get('reason')}{quote}・作業者 {d.get('worker')}・責任者 {d.get('responsible')}")
        print(f"  指定 {d.get('time')} 場所 {d.get('place', '—')}")
        live, after, closed = [], 0, False
        for r in recs:
            if r.get("n") != n:
                continue
            if r.get("event") == "run":
                print(f"  run {r.get('k')} {r.get('time')} 場所 {r.get('place', '—')}")
            elif r.get("event") == "request" and closed:
                after += 1
                print(f"  (閉じた後の依頼){r.get('time')} {r.get('answer')} by {r.get('by')}")
            elif r.get("event") == "request":
                live.append(r)
                closed = r.get("answer") in ("CERTIFIED", "LIMIT")
                asked = {True: "true", False: "false"}.get(r.get("asked"), "—")
                print(f"  依頼 {r.get('number', '—')} {r.get('time')} {r.get('answer')} by {r.get('by')} asked {asked}"
                      f" 場所 {r.get('place', '—')}")
        print(f"  証明書か LIMIT の後の依頼: {after}")
        times = [_parse_time(r.get("time")) for r in live]
        if times:
            print(f"  指定から最初の依頼まで: {int((times[0] - _parse_time(d.get('time'))).total_seconds())} 秒")
        else:
            print("  指定から最初の依頼まで: 依頼なし")
        gaps = [int((b - a).total_seconds()) for a, b in zip(times, times[1:])]
        print(f"  依頼の間の最長: {max(gaps)} 秒" if gaps else "  依頼の間の最長: —")
        cert = [r for r in live if r.get("answer") == "CERTIFIED"]
        print("  結果: " + (f"CERTIFIED({cert[-1].get('number')} 回目の依頼)" if cert
                          else ("LIMIT" if results[n] == "LIMIT" else "開いている")))
    last_cert = {}
    for r in recs:
        if r.get("event") == "request" and r.get("answer") == "CERTIFIED":
            for k, v in (r.get("ids") or {}).items():
                last_cert[k] = (v, r.get("id"))
        elif r.get("event") == "designation":
            for k, v in (r.get("ids") or {}).items():
                if k in last_cert and last_cert[k][0] != v:
                    print(f"CHANGED BETWEEN CERTIFICATE AND DESIGNATION {k}({last_cert[k][1]} の証明書の後・{r.get('id')} の指定の前)")
    if rev:
        print(f"commit {full[:12]}:")
        for verdict, p, iid in _verify(recs, lambda paths: _ids_at(root, full, paths)):
            print(f"  {verdict} {p}({iid})")
        for n in sorted(des):
            d = des[n]
            if not _of(recs, "request", n) and _ids_at(root, full, d.get("deliverables") or []) != (d.get("ids") or {}):
                print(f"  NOT ASKED {d.get('id')} — 依頼が 1 つも無いのに、成果物が指定のときと違う")
    return 0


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


_CHECK_HB = """import os, sys, time
def size():
    return os.path.getsize("hb.log") if os.path.exists("hb.log") else 0
a = size()
time.sleep(0.5)
if size() != a:
    print("CHILD-ALIVE: hb.log grows while the check runs")
    sys.exit(1)
t = open("out.txt", encoding="utf-8").read().strip()
if t != "done":
    print("CHECK-MARK: out.txt is not done")
    sys.exit(1)
"""

# 指示書 9.59 の腕の、戻らないビルドと確認(自分で終わる — 直しを抜いたコピーでも、走り続けるものを残さない)。
# 引数: build | check。<名前>.flag が在れば、書き続ける子(40 秒まで)を残して、flag に書いた秒数(既定 30)は戻らない。
# check は、gate.flag が在れば gate.in を作り、gate.go ができるまで待つ(20 秒まで)。
_SLOW = """import os, subprocess, sys, time
name = sys.argv[1]
if name == "beat":
    end = time.time() + 40
    while time.time() < end:
        with open(sys.argv[2], "a") as f:
            f.write("x")
        time.sleep(0.05)
    sys.exit(0)
if os.path.exists(name + ".flag"):
    subprocess.Popen([sys.executable, os.path.abspath(__file__), "beat", name + ".log"])
    time.sleep(float(open(name + ".flag").read().strip() or 30))
    sys.exit(9)
if name == "build":
    sys.exit(0)
if os.path.exists("gate.flag"):
    open("gate.in", "a").close()
    for _ in range(400):
        if os.path.exists("gate.go"):
            break
        time.sleep(0.05)
t = open("out.txt", encoding="utf-8").read().strip()
if t != "done":
    print("CHECK-MARK: out.txt is not done")
    sys.exit(1)
"""

# 自己テストの、代役の作業者(Codex の代わり)。引数: <mode> <最終応答のファイル> [<書き続けるファイル>]
_WORKER = """import hashlib, os, subprocess, sys, time
mode, last = sys.argv[1], sys.argv[2]
me = [sys.executable, os.path.abspath(__file__)]
REQ = "REQUEST ECO-1/1"

def beat(path, seconds=None):
    end = time.time() + (seconds or 0)
    while seconds is None or time.time() < end:
        with open(path, "a") as f:
            f.write("x")
        time.sleep(0.05)

if mode == "beat40":
    beat(sys.argv[3], 40)
    sys.exit(0)
if mode == "child40":
    subprocess.Popen(me + ["beat40", "-", "kt-grandchild.log"])
    beat("kt-child.log", 40)
    sys.exit(0)

def out(text):
    with open("out.txt", "w", encoding="utf-8", newline="\\n") as f:
        f.write(text + "\\n")

def say(text):
    with open(last, "w", encoding="utf-8", newline="\\n") as f:
        f.write(text)

if mode == "beat":
    beat(sys.argv[3])
if mode == "child":
    subprocess.Popen(me + ["beat", "-", "grandchild.log"])
    beat("child.log")
brief = sys.stdin.buffer.read()
with open("started.log", "a") as f:
    f.write("s\\n")
with open("stdin.sha", "w") as f:
    f.write(hashlib.sha256(brief).hexdigest())
if mode == "pass":
    out("done")
    say("built once.\\n\\n" + REQ + "\\n")
elif mode == "fail":
    out("wrong")
    say(REQ + "\\n")
elif mode == "noline":
    out("done")
elif mode == "sentence":
    out("done")
    say("done. " + REQ + " please\\n")
elif mode == "twice":
    out("done")
    say(REQ + "\\n" + REQ + "\\n")
elif mode == "notlast":
    out("done")
    say(REQ + "\\nthanks\\n")
elif mode == "hang":
    subprocess.Popen(me + ["child", "-"])
    while True:
        time.sleep(1)
elif mode == "leave":
    subprocess.Popen(me + ["beat", "-", "hb.log"])
    for _ in range(200):
        if os.path.exists("hb.log") and os.path.getsize("hb.log") > 0:
            break
        time.sleep(0.05)
    out("done")
    say(REQ + "\\n")
elif mode == "hang40":
    subprocess.Popen(me + ["child40", "-"])
    time.sleep(40)
elif mode == "gate":
    open("w.in", "a").close()
    for _ in range(400):
        if os.path.exists("w.go"):
            break
        time.sleep(0.05)
    out("done")
    say(REQ + "\\n")
"""


def _block(iid, reason="first", quote="", worker="EQ-W", resp="tool", deliv="out.txt", check="check.py",
           files="check.py", limit=(5, 60), build="build.py"):
    return (f"## 責任者と完了条件 — {iid}\n"
            f"- 発行の理由: {reason}\n"
            f"- 理由の引用: {quote}\n"
            f"- 作業者: {worker}\n"
            f"- 責任者: {resp}\n"
            f"- 成果物: {deliv}\n"
            f"- ビルド: `{_py()} {build}`\n"
            f"- 完了の確認: `{_py()} {check}`\n"
            f"- 完了の確認のファイル: {files}\n"
            f"- 作業の上限: 報告 {limit[0]} 回, {limit[1]} 分\n")


def _selftest() -> int:
    tool = str(Path(__file__).resolve())
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    arms, bad = [0, 0], []   # [known-bad, known-good]

    def argv(args, place):
        # 自己テストの指定・依頼・run は、場所 here で行う(普通のテスト用フォルダには、書き込みを拒むものが無い)。
        # `--` の後ろは作業者のコマンドなので、--place はその前に入れる
        a = list(args)
        if a and a[0] in ("designate", "request", "run"):   # verify・export・count は --place を取らない
            cut = a.index("--") if "--" in a else len(a)
            a[cut:cut] = ["--place", place]
        return [sys.executable, tool, *a]

    def run(d, *args, place="here"):
        return subprocess.run(argv(args, place), cwd=str(d), env=env, **_RUN_KW)

    def spawn(d, *args, place="here"):
        """道具を起動して、待たない(指示書 9.59 の腕)。出力はファイルに取る。終わった時刻は ended に入る。"""
        log = d.parent / f"spawn-{d.name}-{time.time_ns()}.txt"
        f = open(log, "wb")
        p = subprocess.Popen(argv(args, place), cwd=str(d), env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
        p.log, p.logfile, p.began, p.ended = log, f, time.monotonic(), None

        def watch():
            p.wait()
            p.ended = time.monotonic()
        threading.Thread(target=watch, daemon=True).start()
        return p

    def finish(p, seconds):
        """spawn したものが終わるのを待つ(上限つき — 終わらなければ終わらせて、exit -1)。arm が読める形と、かかった秒数。"""
        try:
            code = p.wait(timeout=max(seconds, 0.1))
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            code = -1
        end = time.monotonic() + 2
        while p.ended is None and time.monotonic() < end:
            time.sleep(0.02)
        p.logfile.close()
        text = p.log.read_bytes().decode("utf-8", errors="replace")
        return subprocess.CompletedProcess(p.args, code, text, ""), (p.ended or time.monotonic()) - p.began

    def until(cond, seconds=20):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if cond():
                return True
            time.sleep(0.05)
        return False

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
        (d / "check_hb.py").write_text(_CHECK_HB, encoding="utf-8", newline="\n")
        (d / "slow.py").write_text(_SLOW, encoding="utf-8", newline="\n")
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

        # --- TL4・TL5(指示書 9.59): 上限まで待つ 2 つは、先に起動して、最後に読む ---
        slow = _block("ECO-1/1", build="slow.py build", check="slow.py check", files="slow.py", limit=(5, 1))
        (t / "sleep.py").write_text("import sys, time\ntime.sleep(90)\nsys.exit(1)\n", encoding="utf-8", newline="\n")
        tl4, tl5 = repo(t, "tl4", slow), repo(t, "tl5", slow)
        (tl4 / "check.flag").write_text("90", encoding="utf-8")
        waiting = (spawn(tl4, "designate", "order.md", "ECO-1/1"),
                   spawn(tl5, "designate", "order.md", "ECO-1/1", place=f'prefix:{_py()} "{t / "sleep.py"}"'))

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
            len(recs(d)) == 0 and runs(d) == 0 and not probes(d) and not ledger(d).parent.exists(),
            "台帳の行が増えたか、ビルドが走ったか、試しのファイルか台帳のフォルダが残った")

        d = repo(t, "s", _block("ECO-1/1", check="check.py && echo ok"))
        p = run(d, "designate", "order.md", "ECO-1/1", place=writable)
        arm("PL7 known-bad: here 以外の場所で、&& を含む確認の指定", False, p, 2, ("[refused]", "COMMAND_ESCAPES_PLACE"),
            len(recs(d)) == 0 and runs(d) == 0, "台帳の行が増えたか、ビルドが走った")
        p = run(d, "designate", "order.md", "ECO-1/1")
        arm("PL8 known-good: 同じブロックを here で指定", True, p, 0, "DESIGNATED", len(recs(d)) == 1, "台帳が指定 1 行でない")
        out(d, "done")
        n, k = len(recs(d)), runs(d)
        p = run(d, "request", "order.md", "ECO-1/1", place=writable)
        arm("PL9 known-bad: here で指定したブロックを、here 以外の場所で依頼", False, p, 2, ("[refused]", "COMMAND_ESCAPES_PLACE"),
            len(recs(d)) == n and runs(d) == k, "台帳の行が増えたか、ビルドが走った")

        # --- run(指示書 9.32 の RN1〜RN18・RG1〜RG2)。作業者は代役のスクリプト — Codex は起動しない ---
        (t / "worker.py").write_text(_WORKER, encoding="utf-8", newline="\n")
        serial = [0]

        def ready(name, *blocks):
            """指定まで済ませたリポジトリと、designate が出した行を入れたブリーフ。"""
            d = repo(t, name, *blocks)
            p = run(d, "designate", "order.md", "ECO-1/1")
            text = p.stdout.split("--- 作業者に渡す行 ---", 1)[-1].split("--- 依頼者から", 1)[0]
            (t / f"{name}-brief.md").write_text("# task\n\nwrite out.txt\n" + text, encoding="utf-8", newline="\n")
            return d

        def wrun(d, mode, brief=None, last=None, place="here", cmd=None):
            serial[0] += 1
            last = last or (t / f"{d.name}-last-{serial[0]}.txt")
            cmd = [sys.executable, str(t / "worker.py"), mode, str(last)] if cmd is None else cmd
            return run(d, "run", "order.md", "ECO-1/1", "--brief", str(brief or (t / f"{d.name}-brief.md")),
                       "--last-message", str(last), "--", *cmd, place=place)

        def started(d):
            p = d / "started.log"
            return len(p.read_text(encoding="utf-8").splitlines()) if p.exists() else 0

        def size(p):
            return p.stat().st_size if p.exists() else 0

        def backdate(d, **ago):
            lines = ledger(d).read_text(encoding="utf-8").splitlines()
            last = json.loads(lines[-1])
            last["time"] = (datetime.now(timezone.utc) - timedelta(**ago)).strftime(TIME_FMT)
            lines[-1] = json.dumps(last, ensure_ascii=False)
            ledger(d).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

        def not_started(name, d, p, code):
            arm(name, False, p, 2, code, len(recs(d)) == not_started.n and started(d) == 0, "台帳の行が増えたか、作業者が起動した")

        d = ready("ra")
        not_started.n = len(recs(d))
        (t / "bare-brief.md").write_text("# task\n\nwrite out.txt\n", encoding="utf-8", newline="\n")
        not_started("RN1 known-bad: 行の無いブリーフ", d, wrun(d, "pass", brief=t / "bare-brief.md"), ("[refused]", "BRIEF_WITHOUT_LINES"))
        (t / "stale.txt").write_text("REQUEST ECO-1/1\n", encoding="utf-8", newline="\n")
        not_started("RN2 known-bad: 起動の前からある最終応答のファイル", d, wrun(d, "pass", last=t / "stale.txt"),
                    ("[refused]", "LAST_MESSAGE_EXISTS"))
        order(d, _block("ECO-1/1", limit=(9, 60)))
        not_started("RN4 known-bad: ブロックが指定と違う run", d, wrun(d, "pass"), ("[refused]", "BLOCK_CHANGED"))
        order(d, _block("ECO-1/1"))
        not_started("RN5 known-bad: 作業者のコマンドが無い", d, wrun(d, "pass", cmd=[]), ("[refused]", "NO_WORKER"))
        not_started("RN6 known-bad: 作業者のコマンドが見つからない", d, wrun(d, "pass", cmd=["bomdd-no-such-worker-command"]),
                    ("[refused]", "WORKER_NOT_FOUND"))
        not_started("RN7 known-bad: 台帳に書ける場所での run", d, wrun(d, "pass", place=writable), ("[refused]", "PLACE_NOT_APART"))
        d0 = repo(t, "rb")
        not_started.n = 0
        not_started("RN3 known-bad: 指定されていない run", d0, wrun(d0, "pass", brief=t / "ra-brief.md"), ("[refused]", "NOT_DESIGNATED"))

        p = wrun(d, "pass")
        r = recs(d)
        row = [x for x in r if x.get("event") == "run"]
        sha = (d / "stdin.sha").read_text(encoding="utf-8").strip() if (d / "stdin.sha").exists() else ""
        arm("RG1 known-good: 木を通し、文の後に依頼の行で終わる作業者", True, p, 0, "CERTIFIED",
            bool(r) and r[-1].get("by") == "run" and r[-1].get("asked") is True and r[-1].get("place") == "here"
            and r[-1].get("worker_exit") == 0 and len(row) == 1 and bool(sha) and row[0].get("brief_sha256") == sha
            and started(d) == 1, "行が by: run・asked: true・place: here でないか、ブリーフの hash が標準入力と違う")
        n = len(recs(d))
        p = wrun(d, "pass")
        arm("RN8 known-bad: 証明書の後の run", False, p, 3, "ALREADY CERTIFIED",
            len(recs(d)) == n + 1 and recs(d)[-1].get("by") == "run" and started(d) == 1, "記録されていないか、作業者が起動した")

        d = ready("rc")
        p = wrun(d, "fail")
        arm("RN11 known-bad: 落ちる木を残して依頼する作業者", False, p, 1, ("NOT YET", "CHECK-MARK"), started(d) == 1,
            "作業者が 1 回だけ起動されていない")
        p = wrun(d, "pass")
        r = recs(d)
        arm("RG2 known-good: NOT YET の後の 2 回目の run", True, p, 0, "CERTIFIED",
            bool(r) and r[-1].get("number") == 2 and r[-1].get("by") == "run" and started(d) == 2, "2 回目の依頼として証明されていない")

        d = ready("rd", _block("ECO-1/1", limit=(2, 60)))
        wrun(d, "fail")
        p = wrun(d, "fail")
        arm("RN12 known-bad: n 回目の、証明されない run", False, p, 3, ("LIMIT", "CHECK-MARK"), started(d) == 2, "作業者が 2 回起動されていない")
        out(d, "done")   # 木を通る形にしてから — 落ちる木のままだと、閉じた指示の戻りが無くても回数で LIMIT になる(指示書 9.39・9.40)
        n = len(recs(d))
        p = wrun(d, "pass")
        arm("RN9 known-bad: LIMIT の後の run", False, p, 3, "LIMIT",
            len(recs(d)) == n + 1 and recs(d)[-1].get("by") == "run" and started(d) == 2, "記録されていないか、作業者が起動した")

        d = ready("re")
        run(d, "request", "order.md", "ECO-1/1")
        backdate(d, hours=2)
        n = len(recs(d))
        p = wrun(d, "pass")
        arm("RN10 known-bad: 分数を過ぎた後の run(通る木を作る作業者)", False, p, 3, "LIMIT",
            len(recs(d)) == n + 1 and recs(d)[-1].get("by") == "run" and started(d) == 0, "記録されていないか、作業者が起動した")

        for name, mode, what in (("RN13", "noline", "最終応答が無い"), ("RN14", "sentence", "依頼の行が文の中"),
                                 ("RN15", "twice", "依頼の行が 2 つ"), ("RN16", "notlast", "依頼の行が最後でない")):
            d = ready("rf-" + mode)
            p = wrun(d, mode)
            r = recs(d)
            arm(f"{name} known-bad: {what}", False, p, 0, "CERTIFIED",
                bool(r) and r[-1].get("asked") is False and r[-1].get("by") == "run", "行が asked: false でない")

        d = ready("rg", _block("ECO-1/1", limit=(5, 1)))
        run(d, "request", "order.md", "ECO-1/1")
        backdate(d, seconds=54)
        p = wrun(d, "hang")
        r = recs(d)
        logs = [d / "child.log", d / "grandchild.log"]
        alive = [size(x) for x in logs]
        time.sleep(0.6)
        arm("RN17 known-bad: 戻らない作業者(子と孫つき)", False, p, 3, "LIMIT",
            bool(r) and r[-1].get("by") == "run" and r[-1].get("ran") is False and all(a > 0 for a in alive)
            and [size(x) for x in logs] == alive,
            f"子か孫が書いていない(生きていなかった)か、run が返った後も書いている: {alive} → {[size(x) for x in logs]}")

        d = ready("rh", _block("ECO-1/1", check="check_hb.py", files="check_hb.py"))
        p = wrun(d, "leave")
        arm("RN18 known-bad: 子を残して終わる作業者", False, p, 0, "CERTIFIED", size(d / "hb.log") > 0,
            "残された子が書いていない(生きていなかった)")

        # --- run の拒否のうち、腕が無かったもの(指示書 9.36 の RN19〜RN22)---
        d = ready("ri", _block("ECO-1/1", check="check.py && echo ok"))
        not_started.n = len(recs(d))
        not_started("RN19 known-bad: 場所の外へ出る確認での run", d, wrun(d, "pass", place=writable),
                    ("[refused]", "COMMAND_ESCAPES_PLACE"))
        d = ready("rj")
        not_started.n = len(recs(d))
        not_started("RN20 known-bad: 3 つの形の外の場所での run", d, wrun(d, "pass", place="nowhere"), ("[refused]", "PLACE_UNKNOWN"))
        not_started("RN21 known-bad: コマンドが走らない場所での run", d, wrun(d, "pass", place=dead), ("[refused]", "PLACE_UNAVAILABLE"))
        not_started("RN22 known-bad: 読めないブリーフ", d, wrun(d, "pass", brief=t / "no-such-brief.md"), ("[input]", "BRIEF_UNREADABLE"))

        # --- 道具が起動するものの上限(指示書 9.59 の TL1〜TL3。TL4・TL5 は最後に読む)---
        def ended_at_minutes(label, name, flag, what):
            d = repo(t, name, slow)
            run(d, "designate", "order.md", "ECO-1/1")
            run(d, "request", "order.md", "ECO-1/1")   # NOT YET — ここから分数を数える
            backdate(d, seconds=54)
            out(d, "done")
            (d / f"{flag}.flag").write_text("30", encoding="utf-8")
            t0 = time.monotonic()
            p = run(d, "request", "order.md", "ECO-1/1")
            took, r, a = time.monotonic() - t0, recs(d), size(d / f"{flag}.log")
            time.sleep(0.6)
            arm(label, False, p, 3, ("LIMIT", "終わらせた"),
                took < 20 and bool(r) and r[-1].get("ran") is True and what in str(r[-1].get("ended")) and a > 0
                and size(d / f"{flag}.log") == a,
                f"{took:.0f} 秒かかったか、行に ran・ended が無いか、子が書いていない・返った後も書いている: {a} → {size(d / f'{flag}.log')}")

        ended_at_minutes("TL1 known-bad: 戻らない完了の確認(子つき)— 分数の上限で終わらせる", "tl1", "check", "完了の確認")
        ended_at_minutes("TL2 known-bad: 戻らないビルド(子つき)— 分数の上限で終わらせる", "tl2", "build", "ビルド")
        d = repo(t, "tl3", slow)
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "request", "order.md", "ECO-1/1")
        backdate(d, seconds=50)
        out(d, "done")
        arm("TL3 known-good: 分数の残りのうちに終わる確認", True, run(d, "request", "order.md", "ECO-1/1"), 0, "CERTIFIED")

        # --- 1 度に 1 つの呼び出し(指示書 9.59 の BZ1〜BZ4)---
        d = repo(t, "bz1", _block("ECO-1/1", build="slow.py build", check="slow.py check", files="slow.py"))
        run(d, "designate", "order.md", "ECO-1/1")
        out(d, "done")
        (d / "gate.flag").write_text("", encoding="utf-8")
        first = spawn(d, "request", "order.md", "ECO-1/1")
        inside = until(lambda: (d / "gate.in").exists())
        n = len(recs(d))
        p = run(d, "request", "order.md", "ECO-1/1")
        arm("BZ1 known-bad: 依頼が確認を待つあいだの、同じ指示へのもう 1 つの依頼", False, p, 2, ("[refused]", "BUSY"),
            inside and len(recs(d)) == n, "先の依頼が確認に入っていないか、台帳の行が増えた")
        p = run(d, "designate", "order.md", "ECO-1/1")
        arm("BZ2 known-bad: 依頼が確認を待つあいだの指定", False, p, 2, ("[refused]", "BUSY"), len(recs(d)) == n, "台帳の行が増えた")
        (d / "gate.go").write_text("", encoding="utf-8")
        p1, _ = finish(first, 60)
        p = run(d, "request", "order.md", "ECO-1/1")
        r = recs(d)
        arm("BZ4 known-good: 先の呼び出しが終わった後の依頼", True, p, 3, "ALREADY CERTIFIED",
            p1.returncode == 0 and sum(1 for x in r if x.get("answer") == "CERTIFIED") == 1,
            f"先の依頼が exit {p1.returncode} か、証明書が 1 つでない")

        d = ready("bz3")
        serial[0] += 1
        last = t / f"bz3-last-{serial[0]}.txt"
        first = spawn(d, "run", "order.md", "ECO-1/1", "--brief", str(t / "bz3-brief.md"), "--last-message", str(last),
                      "--", sys.executable, str(t / "worker.py"), "gate", str(last))
        inside = until(lambda: (d / "w.in").exists())
        n = len(recs(d))
        p = wrun(d, "pass")
        (d / "w.go").write_text("", encoding="utf-8")
        p1, _ = finish(first, 60)
        arm("BZ3 known-bad: run が作業者を待つあいだの、もう 1 つの run", False, p, 2, ("[refused]", "BUSY"),
            inside and started(d) == 1 and p1.returncode == 0 and len(recs(d)) == n + 1,
            f"作業者が {started(d)} 回起動したか、先の run が exit {p1.returncode} か、台帳の行が先の run の 1 行でない")

        # --- ほかの ECO の id(指示書 9.59 の OE1〜OE7)---
        def recs2(d):
            p = ledger(d).with_name("ECO-2.jsonl")
            return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()] if p.exists() else []

        b1 = _block("ECO-1/1")
        first2 = _block("ECO-2/1", check="check2.py", files="check2.py")
        choice2 = _block("ECO-2/1", reason="choice", quote="「2 だけ直して」", check="check2.py", files="check2.py")

        d = certified(t, "oe1")
        order(d, b1, first2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        arm("OE1 known-bad: ほかの ECO が証明した成果物への first", False, p, 2, ("[refused]", "FIRST_AFTER_OTHER_ECO", "ECO-1/1"),
            not recs2(d), "ECO-2 の台帳に行ができた")
        order(d, b1, choice2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        r = recs2(d)
        arm("OE2 known-good: ほかの ECO が証明した成果物への、choice と引用つきの指定", True, p, 0,
            ("DESIGNATED ECO-2/1", "ほかの ECO の指示: ECO-1/1(CERTIFIED)"),
            len(r) == 1 and r[0].get("named_before") == [["ECO-1/1", "CERTIFIED"]], "行が named_before を持たない")

        d = repo(t, "oe3")
        run(d, "designate", "order.md", "ECO-1/1")
        order(d, b1, choice2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        arm("OE3 known-bad: ほかの ECO の開いた指示が名指す成果物(choice と引用つき)", False, p, 2, ("[refused]", "OTHER_ECO_OPEN", "ECO-1/1"),
            not recs2(d), "ECO-2 の台帳に行ができた")
        order(d, b1, _block("ECO-2/1", deliv="out2.txt", check="check2.py", files="check2.py"))
        p = run(d, "designate", "order.md", "ECO-2/1")
        r = recs2(d)
        arm("OE4 known-good: ほかの ECO が名指していない成果物への first", True, p, 0, "DESIGNATED ECO-2/1",
            len(r) == 1 and "named_before" not in r[0], "行が 1 つでないか、named_before を持つ")

        d = certified(t, "oe5")
        run(d, "export", "ECO-1")
        shutil.rmtree(ledger(d).parent)
        order(d, b1, first2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        arm("OE5 known-bad: ほかの ECO の写しだけがある(台帳なし)成果物への first", False, p, 2, ("[refused]", "FIRST_AFTER_OTHER_ECO"),
            not ledger(d).parent.exists(), "台帳のフォルダができた(写しから台帳を始めたか、.busy が残った)")

        d = certified(t, "oe6")
        with open(ledger(d), "a", encoding="utf-8", newline="\n") as f:
            f.write("{not json\n")
        order(d, b1, choice2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        arm("OE6 known-bad: 読めない、ほかの ECO の台帳", False, p, 2, ("[input]", "LEDGER_UNREADABLE"), not recs2(d), "ECO-2 の台帳に行ができた")

        once = _block("ECO-1/1", limit=(1, 60))
        d = repo(t, "oe7", once)
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "request", "order.md", "ECO-1/1")   # 1 回目で LIMIT
        order(d, once, first2)
        p = run(d, "designate", "order.md", "ECO-2/1")
        r = recs(d)
        arm("OE7 known-bad: ほかの ECO が LIMIT で閉じた成果物への first", False, p, 2, ("[refused]", "FIRST_AFTER_OTHER_ECO", "LIMIT"),
            bool(r) and r[-1].get("answer") == "LIMIT" and not recs2(d), "ECO-1 が LIMIT で閉じていないか、ECO-2 の台帳に行ができた")

        # --- 待っている道具が殺された(指示書 9.59 の KT1・KT2)---
        d = ready("kt1")
        serial[0] += 1
        last = t / f"kt1-last-{serial[0]}.txt"
        first = spawn(d, "run", "order.md", "ECO-1/1", "--brief", str(t / "kt1-brief.md"), "--last-message", str(last),
                      "--", sys.executable, str(t / "worker.py"), "hang40", str(last))
        logs = [d / "kt-child.log", d / "kt-grandchild.log"]
        wrote = until(lambda: all(size(x) >= 3 for x in logs))
        first.kill()
        finish(first, 10)
        time.sleep(2.0)
        alive = [size(x) for x in logs]
        time.sleep(0.6)
        arms[0] += 1
        if not wrote or [size(x) for x in logs] != alive:
            bad.append("KT1 known-bad: 待っている道具が殺された — 子か孫が書いていなかったか、2 秒後も書いている: "
                       f"{alive} → {[size(x) for x in logs]}")
        p = run(d, "request", "order.md", "ECO-1/1")
        r = recs(d)
        arm("KT2 known-good: 殺された run の後の依頼", True, p, 1, "NOT YET",
            [x.get("event") for x in r] == ["designation", "run", "request"], "台帳が 指定・run・依頼 の 3 行でない")

        # --- verify・export・count(指示書 9.36 の VF1〜VF10・EX1〜EX5・CT1〜CT11)---
        def commit(d):
            # 試し用リポジトリだけの、使い捨ての名前と署名なし(CI には git の名前が無い — ECO-020)
            git(d, "add", "-A")
            p = git(d, "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "-q", "-m", "selftest")
            if p.returncode != 0:
                raise RuntimeError("git commit failed: " + (p.stdout + p.stderr)[-200:])
            return git(d, "rev-parse", "HEAD").stdout.strip()

        def lbytes(d):
            return ledger(d).read_bytes() if ledger(d).exists() else None

        def copy_of(d):
            return d / "bomdd" / "certs" / "ECO-1.jsonl"

        two = (_block("ECO-1/1"), _block("ECO-1/2", reason="choice", quote="「2 だけ直して」", check="check2.py", files="check2.py"))

        d = certified(t, "va")
        arm("VF1 known-good: 証明書の後の verify", True, run(d, "verify", "ECO-1"), 0, ("CERTIFIED MATCH out.txt", "VERIFIED ECO-1"))
        out(d, "changed")
        arm("VF2 known-bad: 証明書の後に成果物を変えた", False, run(d, "verify", "ECO-1"), 1,
            ("CHANGED AFTER CERTIFICATE out.txt", "NOT VERIFIED"))

        d = repo(t, "vb")
        arm("VF4 known-bad: 指定が 1 つも無い verify", False, run(d, "verify", "ECO-1"), 1, ("NO LEDGER", "NOT VERIFIED"),
            not ledger(d).exists(), "台帳ができた")
        run(d, "designate", "order.md", "ECO-1/1")
        arm("VF3 known-bad: 指定だけで証明書が無い", False, run(d, "verify", "ECO-1"), 1, ("NO CERTIFICATE out.txt", "NOT VERIFIED"))

        a = certified(t, "vc")
        d = repo(t, "vd")
        (d / "out.txt").write_text("done\n\n", encoding="utf-8", newline="\n")   # 確認は通る内容で、id は違う
        ledger(d).parent.mkdir(parents=True)
        shutil.copyfile(ledger(a), ledger(d))
        arm("VF5 known-bad: 別の木の台帳を置いた", False, run(d, "verify", "ECO-1"), 1, ("CHANGED AFTER CERTIFICATE out.txt", "NOT VERIFIED"))

        d = certified(t, "ve")
        p = run(d, "export", "ECO-1")
        arm("EX1 known-good: 証明書の後の export", True, p, 0, ("EXPORTED bomdd/certs/ECO-1.jsonl", "落ちた出力の末尾を持つ行 0"),
            copy_of(d).is_file() and copy_of(d).read_bytes() == lbytes(d), "写しが台帳と違う")
        good = commit(d)
        before = lbytes(d)
        p = run(d, "verify", "ECO-1", "--commit", good)
        arm("VF6 known-good: 証明された木と写しの commit への verify --commit", True, p, 0, ("CERTIFIED MATCH out.txt", "VERIFIED ECO-1"),
            lbytes(d) == before, "台帳が変わった")
        p = run(d, "count", "ECO-1", "--commit", good)
        arm("CT5 known-good: 証明された木の commit を数える", True, p, 0, ("COUNT ECO-1", "CERTIFIED MATCH out.txt"),
            "CHANGED" not in p.stdout and "NOT ASKED" not in p.stdout, "変わった・依頼なしと報告された")
        out(d, "changed")
        other = commit(d)
        out(d, "done")
        p = run(d, "verify", "ECO-1", "--commit", other)
        arm("VF7 known-bad: 成果物が違う commit への verify --commit(作業ツリーは証明のまま)", False, p, 1,
            ("CHANGED AFTER CERTIFICATE out.txt", "NOT VERIFIED"), run(d, "verify", "ECO-1").returncode == 0,
            "作業ツリーの verify が通らない")
        arm("CT4 known-bad: 成果物が違う commit を数える", False, run(d, "count", "ECO-1", "--commit", other), 0,
            ("COUNT ECO-1", "CHANGED AFTER CERTIFICATE out.txt"))
        arm("VF10 known-bad: 無い revision", False, run(d, "verify", "ECO-1", "--commit", "no-such-revision"), 2,
            ("[input]", "BAD_REVISION"))
        run(d, "request", "order.md", "ECO-1/1")   # 台帳に 1 行増える(ALREADY CERTIFIED)
        p = run(d, "export", "ECO-1")
        arm("EX4 known-good: 行が増えた後の、もう一度の export", True, p, 0, "EXPORTED bomdd/certs/ECO-1.jsonl",
            len(recs(d)) == 3 and copy_of(d).read_bytes() == lbytes(d), "写しが台帳と違う")

        d = certified(t, "vf")
        arm("VF8 known-bad: 写しの無い commit への verify --commit", False, run(d, "verify", "ECO-1", "--commit", commit(d)), 1,
            ("NO LEDGER", "NOT VERIFIED"))

        d = certified(t, "vg")
        order(d, *two)
        run(d, "designate", "order.md", "ECO-1/2")
        arm("VF9 known-bad: 同じ path を名指す後の指示が、指定だけで証明書が無い", False, run(d, "verify", "ECO-1"), 1,
            ("NO CERTIFICATE out.txt(ECO-1/2)", "NOT VERIFIED"))

        d = repo(t, "xa")
        arm("EX2 known-bad: 台帳の無い export", False, run(d, "export", "ECO-1"), 2, ("[refused]", "NO_LEDGER"),
            not copy_of(d).exists(), "写しができた")

        d = certified(t, "xb")
        copy_of(d).parent.mkdir(parents=True)
        copy_of(d).write_text('{"event": "designation", "id": "ECO-1/1", "other": true}\n', encoding="utf-8", newline="\n")
        before = copy_of(d).read_bytes()
        arm("EX3 known-bad: 写しが台帳の先頭でない export", False, run(d, "export", "ECO-1"), 2, "COPY_MISMATCH",
            copy_of(d).read_bytes() == before, "写しが変わった")

        d = repo(t, "xc")
        full = str(d / "order.md")
        run(d, "designate", full, "ECO-1/1")
        out(d, "wrong")
        run(d, "request", full, "ECO-1/1")
        arm("EX5 known-bad: 落ちた出力と、絶対 path の order を持つ台帳の export", False, run(d, "export", "ECO-1"), 0,
            ("落ちた出力の末尾を持つ行 1", "order を絶対 path で持つ行 1"))

        d = ready("ca")
        run(d, "request", "order.md", "ECO-1/1")   # NOT YET(何も変えていない)
        wrun(d, "pass")                            # 証明書(2 回目の依頼・by run)
        run(d, "request", "order.md", "ECO-1/1")   # ALREADY CERTIFIED
        order(d, *two)
        run(d, "designate", "order.md", "ECO-1/2")
        rows = recs(d)
        shape = [x.get("event") for x in rows] == ["designation", "request", "run", "request", "request", "designation"]
        for x, sec in zip(rows, (0, 120, 130, 420, 430, 500)):   # 時刻は試し用の台帳に置く(壁の時計で測らない)
            x["time"] = (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=sec)).strftime(TIME_FMT)
        if shape:
            rows[3]["place"] = "codex-workspace"
        ledger(d).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8", newline="\n")
        before = lbytes(d)
        p = run(d, "count", "ECO-1")
        arm("CT1 known-good: 直接の NOT YET・run の証明書・証明書の後の依頼・2 つ目の指示を数える", True, p, 0,
            ("COUNT ECO-1", "理由 first", "理由 choice「2 だけ直して」", "NOT YET by direct", "CERTIFIED by run asked true 場所 codex-workspace",
             "場所 here", "run 1 ", "証明書か LIMIT の後の依頼: 1", "指定から最初の依頼まで: 120 秒", "依頼の間の最長: 300 秒",
             "結果: CERTIFIED(2 回目の依頼)"),
            shape and lbytes(d) == before, "台帳の形が想定と違うか、台帳が変わった")
        arms[1] += 1
        if not ("ECO-1/2 理由 choice" in p.stdout and "結果: 開いている" in p.stdout and "CHANGED BETWEEN" not in p.stdout):
            bad.append("CT3 known-good: 2 つ目の指示が出ていないか、証明書と指定のあいだの変更が報告された")

        d = certified(t, "cb")
        out(d, "edited")
        order(d, *two)
        run(d, "designate", "order.md", "ECO-1/2")
        arm("CT2 known-bad: 証明書と次の指定のあいだの編集", False, run(d, "count", "ECO-1"), 0,
            ("COUNT ECO-1", "CHANGED BETWEEN CERTIFICATE AND DESIGNATION out.txt"))

        d = repo(t, "cc")
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "export", "ECO-1")
        out(d, "done")
        arm("CT6 known-bad: 依頼なしで成果物が変わった commit", False, run(d, "count", "ECO-1", "--commit", commit(d)), 0,
            ("COUNT ECO-1", "NOT ASKED ECO-1/1", "指定から最初の依頼まで: 依頼なし"))

        d = repo(t, "cd")
        arm("CT7 known-bad: 台帳の無い ECO を数える", False, run(d, "count", "ECO-1"), 0, "NO LEDGER ECO-1",
            not ledger(d).exists(), "台帳ができた")

        d = repo(t, "ce", _block("ECO-1/1", limit=(1, 60)))
        run(d, "designate", "order.md", "ECO-1/1")
        run(d, "request", "order.md", "ECO-1/1")
        arm("CT8 known-bad: 上限で終わった指示", False, run(d, "count", "ECO-1"), 0, ("COUNT ECO-1", "LIMIT 1", "結果: LIMIT"))

        (t / "garbage.jsonl").write_text("{not json\n", encoding="utf-8", newline="\n")
        arm("CT9 known-bad: 台帳でないファイル", False, run(d, "count", str(t / "garbage.jsonl")), 2, ("[input]", "LEDGER_UNREADABLE"))

        arm("CT10 known-bad: 依頼の行なしで終わった作業者の run", False, run(t / "rf-noline", "count", "ECO-1"), 0,
            ("COUNT ECO-1", "by run asked false"))

        d = certified(t, "cf")
        copy_of(d).parent.mkdir(parents=True)
        shutil.copyfile(ledger(d), copy_of(d))
        ledger(d).unlink()
        arm("CT11 known-good: 作業ツリーの写しだけがある — 写しから数え、台帳を作らない", True, run(d, "count", "ECO-1"), 0,
            ("COUNT ECO-1(作業ツリーの写し)", "結果: CERTIFIED(1 回目の依頼)"), not ledger(d).exists(), "台帳ができた")

        # --- TL4・TL5 を読む(先頭で起動した 2 つ。自己テストがそれより短ければ、ここで待つ)---
        p, took = finish(waiting[0], 150 - (time.monotonic() - waiting[0].began))
        arm("TL4 known-bad: 作業の前の確認が戻らない指定 — ブロックの分数で終わらせて拒む", False, p, 2,
            ("[refused]", "NOT_FINISHED_BEFORE_WORK"), took < 80 and not recs(tl4), f"{took:.0f} 秒かかったか、台帳に行ができた")
        p, took = finish(waiting[1], 150 - (time.monotonic() - waiting[1].began))
        arm("TL5 known-bad: 試しが戻らない場所での指定 — 60 秒で終わらせて拒む", False, p, 2, ("[refused]", "PLACE_UNAVAILABLE"),
            took < 80 and not recs(tl5) and not probes(tl5) and not ledger(tl5).parent.exists(),
            f"{took:.0f} 秒かかったか、台帳の行・試しのファイル・台帳のフォルダが残った")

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
    print(f"selftest PASS({sum(arms)} 腕: known-bad {arms[0]}・known-good {arms[1]} — designate・request・run・verify・export・count・"
          "検査の場所の拒否。作業者は代役のスクリプト。台帳に書けない場所の腕は無い(--place-check で測る))")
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
    made = not Path(base).exists()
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
        if made:
            with contextlib.suppress(OSError):
                top.parent.rmdir()
    where =f"{top.parent}・場所 {DEFAULT_PLACE}"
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
    s = sub.add_parser("run")
    s.add_argument("order", help="作業指示(指示書)のファイル")
    s.add_argument("iid", help="<ECO-id>/<n>")
    s.add_argument("--brief", required=True, help="作業者に渡すブリーフのファイル(designate が出す 3 行を含む)。作業者の標準入力になる")
    s.add_argument("--last-message", required=True, help="作業者が最終応答を書くファイル(起動の前には無いこと)")
    s.add_argument("--place", default=DEFAULT_PLACE, help="ビルドと完了の確認を起動する場所")
    s = sub.add_parser("verify")
    s.add_argument("eco", help="<ECO-id>")
    s.add_argument("--commit", metavar="REV", help="作業ツリーと台帳の代わりに、その commit の中身と写しを読む(何も書かない)")
    s = sub.add_parser("export")
    s.add_argument("eco", help="<ECO-id>")
    s = sub.add_parser("count")
    s.add_argument("target", help="<ECO-id> か、台帳(写し)のファイル")
    s.add_argument("--commit", metavar="REV", help="その commit について verify が言うことと、依頼なしの変更も出す")
    argv = sys.argv[1:]
    cut = argv.index("--") if "--" in argv else len(argv)   # `--` の後ろは作業者のコマンド(run だけが使う)
    argv, worker = argv[:cut], argv[cut + 1:]
    args = ap.parse_args(argv)
    if not args.cmd and not args.place_check:
        ap.error("designate・request・run・verify・export・count・--selftest・--place-check のどれかを指定する")
    try:
        if args.place_check:
            sys.exit(_place_check(args.place_check))
        if args.cmd == "run":
            sys.exit(cmd_run(args.order, args.iid, args.brief, args.last_message, worker, args.place))
        if args.cmd == "verify":
            sys.exit(cmd_verify(args.eco, args.commit))
        if args.cmd == "export":
            sys.exit(cmd_export(args.eco))
        if args.cmd == "count":
            sys.exit(cmd_count(args.target, args.commit))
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
