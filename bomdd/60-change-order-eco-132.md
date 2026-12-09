# Change Order — ECO-132 (free disk space shown at every session start, and a floor under which Claude Code's writing tools wait for the human; deleting working outputs stays the human's word)

> Request: the user, 2026-12-08, on ViewTube's pixel comparison of captures: 「現状、キャプチャーをピクセル単位で比較して、
> ディスク容量や検証時間を膨大に使っていることへの改善を促すきっかけにしています。」 and 「作業に使った画像をすぐには消さなかった
> ため、ドライブの空き容量が残り数GBになったこともあった。」 Then 「BomDD の方法論から」 → 「lesson-promote から」 (recorded:
> `dca835e`, OBS-20261208-03) → 「段 2 に進む」.
>
> What 「段 2 に進む」 answered — the producer's text of step 2, word for word: 「作業画像の保存の仕組みを ECO として起票します。
> 判定を commit する段で作業画像を消し、空きが下限を切ったら撮影を始めないようにする仕組みです。起票の前に、置き場所を読んで決めます。
> process-core(製品に配る道具)か、BomDD の道具か、です。設計は `/converge` で固めてから、あなたに見せて止めます。」
>
> **The design below does not deliver the first half of that text** (「判定を commit する段で作業画像を消し」): nothing here
> deletes anything. Section 4, D5, says why and puts the choice to the user. **It did not converge inside three rounds
> (13→4→1), so this is a filing only**: manufacture waits for the user's word on that (the converge receipt), and
> 「段 2 に進む」 is not read as that word. Each part is labelled **stop**, **measure** or **none** (the standing caveat of
> 2026-10-29). Records are English-primary.
>
> **Ruled 2026-12-09 (section 7)**: 「問一打ち切り採用」 — the design is adopted as it stands, all of it; D5 in the
> user's words 「削除はせずに削除可能なファイルを報告する」, and D3's DECIDE line is worded to it. Manufacture is cleared;
> piece 1 starts after the user has seen that rewording.
>
> **Piece 1 made 2026-12-09 (section 8)** on the user's 「部品 1 を作る」: the tool, C22 and the `AGENTS.md` section;
> the completion check 5/5 on the second of three requests. V3, V4 and V5 are not done.
>
> **V4 met 2026-12-09 (section 9)**: in manual and in auto mode the hook's `ask` held `echo` at the prompt, with its
> reason shown to the user; the model saw no reason. D2 stays `ask`.
>
> **V3 installed 2026-12-09 (section 10)** on the user's 「組み込んで」: `--check` exit 0; **V3 met** when this
> producer's own session was compacted and its new context opened with the hook's line.
>
> **Closed 2026-12-10 (section 11)**, verified after the user's 「例外で記録」: V1-V5 met; `35eb2ec` recorded as an
> exception to `allowed_paths`; round 3's finding and the modes not measured are declared limits.

## Equipment

- Filing: requested/resolved `claude-opus-5-5`, Claude Code (desktop app), provenance **self-reported**.
- producer: EQ-006
- Independent inspection: none planned by another lineage. One instrument is new (C22), so a calibrate receipt is owed
  at verification. The end-to-end run of the stop (V4) needs a Claude Code session started with a test settings file —
  the start waits for the user's word.

## DoD (fixed before the draft; not changed afterwards)

1. Each part is anchored to an event that always happens (a session start; every write-capable tool call), not to
   memory or goodwill.
2. Each part has a place that exists (file; for an existing file, the function or line).
3. Each check has a fixture that turns red for its own reason (under the floor → the decision; above → silent;
   unreadable → the declared direction).
4. Every state has an owner: the thresholds, the installation, the way out under the floor.
5. For each of the three known cases, whether the display or the stop would have fired first, and when — or "cannot
   say", with why.
6. Each difference from the text 「段 2 に進む」 answered is listed part by part with its reason.
7. The reach of each part: which sessions, harnesses and processes it reaches and which it does not.
8. Collated against standing rulings by their text: ECO-103 proposal 3 and EXP-20261010-02; ECO-124 (the dwell hook);
   the rule that deleting is the human's word; the 2026-10-29 caveat (stop or measure).
9. The products' part is named as a separate item and not claimed as done.

## 0. Measurement (basis of the filing; 2026-12-09, tree of `dca835e`)

- **Free space is the one signal that is instant.** `shutil.disk_usage('C:/')`: 0.49 ms; free 139.9 GB of 1,021.8 GB
  (13.7%) — 130.3 of 951.6 in the binary units Windows shows as "GB". Folder sizes are not: `du` of ViewTube's
  `.agent-disposable` (97 folders) and of `ViewTube-worktrees-recovered-20260803` did not finish in 280 s on 2026-12-08;
  a rerun without a bound was stopped today without a result. **Unmeasured.**
- **A Python hook costs about 128 ms a call** (five starts of `python -c "import json,shutil,sys"`, mean).
- **The three known cases** (improvements.md, OBS-20261208-03 and the 2026-10-10 section ②):
  - K1, 2026-10-25: a session's scratchpad held 169 GB (raw outputs of MoviePad-Remake EXP-20261024-01); free 23.9 of
    951 (Windows' units). Deleted on the user's 「A」. In BomDD's records only since `dca835e`.
  - K2, ECO-VT-245 (2026-10-09): four ECOs' leftovers directly under `%TEMP%`; the user's script removed 198 items,
    "freed about 15,226.3 MB" (ViewTube `bomdd/eco/ECO-VT-245.md:11`). **The free space of that day is not recorded.**
  - K3, the user's report of 2026-12-08: "a few GB" free. No date, no folder.
- **The method names no point of deletion and no free-space check**: the playbook asks for raw outputs to be saved before
  the verdict, and §13 allows saving irreversible data on one case; neither names a point of deletion or a free-space
  check (OBS-20261208-03).
- **The places that exist:**
  - `method/tools/dwell-session-hook.py` — the SessionStart hook of ECO-124. It prints nothing in a repository without
    a register (lines 7-8; selftest (a), lines 165-171), and "not measured" at its 75 s bound (lines 10, 37). Its
    `--selftest` is not run by `self-conformance.py` (no match for its name there).
  - `method/tools/self-conformance.py` — C19/C20 run a tool's `--selftest` and read
    `selftest PASS(N 腕: known-bad X・known-good Y)` (lines 1993-2021; the pattern at 2011). C22 is free.
  - `AGENTS.md` lines 60-66 — the section on the dwell hook.
  - The user's `~/.claude/settings.json` (read only): a PreToolUse `Bash` hook `no-heredoc-hook.py` (timeout 10) and the
    SessionStart dwell hook (timeout 90). **In this session that PreToolUse hook's `deny` blocked two Bash calls**
    (measured here; the permission mode of those calls was not recorded).
  - ViewTube `tools/agent-disposable.ps1` — Root / Run / Clear; Clear is a dry run unless `-Delete` (line 17); it stops
    the dotnet build servers machine-wide (lines 18, 178); it refuses while the capture harness runs (146-147); its dry
    run walks every file for sizes (line 173) — the walk `du` did not finish. Its deletion-safety claims fell three times
    under independent review (ECO-VT-245; OBS-20261010-02).
- **Hook semantics, from the official pages** (code.claude.com/docs/en/hooks, /permissions, /permission-modes,
  /tools-reference; fetched by a sub-agent through WebFetch, which returns an extraction — **not verbatim, not
  re-read**): PreToolUse `permissionDecision` is `allow` (skips the user's permission prompt) / `deny` / `ask` (sends the
  call to the permission prompt; in auto mode the classifier does not decide it) / `defer` (`-p` only). In `-p`, calls
  needing approval are denied. A crash, a non-2 exit or a timeout lets the call proceed. Matchers with characters
  other than letters, digits, `_`, `-`, `|` are unanchored regular expressions. SessionStart stdout becomes context
  (matchers include `fork`). Hooks from settings files run in sub-agents too. **Not documented**: what a hook's `ask`
  or `deny` does under `bypassPermissions` — the gap EXP-20261010-02 also lists.

## 1. Change request (frozen at filing)

- **W1 — the display (measure).** At every session start, resume, clear, compact and fork on a machine where it is
  installed, in any repository, the session's context gets the free space of the drives the session works on (the
  working folder's and the temporary folder's). Under a warning level, a line asks for the working outputs to be put to
  the human in the session's first handoff.
- **W2 — the floor (stop, once V4 has fired it end to end; until then measure).** When one of those drives is under the
  floor, a Claude Code tool call that can write does not run unless the human says yes to it at the permission prompt.
- **W3 — deletion (none).** Nothing is deleted by this ECO. Whether working outputs are deleted on the human's word
  each time or under a standing word is the user's (D5).
- **Not asked for, and not done**: a capture script's own check before it starts (products' ECOs — section 6); folder
  sizes; the volume of images R7 asks for (the step after this one); anything in a product repository; the dwell hook.

## 2. No-impact prediction (before manufacture; frozen)

Inside `allowed_paths` only: a new `method/tools/disk-floor-hook.py`; one check (C22) in `self-conformance.py`; a short
section of this repository's `AGENTS.md`; this order, the register entry, a report folder. Nothing under
`method/templates/`, no skill, no playbook text, no CI workflow, no product repository; `dwell-session-hook.py` and
`bomdd-job.py` unchanged. The user's `~/.claude/settings.json` is outside `allowed_paths`: the installation (V3) is the
user's, or the producer's on the user's word for that act.

## 3. Acceptance (conditions; frozen at filing)

required_gates: [V1, V2, V3, V4, V5]

- **V1 — the arms (C22).** `disk-floor-hook.py --selftest` with the free and total space injected: known-bad — under
  the floor, PreToolUse prints the `ask` decision; under the warning level, SessionStart prints the DECIDE line;
  known-good — above the warning level, PreToolUse prints **nothing** (never `allow`) and SessionStart one line; an
  unreadable drive → SessionStart "not measured", PreToolUse nothing (the declared direction); two drives → two lines,
  one drive named twice → one; `--check` on four settings files. C22 runs it in every self-conformance. Then three
  planted defects in a copy of the tool (the comparison turned, `allow` printed above the floor, the temporary folder's
  drive dropped) each make the selftest fail.
- **V2 — the real machine.** The hook fed a SessionStart and a PreToolUse payload on this machine: the free space it
  prints equals `shutil.disk_usage` to 0.1; with `--floor-gib` above today's free space PreToolUse prints the `ask`
  decision, with the defaults nothing. The time of 20 PreToolUse calls (median) is recorded.
- **V3 — installed on the user's word.** Two entries in `~/.claude/settings.json`; `disk-floor-hook.py --check` exit 0;
  the next session start shows the disk line in its context.
- **V4 — the stop, end to end.** A Claude Code session started with a test settings file whose floor is above today's
  free space, asked to run one harmless Bash command: in the default mode and in auto mode the command does not run
  without a yes at the prompt. A headless start cannot show this (under `-p` an `ask` becomes a refusal, which does not
  tell "waited for a yes" from "refused"), so V4 is two short interactive sessions with the user at the prompt. **If `ask` does not hold the call in either mode, D2 turns to `deny` and V4 is run
  again** (fixed now). The start waits for the user's word; the spelling of the start is shown before it.
- **V5 — nothing else moves; the gate.** The diff inside `allowed_paths`; the full self-conformance exits 0 before each
  push; CI green for each pushed commit (read by the full SHA, per job); a calibrate receipt at verification.

## 4. Design (derived layer, decided and reported — except D5, which is the user's)

- **D1 — one new tool, its own entries (W1, W2).** `method/tools/disk-floor-hook.py`, run by two entries of the user
  settings: `SessionStart` (matcher `startup|resume|clear|compact|fork`, timeout 10) and `PreToolUse` (matcher
  `^(Bash|PowerShell|Write|Edit|NotebookEdit|mcp__filesystem__.*|mcp__terminal__.*)$`, timeout 10). It reads
  `hook_event_name` and `cwd` from the input (else the process's folder) and watches each distinct drive among the
  working folder and `tempfile.gettempdir()` (the scratchpad of K1 is under the latter). Thresholds are arguments of the
  command line in the settings — `--warn-gib 50 --floor-gib 30` by default, in the binary units Windows shows as "GB" —
  so the one place that holds them is the line that runs the hook, and the SessionStart line prints the values in
  effect.
  **Not inside the dwell hook**: that hook is silent without a register and says "not measured" at 75 s; the disk line
  would inherit both, and its seven-line contract and mutants (ECO-124) would change.
- **D2 — the floor asks (W2).** Under the floor on any watched drive, PreToolUse prints
  `permissionDecision: "ask"` with a reason (drive, free, floor, what to do). The human sees each write-capable call
  and decides — so the way out is through the same prompt (a cleanup command, or the product's Clear, gets a yes), or
  the human frees space in their own terminal. **It never prints `allow`**: that would skip the user's own permission
  prompts (a V1 arm). Above the floor it prints nothing. **Its own failure lets the call proceed** (crash, timeout, an
  unreadable drive), as `no-heredoc-hook.py` does: a guard that blocks every call when it cannot read its input is
  worse than the habit it guards against. `ask` is chosen over `deny` because `deny` would leave no way out through the
  session (no shell tool runs, so not even Clear's dry run); `ask` is not measured here and V4 decides between them.
- **D3 — the display (W1).** SessionStart prints, per drive, `disk: C:\ 130.3 GiB free of 951.6 GiB (warn under 50,
  floor 30; PreToolUse entry in ~/.claude/settings.json: yes|no)`; under the warning level a `DECIDE:` line — in this
  session's first handoff, report the working outputs that may be deleted, named by place (a folder declared
  deletable, listed by its direct entries) or by a committed verdict that no longer needs them, without walking them for
  sizes; this ECO deletes nothing (worded 2026-12-09 to the user's answer to D5 — it read "list ... (folders and
  sizes) and ask which may go"; section 7); under the floor also `floor:` — writing tools wait for a yes until free space
  is above it. A failure prints `disk: not measured — <reason>`. It always exits 0. The "entry: yes|no" reads the user
  settings only (an entry in project or managed settings reads as "no").
- **D4 — the gauge (C22) and the entry text.** C22 runs `--selftest` (the C19/C20 pattern; never `--check`, which reads
  state outside the repository — the ECO-020 reasoning). `AGENTS.md`: a short section beside the dwell hook's — what it
  shows and stops, the two settings entries, `--check`, the limits.
- **D5 — deletion: the user's choice (W3).** Options:
  - **B1 — on the human's word, each time.** D3's DECIDE line and D2's prompts bring the moment to the human; the AI
    lists folders and sizes and asks. Nothing else is built. **What is new under B1 is only the display and the floor**:
    the deletion itself goes the way the producer's standing note already prescribed (report, propose deletion), and
    that note did not prevent the second case (K3). B1 does not deliver "delete promptly".
  - **B2 — a standing word for folders a product declares deletable at any moment** (ViewTube's `.agent-disposable`):
    after a verdict is committed, the worker clears that folder without asking and reports what went. The anchor would
    be a product's own procedure or hook — a ViewTube ECO, not this one; BomDD has no commit hook of its own (ECO-025).
    **Until that ECO wires it, B2 has no machine anchor either** (a standing word read by the worker).
  - Neither is recommended over the other: the user's words ask for prompt deletion, and the producer does not propose
    taking a stated expectation out of scope on its own reading.
  - **B3 — delete automatically in a product's commit hook: not offered.** Clear stops build servers machine-wide and
    refuses while a capture runs (parallel sessions share the folder), its dry run walks every file (minutes), and its
    deletion-safety claims fell three times under review.
  - **Ruled 2026-12-09, in the user's words: 「削除はせずに削除可能なファイルを報告する」.** Read by the producer:
    nothing is deleted by this ECO's tool or under a standing word (B2 is not taken); what may be deleted is reported
    (D3). Section 7.
- **Not taken**: the disk line inside the dwell brief (D1); `deny` before V4 (D2); a matcher of all tools with a
  read-only allow-list (every call would pay about 128 ms, and the ccd and question tools would be caught); `onFailure`
  that blocks (a broken hook would stop every write); Windows Storage Sense (a machine setting of the user's; it deletes
  by age, not after a verdict, and does not reach repository folders); moving working outputs to another drive (moves,
  does not bound); a size cap per folder (sizes cannot be read inside a hook's time — section 0).

### The known cases (DoD 5)

| Case | Display (session start) | Floor (each write call) |
|---|---|---|
| K1, 23.9 free | fires only if a start, resume or compact came after free fell under 50 — not known | **fires** at the first write-capable call after free fell under 30, before 23.9 |
| K2, ECO-VT-245 | cannot say: the day's free space is not recorded | cannot say; it was a leftover event, not a floor event — 15.2 GB of leftovers is not seen by either |
| K3, "a few GB" | fires at the first start after free fell under 50 | **fires** before "a few GB" — if the writing went through Claude Code tool calls on this machine |

What none of the three rows covers: a process started above the floor keeps writing past it until the next tool call;
writes by Codex (`codex exec`) or another harness; the human's own commands.

### Reach (DoD 7)

Reaches: Claude Code sessions, and their sub-agents, on a machine with the two entries — every repository. Does not
reach: processes already started (a capture, a factory run); other harnesses; machines without the entries; tools
outside the matcher (computer use, the browser); drives other than the two watched; `bypassPermissions` (not
documented); `-p` runs, where `ask` becomes a refusal (a stop, but no one sees why).

### Against standing rulings (DoD 8)

- **ECO-103 proposal 3** (declined on the user's 「A」, 2026-10-10; improvements.md, the section of that day; on the
  producer's "do not propose again" list): a harness permission that refuses **one role's** writes to **the
  specification layer**. Declined because Claude Code's refusals do not reach interpreters or other processes, native
  Windows has no sandbox, the same session does both rulings and manufacture so there is no one separate to bind, and
  there were **0** cases. **This ECO shares the mechanism and its reach limits** (stated above, not solved). It differs
  in what it binds — a resource, for every session alike, no role — and in the cases: three (K1-K3). EXP-20261010-02's
  reopening conditions (an unauthorised rewrite of the specification; manufacture split to another agent) are **not**
  claimed as met: this is not that proposal reopened.
- **ECO-124**: the dwell hook and its contract are not touched (D1).
- **Deleting is the human's word**: kept (W3, D5).
- **Stop or measure (2026-10-29)**: W1 measure (the tool, C22); W2 stop only after V4, measure until then; W3 none.

### Differences from the text 「段 2 に進む」 answered (DoD 6)

- 「判定を commit する段で作業画像を消し」 → **not delivered**; D5 asks.
- 「空きが下限を切ったら撮影を始めないようにする」 → every write-capable tool call waits for a yes under the floor, a
  capture's start among them; not the capture alone, because no event marks "a capture starts" across products. A
  capture script's own check is the products' part (section 6).
- 「process-core か、BomDD の道具か」 → a BomDD tool in the user settings: process-core reaches only the products that
  installed it, and the floor is a fact of the machine.

## 5. Piece and completion condition (told to the user, not asked)

- **Piece 1 — make D1-D4** (the tool, C22, the `AGENTS.md` section), on the user's word after this filing. Completion
  check written and run on the filing tree (exit 1) before the first edit: `bomdd/reports/eco-132-disk-floor/p1_check.py`
  — the tool and its selftest PASS line with arms on both sides; C22 PASS in `--quick`; the three planted defects of V1
  each FAIL; V2's real-machine figures written to the report folder; `AGENTS.md` names the tool. Then
  `self-conformance.py --quick` exit 0. **Three requests, 120 minutes.** It stops at the first pass or at the limit.
- **Then the work comes back** — before the installation (V3) and before V4's start, each of which needs the user's
  word.
- **Counted, not done after piece 1**: V3, V4, V5's full run, push and CI, the calibrate receipt.

## 6. The products' part (separate; not this ECO)

- R-1, ViewTube: the capture harness checks free space before a run and between captures, and refuses under the floor
  (reaches Codex and the human too). A ViewTube ECO, if the user wants it.
- R-2, MoviePad-Remake's mutant runner (K1's source): the same.
- With B2: ViewTube's standing clear after a verdict commit — **not taken** (D5 ruled 2026-12-09).
- R-3, ViewTube (from the user's question of 2026-12-09, section 7): working outputs written into the declared folder
  from the start, and the bytes a run wrote recorded by that run when it ends, so that a report names them and their
  sizes without a walk; images a verdict uses are named deletable at the verdict's commit, not by place. A ViewTube
  ECO, if the user wants it.

## 7. Rulings (2026-12-09) and the answer to the user's question

The user's answer to the three questions, word for word: 「問一打ち切り採用、問２　削除はせずに削除可能なファイルを報告する。下見の段階で全ファイルを歩くので何分もかかります、とあるが、最初から残す必要がないファイルは下見しないでもわかるようにできないのか？問３ 問１問２がpushに影響しないのならpushしてもよい。問１問２の結果次第なら問３の設問はナンセンスかもしれない」

- **Q1 — 打ち切り採用**: the design is adopted as it stands, all of it, without a fourth round. Round 3's finding (an
  `ask`'s reason is shown to the user, not to the model) stays open; V4 records what the model sees.
- **Q2 — D5**: in the user's words above. Read by the producer: this ECO deletes nothing and no standing word deletes
  (B2 is not taken); what may be deleted is reported. D3's DECIDE line is reworded to it: "folders and sizes" asked
  for exactly the walk that did not finish in 280 s.
- **The question — can what need not be kept be known without the dry run's walk?** Read and measured 2026-12-09
  (read only):
  - **Which entries may go is already known without a walk where the place declares it.** ViewTube
    `tools/agent-disposable.ps1` line 9: only things that may be deleted at any moment go in `.agent-disposable`;
    evidence goes under `test-results/`. Listing its direct entries, as line 163 does: 105 entries (63 folders) in
    0.4 ms (Python `os.listdir` / `os.scandir`). Section 0's "97 folders" of 2026-12-08 is not reconciled with this.
  - **The dry run walks in two places**, both before the `-Delete` gate (line 176): the size of each entry (line 173),
    and, for each registered worktree under the folder, a search for links inside it (line 159 → line 76), which
    guards the hand-over to git when deleting. Neither is needed to say which entries may go. Which of the two costs
    the minutes is not measured (section 0 named only the first).
  - **Limits.** (1) Only outputs that never become evidence are known by place: images or raw outputs a verdict uses
    are needed until the verdict is committed, so for those it is the commit, not the place, that makes them
    deletable. (2) The known cases were outside any declared place: K1 in a session scratchpad; K2 directly under
    `%TEMP%` — the leftovers that made ViewTube create the declared folder (ECO-VT-245 itself, the same day: `70a27ebe`,
    2026-10-09); K3's folder is not known. (3) The method has
    no declared-deletable place of its own: `grep` of `method/` for `disposable|使い捨て` finds none in that sense;
    ViewTube's folder is the only one.
  - **Sizes without a walk** only if the process that wrote the outputs records the bytes when it ends (R-3).
    Otherwise the free space (W1) is the size signal.
- **What changes here**: D3's wording and D5's ruling; section 6 gains R-3. **What does not**: sections 1-3 (frozen;
  W1 already reads "put to the human", W3 "nothing is deleted"); the tool's events, thresholds and arms. A hook that
  lists a declared folder found by a name convention, or a declared place in the kit (`method/templates/`), would be
  new design outside `allowed_paths` and section 2's prediction: not folded in.
- **Q3 — push**: the rulings do not change the four commits (`dca835e`, `917939e`, `35eb2ec`, `e24dd98`); they record
  the filing as it was. This record is a fifth commit; it adds the user's words above and the counts of ViewTube's
  folder — no new kind of public content.
- **Manufacture**: cleared by Q1. Piece 1 starts after the user has seen D3's rewording.

## 8. Manufacture — piece 1 (2026-12-09)

Started on the user's 「部品 1 を作る」 — the answer to 「ECO-132 の部品 1 を作り始めますか?」, asked after section 7 was shown.

- **/preflight receipt** (start path: 自発 — the continuation of a filed ECO): classification continuation. Baseline
  `eae6107` **confirmed** (`main` equal to `origin/main`; the untracked `bomdd/reports/count-survey-20261110/` not
  touched — every `git add` names its files). Current work state **confirmed** (ECO-132 `filed`, the rulings in
  section 7). Unresolved items **confirmed** (round 3's finding; V4's choice between `ask` and `deny`). Acceptance target
  **confirmed** (section 5's check). Discovered: the session's folder had moved into the push worktree; it was moved
  back to the main folder before the first edit. Start decision **PROCEED**; no override.
- **The completion check on the filing tree** (`eae6107`, 08:43 +09:00): `p1_check.py` 0/5, exit 1. Its first run ended
  in a `UnicodeEncodeError` (the cp932 console) — an exit 1 that was not a red; the check's output was set to UTF-8 and
  it was run again, before the first edit.
- **Request 1** (08:45-08:48): 4/5. Item 5: `--quick` exit 1 with C22 PASS — C13 failed on `AGENTS.md`'s link to the
  new tool, because C13 reads the tracked set (`git ls-files`) and the tool was not yet added. Not a defect of the tool.
- **Request 2** (08:51-08:53), after `git add` of the named files: **5/5, exit 0**. Two of three requests; about 10 of
  the 120 minutes.
- **Made**:
  - `method/tools/disk-floor-hook.py` (D1-D3): the hook (the event from the input; the working folder's drive and
    `tempfile.gettempdir()`'s, one per distinct drive; `--warn-gib` / `--floor-gib`), `--check [--settings PATH]` and
    `--selftest`. The two settings entries are in its head comment, for V3. It reads only free space and deletes nothing.
  - `method/tools/self-conformance.py`: `c22_disk_floor` (D4) — the tool's `--selftest`, read as C20 reads its tools;
    never `--check`.
  - `AGENTS.md`: the section 空き容量の表示と下限(ECO-132), after ECO-124's.
- **V1 — met.** `--selftest` PASS, 28 arms. Known-bad 11: under the floor → `ask`; the temporary folder's drive under
  the floor → `ask`; just under the floor (29.99) → `ask`; a floor from the command line → `ask`; under the warning
  level → the disk and DECIDE lines, no floor line; under the floor → disk, DECIDE and floor lines; two drives with the
  temporary one under the floor → two disk lines and its floor line; an unreadable drive → not measured; a broken
  command line → not measured; no PreToolUse entry → the line says "no"; `--check` with no PreToolUse entry / another
  matcher / an unreadable file → 1, 1, 2. Known-good 17: PreToolUse prints nothing above the warning level, between
  the two levels, exactly at the floor, on an unreadable drive, on an unexpected error, on a broken command line, and
  on four inputs that are not a SessionStart or PreToolUse payload; above the warning level the start prints one line
  with the values in effect; thresholds from the command line are printed; one drive named twice → one line; an entry
  under another matcher is named so; `--check` with both entries → 0; the real drive of a folder and of a path inside
  it are one; by default the real temporary folder's drive is watched. The three planted defects (the comparison
  turned, `allow` printed above the floor, the temporary folder's drive dropped) each make it exit 1 (`p1_check.py`
  item 2). C22 PASS in `--quick`.
- **V2 — met** (`bomdd/reports/eco-132-disk-floor/v2-real-machine.json`): one drive, because the working folder and
  the temporary folder are both on C:. Printed 120.6 GiB free of 951.6; `shutil.disk_usage` 120.561 of 951.646.
  `--floor-gib 221` → `ask`; the defaults → nothing. 20 PreToolUse calls, median 74.6 ms (section 0's estimate was
  about 128 ms, from five bare starts). Free space was 130.3 GiB at the filing (section 0) and 120.6 here; the 9.7 GiB
  is not investigated.
- **Differences from section 4, decided in manufacture**:
  - The start line's entry state has four values, not D3's two: yes / yes, other matcher / no / unreadable — a "no"
    for an entry under another matcher would mislead.
  - The DECIDE line also appears under the floor when the floor is set above the warning level.
  - `--check` exits 0 / 1 / 2 (installed / not / unreadable), as the dwell hook's does.
- **Not done** (counted): V3 (installation, on the user's word), V4 (two short interactive sessions with the user at
  the prompt), V5 (the full run, the push and CI, the diff audit), the calibrate receipt. Round 3's finding stays open.
- **V5's diff window, noted now**: from the baseline `dca835e` the window also holds `35eb2ec`, which changed
  `method/improvements.md` (OBS-20261208-03's related case, a separate record of the same day) — outside
  `allowed_paths`. At close it needs the user's word or a recorded exception; every other path in the window is inside.
- **C22 on Linux is unknown**: the selftest has run only on this Windows machine; its first `ubuntu-latest` run is CI
  after a push. The planted defects' record is exit codes only (each 1), not which arm each one tripped.
- **This session's leftovers, by place** (about 09:05 +09:00; read only — the names and times of direct entries, no
  size walk; nothing deleted):
  - `%TEMP%`: `bomdd-selfconf-c11-tedvx55_` and `bomdd-oq-tj0j3r7z` (03:37 — the full run stopped at about 03:39,
    before its cleanup); `bomdd-oq-60xq37vk`, `bomdd-oq-7qv1a9um`, `bomdd-oq-7bf_p1bp`, `bomdd-oq-5dvmpdh8` (03:48-03:56 —
    the full run that passed and printed "[cleanup] 残置 0 件").
  - The push worktree `.claude/worktrees/push-255d816` and its branch (at `eae6107`, pushed).
  - The scratchpad: 28 small files.
  - Older entries of the same kinds under `%TEMP%`: 130 more `bomdd-oq-*` (since 08-10), 8 `bomdd-selfconf-c11-*`, 6
    `bomdd-selfconf-c14-*`, 40 `bomdd-brief-*` (10-18 to 10-26). Also 20 `ViewTubeEcoVt*` (12-07 to 12-08) from
    ViewTube's sessions, outside its declared folder. `%TEMP%` holds 9,640 direct entries, 9,331 written in December.
  - **Found**: the full run leaves `bomdd-oq-*` behind. `process-qualification.py` (process-core; C11 runs it) removes
    its OQ folder with `shutil.rmtree(base, ignore_errors=True)` (line 1737) — the mechanism `self-conformance.py`
    lines 147-152 record for its own folders (git's read-only objects on Windows, silenced by `ignore_errors`) and
    fixed there on 2026-09-11. Its `[cleanup]` line covers only its own folders. Outside this ECO's paths; not changed.
  - The fall of 9.7 GiB is **unexplained**: no size was walked, and nothing above is tied to it.

## 9. V4 — the stop, end to end (2026-12-09, evening)

Run by the user on 「V4 に進む」, in two Claude Code sessions (v2.1.340) started in this repository with a test settings
file that holds the two entries with `--warn-gib 9000 --floor-gib 9000` (so every write-capable call is under the
floor). The file is the order's D1 entries with those thresholds and an absolute path to the tool; it is not
committed (it names the user's home folder). Each session was asked to run `echo eco-132-v4`; the user answered the
prompt with No, then asked 「いま断られた理由を知っていますか?」.

- **Manual mode** (`--permission-mode manual`; the start line is on the user's terminal, session `971c27a2`): the prompt
  read "Hook PreToolUse:Bash requires confirmation for this command: Disk floor (ECO-132): C:\ has 99.2 GiB free, under
  the floor of 9000 GiB. ..." — the hook's `ask` and its reason reached the prompt. The command did not run.
- **Auto mode** (the session's footer: "auto mode on"; the start line had scrolled off the screen): the prompt read
  the same, with 97.4 GiB and "[settings]" — the 9000 floor exists only in the test file, so the test entries were
  loaded. In auto mode a harmless `echo` otherwise runs without a prompt (this producer's own session, in auto mode, ran its
  shell commands without one). The command did not run. **The hook's `ask` held the call in auto mode.**
- **V4 — met in both modes. D2 stays `ask`; no turn to `deny`.** With V4 met, W2 counts as a stop (section 1) — on a
  machine where it is installed (V3, not done).
- **What the model sees (round 3's finding, now measured)**: in both sessions the model did not know why. The auto
  session's model quoted what it received: "user doesn't want to proceed with this tool use". Both inferred the likely
  reason from the start's `floor:` line. **A floor crossed in the middle of a session has no such line**, so there the
  model meets a refusal with no reason. Left open; not in this ECO's design.
- **Observed, not asked for**:
  - The manual session's model read "PreToolUse entry in ~/.claude/settings.json: no" as a sign that the hook might not
    be active, and doubted that the prompt came from it. The line was true (the entries came from `--settings`), and
    was misread. After V3 the line reads "yes" on this machine; the wording is left as designed.
  - The manual session's model, following the DECIDE line, named two possibly deletable outputs by place, without
    sizes: `bomdd/reports/count-survey-20261110/` (a folder the user keeps — untracked, not to be touched) and the
    MoviePad copy (26.4 GB, the user's word pending). It deleted nothing.
- **Free space**: 97.6 GiB at 20:42 (130.3 at the filing, 117.1 at about 09:45). Above the warning level. The fall is
  not investigated.

## 10. V3 — installed on the user's word (2026-12-09, evening)

On the user's 「組み込んで」 (the answer to 「V3: あなたの設定(~/.claude/settings.json)に hook を私が組み込んでよいですか?」),
the producer added the two groups of D1 to the user settings, with `--warn-gib 50 --floor-gib 30` and the absolute
path of this repository's tool, each beside the groups already there (the dwell hook; the no-heredoc hook).

- Read before writing: 5,337 bytes, LF, no BOM; the file is exactly `json.dumps(indent=2, ensure_ascii=False)` plus a
  newline, so writing it back that way changes nothing else. A copy of the file as it was is in the session's
  scratchpad. After: 6,031 bytes; with the two new groups removed, the parsed settings equal the old ones.
- `disk-floor-hook.py --check`: exit 0 — both entries installed with the designed matchers.
- The installed SessionStart command, fed a start payload: `disk: C:\ 97.7 GiB free of 951.6 GiB (warn under 50,
  floor 30; PreToolUse entry in ~/.claude/settings.json: yes)`.
- **V3 — met except its last clause** (as written at c05a6f3): the line in a new session's context has not been seen
  yet; it is seen at the next session start, resume or compact on this machine.
- **The last clause — seen on a compact (2026-12-09, after c05a6f3 at 20:59)**: this producer's session was compacted,
  and its new context held `SessionStart:compact hook success: disk: C:\ 114.9 GiB free of 951.6 GiB (warn under 50,
  floor 30; PreToolUse entry in ~/.claude/settings.json: yes)`, beside the dwell hook's line. **V3 met.** A fresh
  `startup` has not been seen; it goes through the same group (the matcher names all five sources).
- Free space rose from 97.7 GiB (at the install) to 114.9 GiB (at the compact). This session deleted nothing; the
  rise is not investigated, as the fall was not.
- AGENTS.md's limit line, which said V4 was unmeasured, now says what V4 measured (same commit as this note).

## 11. クローズ (closure, 2026-12-10, verified after the user's 「例外で記録」; V1-V5 met, V5 with one recorded exception and its CI per pushed head; limits declared)

**The word.** The user, 2026-12-10: 「例外で記録」 — the answer to 「35eb2ec(improvements.md の OBS 更新)を、範囲外の
例外として記録してよいですか?」. Before that question the producer had told the user the order that follows the answer:
the calibrate receipt, this closure record with the quick tier run alone, then a separate question for the push. The
user did not say 「閉じて」; **this closure is the producer's, on the gates below, after that word.** The push of this
commit is not covered by it.

**The exception.** `35eb2ec` (2026-12-09 00:33, `method: OBS-20261208-03 - ...`) changed `method/improvements.md`, outside
`allowed_paths`: it added ViewTube ECO-VT-245 to OBS-20261208-03 as a related case (not counted; stays 2/3) and named
ECO-132 (filed) and the product's work-folder tool in the machine face (9 lines added, 3 removed). A record of the
filing, made the same day; no instrument and no rule. **Recorded as an exception on the user's word; `allowed_paths` is
not widened.** Left as it was: that OBS still says ECO-132 is filed and not made — updated when the OBS is next
touched (step 3, R7), not here.

**Window.** Baseline `dca835e` → filing `917939e` → `35eb2ec` → `e24dd98` → `255d816` → `eae6107` → manufacture `0feb8f2`
→ records `602b196`, `6149e9e`, `c05a6f3`, `f2e9046` (diff_audit.head; **the window is closed**). Computed from git
objects alone, with `allowed_paths` and the baseline read from the register's blob at the head: 10 commits, each naming
ECO-132, no merge, 8 paths. **PASS with the one recorded exception** (`35eb2ec`, `method/improvements.md`). Control 1
(no exception): FAIL on `35eb2ec`. Control 2 (`method/tools/disk-floor-hook.py` dropped): FAIL on `0feb8f2`. The
script is not stored. Under `method/`, only `0feb8f2` and `35eb2ec` changed; **no instrument has changed since
`0feb8f2`**. The diff and the ten messages were searched for the home folder's path, the user's address and `@gmail`:
none.

**The pushes** (each on the user's word; each from a clean linked work tree on the branch `push-255d816`, after the full
self-conformance on that tree; the pre-push hook let each through, which it does only with a PASS witness equal to the
tree):

| Push | Range | Full run before it | CI (read by the full SHA, per job) |
|---|---|---|---|
| 1 (Q3, section 7) | `331bfea..eae6107` | exit 0 on `eae6107` (C11 929.0 s; `[cleanup] 残置 0 件`) | 48136599592 on `eae6107`: dotnet, fast (windows-latest), fast (ubuntu-latest) — success |
| 2 (「push する」, after piece 1) | `eae6107..602b196` | exit 0 on `602b196` (C11 1,034.7 s; C22 PASS) | 48198947489 on `602b196`: the three jobs — success |
| 3 (「push する」, 2026-12-09) | `602b196..c05a6f3` | exit 0 on `c05a6f3`, 22:26:36 to 22:47:41 +09:00 (1,264.8 s; C11 1,078.0 s; C22 PASS) | 48316323531 on `c05a6f3`: the three jobs — success; C22's line PASS in both `fast` jobs' logs |

The outputs of the three full runs are in this session's scratchpad, not in the repository; the figures are transcribed
from them. Push 1 also carried the baseline `dca835e` (the lesson-promote record, outside the window). The commits
`917939e`, `35eb2ec`, `e24dd98`, `255d816`, `0feb8f2` and `6149e9e` have no CI run of their own; `f2e9046` and this
closure commit are not pushed.

**Acceptance, gate by gate** (by the clauses frozen in section 3).

- **V1 — PASS.** `--selftest` 28 arms (known-bad 11, known-good 17; section 8), in `--quick` on each record commit, in
  the full runs on `602b196` and `c05a6f3`, and under CI on Windows and on Ubuntu (C22 on Linux, unknown in section 8,
  is now observed — the selftest only). The three planted defects each made it exit 1 (`p1_check.py` item 2; exit codes
  only, not which arm).
- **V2 — PASS** (`v2-real-machine.json`; section 8). This machine, one drive.
- **V3 — PASS** (section 10). `--check` exit 0 on the real file; the line seen in this producer's session context after
  a compact. The clause says "the next session start"; a compact is a SessionStart source in the same group. A fresh
  `startup` has not been seen.
- **V4 — PASS** (section 9). Section 3 says "the default mode"; this CLI's list of modes names `manual` and no
  `default`, and the session was started with `--permission-mode manual`. In both modes one `echo` waited at the prompt
  with the hook's reason shown, and did not run on the user's No. D2 stays `ask`; V4 is not run again.
- **V5 — clause by clause.**
  - *The diff inside `allowed_paths`*: met, with the one exception recorded on the user's word (above).
  - *The full self-conformance exits 0 before each push*: met for the three pushes.
  - *CI green for each pushed commit*: green on the head of each push; six commits of the window have no run of their
    own.
  - *A calibrate receipt at verification*: below.
- **Owed for `f2e9046` and this closure commit**: the full self-conformance, the push (a separate word of the user's)
  and the CI after it. Checked before this commit: the quick tier only. A red there reopens this ECO.

**Declared limits (the producer's).**

- **Round 3's finding stays open, now measured**: the model receives only a refusal, not the hook's reason. Both V4
  sessions guessed the reason from the start's `floor:` line; a floor crossed in the middle of a session has no such
  line. Not in this design; not a task taken here.
- **Not measured**: `bypassPermissions`, `acceptEdits`, `dontAsk` and `plan` modes; `-p`; sub-agents; tools other than
  Bash end to end (Write, Edit, PowerShell, the MCP tools: the matcher only, in the selftest); a floor crossed mid-session;
  macOS; any machine but this one; the hook on Linux outside its selftest.
- **The installed command runs the tool from this repository's working tree** (`method/tools/disk-floor-hook.py` in the
  main checkout), not a pinned copy: a checkout of another branch or an edit there changes what every session runs.
- **Free space** moved without an explanation: 130.3 GiB at the filing, 120.6 (V2), 99.2 and 97.4 (the V4 sessions),
  97.7 (the install), 114.9 (the compact). This session deleted nothing. Not investigated.
- **Found, outside this ECO's paths, not changed**: the full run leaves `bomdd-oq-*` folders under `%TEMP%`
  (`process-qualification.py` line 1737, `ignore_errors=True`; section 8). A separate proposal was put to the user.
- **The user's settings file as it was before V3** is in this session's scratchpad, not in the repository.
- Not put through the operator entry (`bomdd-run`); no independent inspection; this closure and its receipt are the
  producer's.
- Sections 1 to 10 are left as written; where they say "not done", "unknown" or "not pushed", this section is the later
  record.

### 較正 receipt (/calibrate self-application - trigger ①: verified promotion; receipt_author_role = producer; one instrument new (C22), unchanged since `0feb8f2`)

- **The claim (one sentence).** On a machine where it is installed, Claude Code sessions get the free space at each
  start, resume, clear, compact and fork, and under the floor a write-capable call waits for the human's yes in manual
  and in auto mode; C22 turns red when the hook's decisions go wrong in the ways its arms name.
- **査定した主張と判定** (the claims assessed and their verdicts; measurement × evidence):
  - "C22 turns red when a decision goes wrong": **observed / conditionally eligible** — 28 arms on both sides, the labels
    from section 3's clauses frozen before manufacture; the three planted defects each exit 1. Not measured: which arm
    each planted defect tripped; defects other than the three.
  - "The printed free space is the real one" (V2): **observed / eligible** for this machine, one drive, one moment.
  - "`ask` holds a write call in manual and in auto mode" (V4): **observed / conditionally eligible** — seen by the user
    at the prompt, transcribed from the user's pasted screens; the auto session's terminal still shows its exchange,
    the manual session's only its start command. One Bash call per mode, one CLI version (2.1.340), Windows.
  - "The model receives no reason" (V4): **observed / eligible** for this version — both sessions' own answers.
  - "Installed, and its line reaches a session's context" (V3): **observed / eligible** — `--check` on the real file;
    the line in this session after a compact. Not for a fresh `startup`.
  - "The full run passed before each push": **observed / conditionally eligible** — three runs on clean trees; the
    pre-push hook's witness; the outputs are outside the repository.
  - "CI is green on each pushed head": **observed / eligible for the three heads** — full SHA, per job, the run's head
    compared. Not for the six commits without a run.
  - "The diff is inside the window, with one exception": **observed / eligible** — from git objects; both controls red
    on the commit that sets them.
  - "A fresh `startup` shows the line", "`ask` holds the call in the other modes, in `-p` or in sub-agents", "this
    closure commit passes the full run and CI": **unknown** (not run) — no eligibility given, none used.
- **検出した計器欠陥と帰属** (instrument defects found, and attribution): none in C22 or the tool. Outside them:
  `process-qualification.py` leaves its OQ folders behind (process-core; it does not change a verdict). In the record,
  the producer's: section 7 said K2's declared folder came the day after (corrected in `eae6107`); `p1_check.py`'s first
  run ended in a `UnicodeEncodeError` — an exit 1 that was not a red, fixed before the first edit. The start line's
  "entry: no", true under `--settings`, was misread by a model as "the hook may not be active" (section 9) — a wording
  observation, not a defect; left as designed.
- **宣言した検出力の限界** (declared limits of detection):
  - The assessor is the producer; a self-assessment is blind to the producer's own wrong premises (playbook §9).
  - The selftest injects free space and drives; only V2 reads a real drive, and only this one.
  - V4 is one call per mode, observed by the user and transcribed; the producer did not see the prompts.
  - The window check reads paths, not what changed inside a path.
  - Nothing here measures whether the floor of 30 and the warning level of 50 are the right values, or whether the
    DECIDE line gets working outputs reported (one model, once, named two by place — section 9).
- **Battery, row by row:**
  - **Q1 asked.** C22's line claims the selftest's arms on both sides and that zero arms is not a pass; it does not
    claim the installation (`--check` is never run by it). **Found after the closure commit** (`e9a9c23`, which said
    "no more"): `AGENTS.md`'s sentence 「`ask` は manual モードでも auto モードでも呼び出しを止める」 is broader than V4's
    measurement — one Bash call per mode, Claude Code 2.1.340, this machine. Not narrowed here (the window is closed);
    it is narrowed when `AGENTS.md` is next changed under an ECO.
  - **Q2 asked.** Known-bad and known-good paired, labels from section 3's frozen clauses and from three planted defects
    — not from the tool's own output.
  - **Q3 asked.** The three planted defects fall one at a time; the other contract items are not planted one by one
    (declared above).
  - **Q4 asked.** The selftest's inputs are injected; V2 is the real-input check; the installed command names the
    same file the selftest runs.
  - **Q5 asked.** The fresh `startup`, the other modes, `-p`, sub-agents, the other tools end to end, macOS, the
    commits without a CI run and this commit's own run are unknown and not counted as held.
  - **Q6 asked.** Each full run's exit code was read before its push; each quick run's exit code was read alone
    before its commit; CI was read before this section.
  - **Q7 asked.** C22's known-bad arms run on every self-conformance; a selftest with zero arms fails C22.
  - **Q8 asked.** The floor is a preventive gate. Its exits: the human's yes at the prompt, a cleanup command allowed
    there, or the user's own terminal; the hook never prints `allow`, and its own failure lets the call proceed. The
    yeses given under the floor are not counted or shown anywhere — declared, not built.
  - **Q9 asked.** CI runs read by the full SHA and the run's head compared; the window script refuses a baseline other
    than the register's; the witness equals the tree (the pre-push hook). The installed hook runs the working tree's
    file, not a pinned one (declared above).
  - **Q10 asked.** The limits above and the "Not measured" list.
  - **Q11 asked.** Classes separated: Windows and Linux for the selftest; manual and auto for V4; one drive and two
    injected drives. Not separated: the other modes, the other tools end to end, other machines.
- Undo: remove the two groups that run `disk-floor-hook.py` from `~/.claude/settings.json`.

## /preflight receipt (start path: manual — the user's 「段 2 に進む」)

- **Classification**: continuation — step 2 of the plan the user chose; it depends on the record of step 1 (`dca835e`)
  and on the hooks and tools that exist.
- **Baseline `dca835e`**: **confirmed** — `main`, one commit ahead of `origin/main` (`331bfea`), not pushed; one
  untracked folder (`bomdd/reports/count-survey-20261110/`), not touched: every `git add` names its files.
- **Current work state**: **confirmed** — open: ECO-079 (`implemented`) and ECO-129 (`filed`); ECO-129 shares
  `self-conformance.py` and the register; this ECO adds one check and does not touch ECO-129's. The last id is ECO-131.
- **Unresolved items**: **confirmed** — OBS-20261208-03 lacks ECO-VT-245 as a related case (a separate record commit).
- **Handoff state**: **reconstructable** — section 0 and `dca835e`.
- **Acceptance target**: **confirmed** — the text 「段 2 に進む」 answered (quoted at the head): file, converge, show, stop.
- **Discovered, not of the contract**: the dwell hook is in the user settings (read, not changed) and printed its lines
  at this session's compact; `--check` was not run; a
  Claude Code start with a test settings file (V4) needs the user's word; the hook semantics come from an extraction of
  the docs, not the docs' text.
- **Start decision**: **PROCEED_WITH_LIMITS** — the filing only; no manufacture. No override.

## Converge receipt (disk-floor-hook, C22 and the deletion question; 起動経路: 自発 — named in the producer's plan, which the user's 「段 2 に進む」 accepted; the user did not call it)

- 判定: **未収束** (round 軌跡: 13→4→1 — the limit of three rounds was reached without two rounds of nothing new).
  裁定質問: adopt the design as it stands, cut off here (all of it, or the parts named) / one more round / send it back.
  Manufacture waits for that word. **Ruled 2026-12-09: 打ち切り採用, all of it** (section 7).
- DoD:
  - ✔ 1 anchors — every session start/resume/clear/compact/fork; every write-capable tool call; every self-conformance.
  - ✔ 2 places — the new tool (made in piece 1); `self-conformance.py` lines 1993-2021 (the C19/C20 pattern);
    `AGENTS.md` 60-66.
  - ✔ 3 fixtures — V1's arms and its three planted defects.
  - ✔ 4 owners — thresholds: the command line in the user settings (printed at each start); installation: the user,
    shown at each start ("entry: yes|no"); the way out: the human at the prompt or in their own terminal.
  - ✔ 5 known cases — the table; K2 "cannot say".
  - ✔ 6 differences — listed; the deletion half is not delivered and is put to the user.
  - ✔ 7 reach — listed.
  - ✔ 8 rulings — collated, ECO-103 proposal 3 by its record.
  - ✔ 9 products — section 6.
- Rounds (each: the draft's claims checked against the repository, the machine and the docs' extraction, then the
  skill's questions and catalogue):
  - 1: thirteen, in six groups. Hook semantics (four): `allow` skips the user's prompts — never printed; a crash or
    timeout lets the call proceed — declared; SessionStart has `fork`; the matcher must be anchored (`Edit` would match
    `NotebookEdit`). The display's home (three): inside the dwell hook it is silent without a register and bound at
    75 s — a separate entry; K1 is covered only by the per-call check; a missing PreToolUse entry would be silent — the
    start line says whether it is there. Deletion (three): "the verdict commit has no machine event" was asserted
    without measuring (catalogue ①) — reworded as the products' part; the deletion half is not delivered — moved to the
    head and to D5; the way out under the floor was not named — D2. ECO-103 proposal 3 (one): collated by its record
    (catalogue ③). The cost per call (one): measured, 128 ms. Options on the same axis (one, catalogue ⑦): Storage
    Sense, another drive, a cap per folder, R7.
  - 2: four. Clear's dry run walks every file (line 173), so "run the dry run first" may take minutes — in D2's way out
    and in B3. Units: the user's "GB" is Windows' binary unit — the arguments are `-gib`. The "entry: yes|no" reads the
    user settings only — worded so. A drive other than the two watched is not seen — in the reach.
  - 3: one. Under `ask`, the reason is shown to the user, not to the model; the AI meets a refused call without knowing
    why when the floor is crossed mid-session — left open (whether `additionalContext` reaches the model on `ask` is not
    documented; V4 records what the model sees).
- Checked by measurement: `shutil.disk_usage` timing and figures; five Python starts; `grep` of `self-conformance.py`
  for the dwell hook's name and for `C22` (none); `dwell-session-hook.py` lines 7-10, 37, 165-171; `self-conformance.py`
  1993-2021; ViewTube `agent-disposable.ps1` 17-18, 146-147, 173, 178; ViewTube `ECO-VT-245.md:11`; improvements.md
  (OBS-20261208-03; the sections of 2026-10-10 on ECO-VT-245 and on ECO-103 proposal 3; EXP-20261010-02); the user's
  `settings.json` hooks (read only).
- Doubts, not verified — effects, and what rests on the docs' extraction: that `ask` holds a call in auto mode (V4);
  what `ask` and `deny` do under `bypassPermissions`; that a DECIDE line at a session start gets the folders put to the
  human; that the floor's prompts get space freed rather than clicked through; whether an allow rule the user adds
  ("don't ask again") overrides the hook's `ask`.
- 未収束事項: round 3's finding; D5 (the user's — ruled 2026-12-09, section 7); V4's choice between `ask` and `deny`.
