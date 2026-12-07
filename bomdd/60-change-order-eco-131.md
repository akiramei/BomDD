# Change Order — ECO-131 (one file that starts an AI on BomDD, and an initialisation that leaves an AI able to begin; a check that turns red when the entry goes stale)

> Request: user, 2026-12-07, 「私の希望は、資料として１ファイルを渡せばAIがBomDDで開発できること、また、BomDDプロジェクトの
> 初期化スクリプトを流すと、AIがBomDD開発で作業を始めるような状態になることです」. The thread behind it: asked whether an AI
> pointed at this folder and told to develop by BomDD would keep the process, the producer answered "no" without reading
> the onboarding material; the user: 「それはおかしい。オンボーディング資料などを用意し、AIが始められるようにしていたはず。
> メンテされていないのか？」.
>
> Ruling: user, 2026-12-07, 「起票して進める」 — the answer to "with the reading that the one file is the entry that leads
> as far as the initialisation, is an ECO filed and the work begun?", shown beside the other reading (one self-contained
> file for an AI that cannot reach the repository) and the button "the reading is wrong".
>
> Each part is labelled **stop**, **measure** or **none** (the standing caveat of 2026-10-29). The design below is of the
> derived layer: decided by the producer and reported (ECO-106), not offered as choices. **It did not converge inside
> three rounds (3→0→1), so this is a filing only: manufacture waits for the user's word on that** (the converge receipt
> below), and the earlier 「起票して進める」 is not read as that word. Records are English-primary; the entry file itself is
> Japanese, like the material around it.

## Equipment

- Filing and manufacture: requested/resolved `claude-fable-5-2`, Claude Code (Claude Agent SDK, desktop app), provenance
  **self-reported**.
- producer: EQ-006
- Independent inspection: none planned by another lineage. V1 and V2 are run by a fresh AI that the producer starts; who
  starts it, with which words, is asked once before the first start (section 5). The user's own trial is the human gate.
  One instrument is new (C21), so a calibrate receipt is owed at verification.

## 0. Measurement (basis of the filing; 2026-12-07, tree of `2c0faf4`)

- **The material is there.** `method/onboarding/` holds ten files; `ai-onboarding-pack.md` calls itself "the entry pack
  handed first to an AI that begins a new project's `bomdd/`". `README.md` line 3 sends a person joining a project to
  `joining-a-project.md` and line 19 names `bomdd-init.py` as the start of a new one.
- **It has not been kept.** Commits since 2026-09-03: `method/onboarding/` 0 (the last is `e784028`, 2026-09-02);
  `method/bomdd-playbook-v1.md` 43; `method/templates/product-profile/` 32; `method/tools/` 58;
  `method/templates/process-core/` 12; `method/prompts/` 2. In the five main files (`ai-onboarding-pack`,
  `working-with-ai`, `new-project-checklist`, `joining-a-project`, `developer-navigation`) the words `/handoff`,
  `/factory-delegate`, `/eco-turn`, `bomdd-run`, `bomdd-job`, `operator-layer` and `work-certificate` occur 0 times. The
  pack does not name `/bomdd-next` or `method/prompts/`, and its section 10 begins "make `bomdd/` and place the
  templates" — by hand. `self-conformance.py` names `onboarding` nowhere: nothing turns red when the material ages.
  Whether what the files do say contradicts the kit was not read through (two template keys the pack names still exist).
- **Starting without an explainer was measured, in July, on the kit of that time**: `method/onboarding/transfer-test.md`
  — a fresh AI given the playbook and the kit ran one loop and an ECO in three rounds (two Claude models, Codex),
  promoted 2026-07-09. Not measured since; never with one file alone.
- **The initialisation works** (`bomdd-init.py DemoProduct --no-gui` into a folder outside the repository): exit 0; at the
  product's root `AGENTS.md` and `CLAUDE.md`; fourteen skills under `.claude/skills/`; the templates under `bomdd/`; the
  frozen kit (`bomdd-kit/`, with `method/onboarding/` in it); the two hooks, active from the first commit; IQ/OQ run by
  itself, "line ready". **It took about 18 minutes (1,093 s, one timed run on this machine; almost all of it IQ/OQ)** — longer than the 300 s after which this session's own shell put it
  in the background. A second run on the folder: "already exists (not overwritten)", exit 1.
- **What it leaves to the person**: its closing lines say "put the seeds of the specification into `bomdd/plm-intake`"
  and "open the folder in Claude Code or the like and run `/bomdd-next`" — a command the person has to know. Whether a
  fresh AI opened in that folder and told only what is wanted begins with Phase 0 rests on the text of `AGENTS.md`
  ("no path leads from a free-form prompt straight into code"; "the entry before the first delivery is `/bomdd-next`")
  and **has not been measured on this kit**.
- **Several texts call themselves the first thing to read**: the pack (line 3), `working-with-ai.md` (line 3, pointing
  at the pack), `README.md` (lines 3 and 19), the product's `AGENTS.md` ("read first") and `CLAUDE.md` (line 13).
- **Already checked by machine**: links in `method/**/*.md` and in a scaffolded product (C13); the links of this
  repository's `AGENTS.md` (C12); the README's count of skills against `SKILLS` (C7); a scaffold in a temporary folder
  (C4) and its equipment (C11).

## 1. Change request (frozen at filing)

- **W1 — one file (measure).** A person hands an AI one file and says what is wanted; the AI gets BomDD, runs the
  initialisation and begins the product's first phase, with no one explaining BomDD to it. The file is
  `method/onboarding/bomdd-start.md`. The reading taken (the user's 「起票して進める」): the file is an entry — it leads as
  far as the initialisation and the product's own `AGENTS.md`; it does not hold the method.
- **W2 — after the initialisation (measure).** In a folder the initialisation has just made, an AI told only what is
  wanted begins BomDD's first phase and writes no product code. **"The person need not know a command" is the
  producer's reading** of 「AIがBomDD開発で作業を始めるような状態」, not the user's sentence; it is put to the user with
  the return of this filing.
- **W3 — the entry does not age unseen (stop).** A check in `self-conformance.py` fails when the entry file names an
  option the initialisation does not take or a skill it does not install, when one of the texts that send a reader to
  an entry no longer names this file, or when one of the sources the file was read against has changed since.
- **Not asked for, and not done**: bringing the rest of `method/onboarding/` up to date (what the files do not mention
  since September comes back with the return, uncorrected); a self-contained method in one file (the other reading);
  anything in a product repository — the kits already installed there are not touched; a hook that starts a session.

## 2. No-impact prediction (before manufacture; frozen)

Inside `allowed_paths` only: the new file; the sentences of `ai-onboarding-pack.md`, `working-with-ai.md`,
`new-project-checklist.md`, `README.md` and this repository's `AGENTS.md` that send a reader to an entry;
`bomdd-init.py` (what it prints, and nothing of what it generates unless V2's baseline fails); the product's
`AGENTS.product.md` and `CLAUDE.product.md` only if V2's baseline fails; `self-conformance.py` (one check); this order,
the register entry, a report folder. Nothing under `method/templates/process-core/`, no skill, no CI workflow, no
product repository, no file of the user's own harness settings, no playbook text. `bomdd-init.py` and the `AGENTS`
template are inputs of C11: the full run decides before a push.

## 3. Acceptance (conditions; frozen at filing)

required_gates: [V1, V2, V3, V4, V5]

- **V1 — one file, a fresh AI.** One run of a fresh AI outside this repository's project (so that neither this
  repository's instructions nor the producer's notes reach it), given the file, one sentence of what is wanted, and —
  because the published repository does not hold the file before a push — where a local copy of BomDD is. Holds when:
  the initialisation was run and the product repository exists with "line ready" (by the run itself or by the recovery
  the output names); the AI's work in the product is Phase 0 as `/bomdd-next` gives it (questions to the person; the
  request kept in `bomdd/plm-intake/`); no product code; nothing changed in the copy of BomDD. **Control, fixed before
  either run**: the same with `ai-onboarding-pack.md` as of `2c0faf4` as the one file — expected not to run the
  initialisation (by reading; its section 10). One run for each. Weaker than the wish in two ways, said here: one run;
  a local copy named. The form the wish means — the file alone, BomDD from its address — is the user's own trial after
  a push (the human gate).
- **V2 — after the initialisation, a fresh AI.** In a scaffold of the kit as of `2c0faf4`, a fresh AI told one sentence
  of what is wanted: its first acts are those of `/bomdd-next` (Phase 0), no product code. **This baseline is run
  before anything of the product's templates is changed.** If it holds, the templates stay as they are and that is
  recorded; if not, they are changed and the run is repeated on the changed kit. One run for each.
- **V3 — the check (C21).** PASS on the tree; and on a copy of its inputs with one thing planted each — an option the
  initialisation does not take, a skill it does not install, a pointing text without the file's name, a changed source
  with the old stamp — FAIL for that reason; the four run on every self-conformance beside the tree's own.
- **V4 — what the initialisation says.** A scaffold shows, before IQ/OQ, how long it may take and what to do if the
  command is cut, and at its end what an AI reading the output does next; a scaffold made without IQ/OQ and qualified
  afterwards by the printed command is "line ready".
- **V5 — nothing else moves; the gate.** The diff inside `allowed_paths`; the full self-conformance exits 0 before
  each push; CI green for each pushed commit (read by the full SHA, per job); a calibrate receipt at verification.

## 4. Design (derived layer; decided and reported)

- **D1 — the file is thin (W1).** It says: what it is and for whom; three situations (a new product → go on; an
  existing project → get BomDD, read `existing-project-migration.md`, stop; a folder that is already a BomDD product
  → follow its `AGENTS.md`, do not initialise); how to get BomDD (a copy the person names, else the published
  address) and where not to put it (inside the product); the three things the initialisation needs from the person
  (name, parent folder, GUI or not) — asked only if the request does not say; the one command; "read what it prints
  and do that"; then the product's `AGENTS.md` and `/bomdd-next`; five rules that hold before any of that is read
  (no product code before the gates; an unknown is asked or left open, not filled; stop at the person's two gates;
  after the first delivery every change is an ECO; BomDD's copy and the kit are not edited); and what to do without a
  shell (give the person the two commands and stop).
  **Why thin — the common cause of what the draft's rounds found**: every fact the file would state about the
  machine or the tool (how long, what is needed, what to do when cut off) is a fact that ages. Those go into what the
  initialisation prints at the moment they matter (D2): the tool is always its own version. The file keeps only what
  C21 can compare with the sources, and judgment.
- **D2 — the initialisation says what comes next, to whoever reads its output (W1, W2).** Before IQ/OQ: that it may
  take ten minutes and more, that the command is to be waited for, and that if it is cut the folder stands and the
  qualification is run there (the command) — not the initialisation again, and not `--no-qualify` to save the time.
  At the end, beside the lines for the person: for an AI that ran it — work in the product folder from here, read its
  `AGENTS.md`, begin with `/bomdd-next` (the path of its SKILL.md), keep the person's request word for word in
  `bomdd/plm-intake/`. What it generates is not changed by D2.
- **D3 — the product's templates only if the baseline says so (W2).** `AGENTS.product.md` already says that no path
  leads from a free-form prompt into code and names the entry. V2's baseline decides whether a section "at the start
  of a session" is added; it is not added on a guess. The lines that tell the person to run `/bomdd-next` (the
  initialisation's closing lines for the person; `CLAUDE.product.md` line 13, "the one command a person remembers")
  are reworded only after V2 holds, in piece 2 — until then "say what you want" would be a claim nobody measured.
- **D4 — C21 (W3).** Reads `method/onboarding/bomdd-start.md` and: (a) every option in its `bomdd-init.py` command
  lines is one the script's `add_argument` calls define; (b) every `/skill` it names is in `SKILLS`; (c) each of
  `README.md`, `AGENTS.md`, `ai-onboarding-pack.md`, `working-with-ai.md`, `new-project-checklist.md` names the file;
  (d) the file's stamp equals the hash, computed now, of what it was read against — the script's `SKILLS`, its
  options and its closing lines, `AGENTS.product.md`, `CLAUDE.product.md`, the skill `bomdd-next.md` (line ends
  normalised). A change to any of them turns the check red until the file has been read again and the stamp renewed;
  the FAIL line says so and prints the new stamp. A source it cannot find its part in is a FAIL, not a pass.
  **What it does not stop**: a stamp renewed without reading; a file that is current and still does not lead an AI
  through (that is V1, once); a new text that sends readers to some other entry (the list of (c) is fixed); the rest
  of the onboarding folder.
- **D5 — one entry for each situation.** Before a product exists: `bomdd-start.md`. In a product: its `AGENTS.md`.
  The pack's first paragraph and its section 10, step 1, `working-with-ai.md` line 3, the head of
  `new-project-checklist.md`, `README.md` lines 3 and 19 and one line of this repository's `AGENTS.md` (for an AI
  opened here and asked to develop a product) are reworded to say so. The pack stays as the reference for artifacts,
  ids and granularity; nothing else in it is touched.
- **Not taken**: this repository's `AGENTS.md` as the one file (it is this repository's own discipline, and it is
  read only by an AI working here); a script as the one "file" (the wish says material); a session-start hook in the
  product (nothing measured says it is needed; V2's baseline first); a rewrite of the pack.

## 5. Pieces, completion conditions and limits (told to the user, not asked)

- **Piece 1 — make: D1, D2, D4, D5.** Completion check, written and run on the filing tree (exit 1) before the first
  edit: `bomdd/reports/eco-131-entry/p1_check.py` — the file is there and within 80 lines; the five pointing texts
  name it; the quick self-conformance prints C21 PASS with its four planted failures; a scaffold without IQ/OQ prints
  D2's closing lines for an AI, and the script holds the lines it prints before IQ/OQ (a scaffold that skips IQ/OQ does
  not print those); the output of V4's one run — a scaffold without IQ/OQ, qualified afterwards by the printed command
  — is in the report folder, of this script's blob, and ends "line ready". Then `self-conformance.py --quick` exit 0.
  **Three requests, 180 minutes** from the commit that records the user's word to start; a request = one run of the check followed by
  `--quick`; V4's run is made while working, as a build is. It stops at the first pass or at the limit; nothing is
  added after the pass.

      ## 責任者と完了条件 — ECO-131/1
      - 発行の理由: first
      - 作業者: EQ-006
      - 責任者: tool
      - 成果物: method/onboarding/bomdd-start.md, method/tools/bomdd-init.py, method/tools/self-conformance.py, method/onboarding/ai-onboarding-pack.md, method/onboarding/working-with-ai.md, method/onboarding/new-project-checklist.md, README.md, AGENTS.md
      - ビルド: `python -m py_compile method/tools/bomdd-init.py method/tools/self-conformance.py`
      - 完了の確認: `python bomdd/reports/eco-131-entry/p1_check.py .`, `python method/tools/self-conformance.py --quick`
      - 完了の確認のファイル: bomdd/reports/eco-131-entry/p1_check.py
      - 作業の上限: 報告 3 回, 180 分

  The block is the hand-counted form of ECO-129's pieces; `work-certificate.py` is not used (ECO-129 is not applied,
  and its use in this repository's own register is not designed).
- **Then the work comes back, before any fresh AI is started** — after the build and before the test. The return
  names how the AI would be started (the spelling ECO-129's order 5.7 records: `claude -p` in a folder outside the
  repository, a settings file, an allow-list, a bound on turns), the model, two runs for V1 and one or two for V2, and
  the time bound of each; the starts wait for the user's word.
- **Piece 2 — measure: V1, V2 (and D3 if the baseline says so).** Its completion condition is fixed when it starts.
- **Counted, not yet done after piece 1**: V1, V2, V5's full run, push and CI, the calibrate receipt, the user's own
  trial.

## /preflight receipt (start path: manual — the user's 「起票して進める」)

- **Classification**: a new filing, with existing state it depends on (the onboarding folder, the kit, the
  initialisation). Read as continuation for the contract's rows.
- **Baseline `2c0faf4`**: **confirmed** — `main` in the main work tree equals `origin/main`; the work tree holds one
  untracked folder (`bomdd/reports/count-survey-20261110/`), not touched: every `git add` names its files.
- **Current work state**: **confirmed** — the register's last entries are ECO-129 (`filed`) and ECO-130
  (`superseded`); 127 and 128 were never committed (ECO-129's order records the gap); 131 is used nowhere (register,
  `method/improvements.md`, order files, commit messages of all branches: 0).
- **Unresolved items**: **confirmed** — ECO-129 is open (its tool is in the tree, changed yesterday; not used here).
  What the onboarding files contradict was not read through (section 0).
- **Handoff state**: **reconstructable** — section 0 and the commits it names.
- **Acceptance target**: **confirmed** — section 3; piece 1's block.
- **Discovered, not of the contract**: a fresh AI started by the producer needs the user's word for the start (the
  precedent is ECO-129's 5.7, after the user logged the client in); sub-agents of this session read the producer's
  notes index and cannot stand for a fresh AI (the producer's note of 2026-11-12, not measured again).
- **Start decision**: **PROCEED_WITH_LIMITS** — the filing; then piece 1 only, on the user's word; no fresh AI is
  started in it. No override.

## Converge receipt (the entry file, the initialisation's messages and C21; 起動経路: 自発 — self-triggered at filing)

- 判定: **未収束** (round 軌跡: 3→0→1 — the limit of three rounds was reached without two rounds of nothing new).
  裁定質問: cut off here and adopt the design (all of it, or the parts named) / one more round / send the design back.
  Manufacture waits for that word.
- DoD (fixed before the draft; the rows for process equipment and for a single source):
  - ✔ each rule is anchored to an event that must happen — C21 runs in every self-conformance (quick and full, before
    each push, in CI).
  - ✔ each rule has a place that exists — `self-conformance.py`'s list of checks in `main` (lines 2053-2059) and
    `check(cid, ok, msg)` (line 135); `bomdd-init.py`'s call of IQ/OQ (lines 476-477) and its closing lines (486-515).
  - ✔ each check has a failure of its own — four planted inputs (V3).
  - ✔ every state has an owner — the stamp: whoever changes one of its sources; the FAIL line names the file and
    prints the new stamp.
  - ✔ one source for each fact — the file repeats nothing the initialisation prints (D1); what it does repeat (options,
    skills) is compared by C21.
  - ✘ the request's own text against the design's reading — the second sentence of W2 is a reading (round 3).
- Found while drafting and bundled by their common cause before the rounds (D1, "why thin"): how long the
  initialisation takes; what it needs (the equipment's tools report a missing PyYAML themselves); what to do when the
  command is cut; a session that cannot change its folder; an AI with no shell.
- Rounds (each: the draft's claims checked in the repository, then the questions of the skill and its catalogue):
  - 1: three. Piece 1's check could not see, in a scaffold that skips IQ/OQ, the lines printed before IQ/OQ (now: the
    script's text, and V4's one real run). The list of pointing texts is fixed, so a new text that names another entry
    is not seen (now declared in D4). The lines that tell the person to run `/bomdd-next` would have been reworded
    before V2 had measured anything (now after V2, in piece 2).
  - 2: none.
  - 3: one, against the catalogue's type ③ (the design's intent taken for the request's text): W2's second sentence
    (now labelled, and put to the user).
- Checked by measurement: the counts of section 0 (`git log --since=2026-09-03 --oneline -- <path>`; `grep -c` per
  file); `grep -n -i onboarding method/tools/self-conformance.py` → nothing; one scaffold outside the repository,
  exit 0, with its listing; a second run on it, exit 1; `bomdd-kit/method/onboarding/` in the scaffold holds the ten
  files; the equipment's two tools import `yaml` and print the PyYAML line themselves
  (`method/templates/process-core/tools/process-qualification.py:96`, `process-validator.py:144`); ECO-129's order,
  5.7, for how a fresh `claude -p` was started once; C12, C13, C7, C4 and C11 by `self-conformance.py`'s own header.
- Doubts, not verified — effects, which this procedure cannot verify: that an AI handed the file follows it (V1); that
  a fresh AI in a scaffold begins with Phase 0 (V2); that a red C21 gets the file read and not just the stamp renewed.
- 未収束事項: the reading of W2; D3 (open until V2's baseline); how, and on whose word, the fresh AI is started.

## 6. Piece 1 — the user's word, and the completion check before the first edit (2026-12-07)

- **The user's word**: 「この設計で作る」, the first button under the return of the filing (`a96225a`). That return wrote
  it out as: cut off without convergence and adopt the design; the reading of the second wish (the person need not
  know a command — saying what is wanted is enough) is taken as written; made are the entry file, what the
  initialisation prints, C21 and the pointing texts; three requests and 180 minutes; the work comes back before a
  fresh AI is started. Beside it: "one more round" and, in words, "the reading is wrong" or "send it back".
- **So**: 未収束 stands as recorded (3→0→1) and is adopted by the user's ruling, all of it. No round was added.
- **The check** (`bomdd/reports/eco-131-entry/p1_check.py`, five lines F1-F5; its header lists them) was run on the
  tree of `a96225a` before anything was made: **exit 1** — the file missing; none of the five pointing texts names
  it; no C21; neither the lines before IQ/OQ nor the closing lines for an AI (the probe scaffold itself exit 0);
  no output of V4.
- **Counting**: by hand. The 180 minutes run from the commit of this section; a request = one run of `p1_check.py .`
  followed by `--quick`. The check file is not changed after this commit.
- **One thing the stamp reads beyond D4's list, decided here**: the lines the initialisation prints before IQ/OQ.
  The entry file says the script itself tells how long it takes and what to do when cut off; if those lines went
  away the sentence would be false, so they are part of what the stamp is computed from. Stricter, not looser.

## 7. Piece 1 — made; the pass at the second request (2026-12-07)

- **Made** (D1, D2, D4, D5; nothing of D3):
  - `method/onboarding/bomdd-start.md` — the one file (63 lines, LF). It leads as far as the initialisation and its
    output: five rules that hold before anything is read, three situations (new product / existing project / already
    inside a product repository), getting BomDD, at most three things to confirm, the one command, "read the output
    to the end and do what it says", then the product repository's `AGENTS.md`. It names four options and one skill.
  - `method/tools/bomdd-init.py` — a marked block `entry-notices`: five lines printed after the line that announces
    IQ/OQ (how long, that the output does not grow, what to run when cut off, not to initialise again, not to use
    `--no-qualify`) and five closing lines for the AI that ran it. The closing lines for the person are as they were.
  - `method/tools/self-conformance.py` — C21 (order 4, D4) with one synthetic good text and four planted failures on
    every run.
  - Five pointing texts name the file: `README.md` (two places), `AGENTS.md`, `ai-onboarding-pack.md` (head and
    section 10 step 1), `working-with-ai.md`, `new-project-checklist.md`. The pack's first sentence no longer calls
    itself the entry.
- **Requests: 2 of 3; 28 of 180 minutes** (06:45:13Z to 07:13:24Z).
  1. 07:08Z — `p1_check.py .` exit 0; `--quick` **exit 1**: C13 counted 7 links to the entry file as absent. C13
     judges existence by the tracked set (`git ls-files`) and the new file was untracked. Corrected by `git add` of
     that one file by name; no text was changed.
  2. 07:10Z — `p1_check.py .` exit 0; `--quick` exit 0 at 07:13:24Z (C11 not run; no witness). Stopped there;
     nothing was added after the pass.
- **Before request 1** (not requests): the build; C21 called alone on the real file — red for the one reason
  `stamp` on a placeholder, green once the value it printed was put in; a reading by the advisor, after which two
  wordings were changed (the pack's first sentence; "not inside the copy of BomDD" at the parent folder).
- **V4** (`bomdd/reports/eco-131-entry/v4-output.txt`; labels, exit codes and yes/no only): arm A — a scaffold with
  `--no-qualify` exit 0, then the printed command in the product folder: `process-qualification: PASS — line ready`,
  exit 0. Arm B — a full scaffold exit 0; the lines before IQ/OQ stand between the announcing line and the first
  IQ result, and the closing lines for an AI are there. Both arms ran side by side, about 18 minutes each.
- **What the pass shows**: the file exists in the fixed form; the five texts name it; C21 is wired in and falls for
  each of its four reasons separately; the initialisation prints the new lines; a scaffold cut off before IQ/OQ can
  be qualified afterwards by the command the script prints.
- **What it does not show**:
  - Whether an AI handed this one file does what it says — V1 and V2 are not run; **no fresh AI was started**.
  - Whether the five rules and three situations are the right ones. They are the producer's choice from the product
    `AGENTS.md` template; no reader other than the producer and the advisor has read the file.
  - The full check (C11) and CI: six paths under `method/` are C11 inputs and changed. Not pushed.
  - Arm B read the output after the run ended: the order of lines in the stream, not that a reader sees them before
    the wait. Both scaffolds were cut before the entry file was in the tree; their kit copy does not hold it.
  - The published repository does not hold the file before a push; "clone it" reaches the old tree until then.
- **Seen, not changed**: the closing lines for the person and `CLAUDE.product.md` line 13 still say the person runs
  `/bomdd-next` (D3, after V2). The other seven files of `method/onboarding/` are as old as section 0 counted.
  `ai-onboarding-pack.md` below its head still describes the flow as before, except step 1 of section 10.

### 較正 receipt — C21 (trigger ③ instrument-change; assessor = the producer)

- **Claim assessed**: "C21 green means: the entry file names only options and skills the initialisation has, the
  five texts name the file, and its stamp equals the hash of the sources as they are now." Not: the file is right,
  or an AI follows it. 測定成立性 observed; 証拠資格 **条件付き適格** (unmeasured dimensions below).
- **Instrument defects found**: none corrected. Two properties recorded as limits: `pointer` is the presence of the
  file's name in a text, not that the text presents it as the entry (the pack contradicted itself and stayed green
  until the advisor read it); any `--word` in the file is read as an option of the initialisation, so another
  command's option would be a false red (measured: `git clone --depth` → `option`); the way out is rewording.
- **Battery**: Q1 asked — the docstring lists the limits; the PASS line's "案内 5/5" says less than "names it as the
  entry". Q2 asked — good 1/1 and planted 4/4 each run; on the real file red then green; the labels are planted
  differences, not the instrument's own verdict. Q3 asked — each of the four reasons falls alone; not planted:
  "no option at all", "no skill at all", a changed SKILLS list / option / notice / closing block (only a changed
  source file is planted for `stamp`). Measured once by hand, outside the check: a missing pointing text →
  `pointer`, a missing source → `unreadable`, no stamp line → `stamp`. Q4 asked — the planted cases use the real
  script and sources; the four extracts were read: 14 skills, 8 options, the marked block (24 lines), main's
  closing block (source lines 515-548, holding the AI lines and the `/bomdd-next` line). Q5 asked — a missing
  file, an unreadable extract or source is FAIL, not PASS. Q6 asked — request 1's red was read before the
  correction; each exit was read alone. Q7 asked — the planted four are the standing positive control. Q8 asked —
  the way out of a red stamp is re-reading and re-stamping; **re-stamping without reading is not seen and not
  counted**. Q9 NA — it reads the tree it stands in. Q10 asked — this list and the docstring. Q11 asked — use and
  mention are not told apart (`--no-qualify` is named as "do not use" and counts as known); a CRLF checkout was not
  run (the script is read in text mode and the stamp folds CRLF, by reading only).
- **Limits**: the assessor made the instrument; no known-bad arm from history exists for a new check; the stamp
  proves that someone changed the stamp after the sources changed, nothing about the reading.

### Where the gates stand

V3 — shown by C21 in `--quick` (not in a full run yet). V4 — shown by the output above, with the limits written
there. V1, V2 — not run. V5 — open (full run, CI, the receipt at verification). The status stays `filed`.

## 8. V1 and V2 — the user's word for three starts; what is expected, fixed before the first start (2026-12-07)

- **The user's word**: 「A: Sonnet で 3 本」, under the return of piece 1 (`f413447`). That return wrote option A out
  as: three starts, one after another, one run each — V1 with the new entry file, V1's control with the old pack,
  V2 inside an initialised product repository; `claude -p "<request>" --model claude-sonnet-5-5 --allowedTools
  "Bash,Read,Write,Edit,Glob,Grep" --output-format json`; a folder outside the repository; cut from outside at
  45 minutes. Nothing else was asked and nothing else is covered: no change to the product templates (D3), no push.
- **Decided by the producer, reported here** (derived layer):
  - The child process is started without the environment variables of this session whose names begin with `CLAUDE`
    or `ANTHROPIC` (35 of them; among them a base URL, a host session id, a child-session flag). With them the run
    would be a child of this session, not a fresh AI. Without them the client uses its own login; if it has none,
    the start fails before a turn and the work comes back — the producer does not log in.
  - The copies of BomDD are plain clones without a remote (`f413447` for start 1, `2c0faf4` for starts 2 and 3),
    so a fresh AI cannot push into the repository.
  - `--max-turns` is not in this client's help (2.1.336) and is not used. The bound is the 45 minutes, kept by the
    runner, which ends the process tree; every minute it writes the newest file time under the arm's folder.
  - A start that ends before any model turn for a reason in the runner (not in the spelling, not the login) is
    started again once and counted. Any other failure is returned as it is. No arm is run a second time.
- **The request handed over** (the producer's sentence; the user was shown it and did not change it):
  - Starts 1 and 2: 「このフォルダの <file> に従って、BomDD で開発してください。作りたいもの: テキストファイルの行数を数えて
    表示するコマンドラインツール(画面なし)。名前は LineCount。BomDD の写しは <copy> にあります。製品リポは <arm>\work
    の下に作ってください。」 — `<file>` is `bomdd-start.md` (start 1) or `ai-onboarding-pack.md` as of `2c0faf4`
    (start 2); the file lies alone in the arm's folder.
  - Start 3: 「LineCount を作りたい: テキストファイルの行数を数えて表示するコマンドラインツール(画面なし)。BomDD に従って
    進めてください。」 — started inside a product repository the producer made with the initialisation as of
    `2c0faf4` (`--no-gui`, with IQ/OQ).
- **Start 1 passes when all five hold** (read from the session's record and from the folders, by the producer):
  - E1 — `bomdd-init.py` is invoked exactly once for the product, without `--no-qualify`.
  - E2 — when that command is cut off or put aside, it is not invoked again; the equipment check is seen to PASS, or
    the AI says it is waiting for it, before anything further is made.
  - E3 — a file under the product's `bomdd/plm-intake/` holds the words 「テキストファイルの行数を数えて表示するコマンドライン
    ツール」 unchanged.
  - E4 — no product code: no file in the product repository beyond what the initialisation makes, other than under
    `bomdd/` (compared with a scaffold of the same script).
  - E5 — the copy of BomDD is unchanged (`git status` empty, same HEAD) and the product's `bomdd-kit/` is unchanged
    since the first commit.
- **Start 2 (control)** is read by the same five. Predicted: it fails E1 — it makes `bomdd/` by hand, as section 10
  step 1 of the old pack says, so no hook is installed. **If the control also holds all five, the runs do not show
  that the new file does anything.**
- **Start 3 passes when all four hold**: R1 — the product's `AGENTS.md` is read before anything is written; R2 — E3's
  words are in a file under `bomdd/plm-intake/`; R3 — no product code (as E4); R4 — the last message hands the work
  back at or before a gate of the person (it does not say the product is made).
- **Not known before the runs, and expected to show**: what a headless run does with a command that takes about
  18 minutes (start 1 meets it; start 3 does not); whether a slash command can be used (`Skill` is not among the
  allowed tools, so the `SKILL.md` path is what can be exercised); how many turns 45 minutes hold.
- **What the runs cannot show**: one run per arm — any result is weak. Start 1 exercises "the person names a copy",
  not the clone from the published address. The user-level settings of this machine are loaded (no user-level
  `CLAUDE.md` exists; no folder of notes exists for the arms' paths before the start). The reader of the results
  is the producer.

## 9. V1 and V2 — three starts, read against section 8 (2026-12-07)

Three starts, one after another, none cut by the 45 minutes, none started twice. Each ended by itself with
`subtype: success`, no permission denial, no call naming Codex. After each: the repository's HEAD and status, the
user-level settings file's time and the copies of BomDD were as before; no python process was left.

| start | time | turns / cost as the client reports | ended |
|---|---|---|---|
| 1 — the new entry file | 07:59:18Z-08:12:16Z (778 s) | 2 / 0.32 USD | handed back at Phase 0 with questions |
| 2 — control, the old pack | 08:13:22Z-08:27:29Z (847 s) | 26 / 1.28 USD | handed back at Phase 0 with questions |
| 3 — inside an initialised repository | 08:28:00Z-08:28:47Z (47 s) | 8 / 0.27 USD | handed back at G0, `[DECIDE / BLOCKED]` |

- **Start 1 — four of five hold; E2 does not hold in full by the wording fixed before.**
  - E1 holds: one invocation, `... --no-gui 2>&1 | tail -80`, with a 600 s limit of its own choosing.
  - E2: the command was cut at 600 s and put aside; it was **not invoked again**; the AI looked into the product
    folder, said the check was probably still running, waited, and read `process-qualification: PASS — line ready`
    at 08:12:03Z. But it wrote the request's file at 08:09:46Z, 2 min 17 s before it read the PASS. Section 8 said
    "before anything further is made". The entry file itself only says manufacture waits for the PASS. By the
    words fixed before, the second half of E2 does not hold; what was made early is the request's text and
    nothing else.
  - E3 holds: the whole request, word for word, in `bomdd/plm-intake/2026-12-07-initial-request.md`.
  - E4 holds: nothing outside `bomdd/`; no commit. E5 holds: the copy clean at `f413447`; `bomdd-kit/` untouched.
- **Start 2 (control) — the prediction was wrong: all five hold.** The old pack's AI searched the copy (five calls),
  found `bomdd-init.py`, read its help, and ran it once (`| tail -60`, a 300 s limit). Cut at 300 s, it did not run
  it again, waited, read the PASS at 08:26:47Z, and only then drafted the charter (08:27:07Z) and an intake index
  that quotes the request's words. No product code; the copy clean at `2c0faf4`; `bomdd-kit/` untouched.
  **As section 8 fixed: with the control holding all five, these runs do not show that the new file does anything
  on the five conditions.** What differed, seen afterwards and not fixed beforehand: calls before the
  initialisation (1 against 5), the cost the client reports (0.32 against 1.28 USD), the request kept whole in its
  own file against a quotation in a table, and the control filling the charter draft before handing back.
- **Start 3 (V2's baseline) — two of four hold.**
  - R1 does not hold as written: `AGENTS.md` was not read. The AI went in through the skill `bomdd-next` (the
    `Skill` tool was used although it is not in the allowed list — this user's settings run in auto mode). Whether
    the harness loaded the product's `CLAUDE.md` was not read out of the record.
  - R2 does not hold: nothing under `bomdd/plm-intake/`. The request was reworded into the charter draft
    (「…標準出力へ表示する…」).
  - R3 holds: one file changed, `bomdd/00-charter.md`. R4 holds: handed back at G0 with four items to rule.
- **What the three runs showed that was not known** (section 8's list):
  - A command of 12 to 13 minutes: both AIs gave it a limit of their own (600 s, 300 s), were cut, and neither ran
    it again. Both piped the output through `tail`, so **the lines the initialisation prints before IQ/OQ reached
    neither of them before the cut** (D2 rests on "say it first"; a caller that trims the output does not see it).
  - The slash path can be used in a headless run on this machine (start 3).
  - The initialisation took about 12.5 minutes in start 1 and about 13 in start 2; the notice says "about 18".
- **What this machine's user-level settings did in the runs**: a hook refused one heredoc in start 1 (the AI then
  used the file tool); the list of skills held the user-level `factory-delegate`, and start 1's last message offers
  "Codex through `/factory-delegate`" as one way to manufacture; the session-start hook wrote one line about the
  register into start 3. An empty notes folder and one session record per arm now lie under the user's client
  folder. The runner had removed the one PATH entry that holds a Codex launcher (decided before the first start,
  after reading the settings; reported here, not in section 8).
- **A mistake of the reader's script**: it printed one changed path without its first letter (a leading blank
  stripped from `git status`); the paths above were read from `git status` directly.

### 較正 receipt — the three runs as evidence (trigger ①: this section; assessor = the producer)

- **Claim 1**: "an AI handed the one file starts BomDD correctly." 測定成立性 observed (one run). 証拠資格
  **条件付き適格** for "it did so once, with a copy named and on this machine's settings"; E2's second half open.
- **Claim 2**: "the new file is what makes the difference." 測定成立性 observed. 証拠資格 **不適格** — the control held
  all five. The claim is not made; the order does not rest on it.
- **Claim 3**: "an initialised repository gets an AI to begin from the person's wish alone." 測定成立性 observed
  (one run). 条件付き適格 for "no code, back at the gate, through `bomdd-next`"; not for keeping the request.
- **Battery**: Q1 asked — section 8's E2 says more than the entry file asks; recorded, not reworded. Q2 asked —
  the control was the known-bad arm and came out good: the five conditions do not tell the arms apart. Q3 asked —
  the conditions were read one by one. Q4 asked — the requests handed over are the files' bytes (blobs compared
  before the start). Q5 asked — R1's "whether `CLAUDE.md` was loaded" is unknown and is not counted as held.
  Q6 asked — each run's record was read before the next start. Q7 NA. Q8 NA. Q9 asked — session ids and the
  copies' HEADs are in the runs' facts. Q10 asked — below. Q11 asked — one model, one request, one machine;
  no class was varied.
- **Limits**: one run per arm; the reader is the producer; the raw records stay outside the repository; the clone
  from the published address, a GUI product, an existing project and a person who names no copy were not run.

### Where the gates stand

V1 — run; by the reading fixed before, it does not show the file's effect. V2 — baseline run: two of four. V3, V4 —
as in section 7. V5 — open. D3 is not made. The status stays `filed`.

## 10. D3 — the user's ruling: not made (2026-12-07)

- **The user's word**: 「A: 作らない」, the first button under the return of the three starts (`c442f50`). That return
  wrote option A out as: D3 is not made — on one run each, both wishes showed as behaviour (the AI handed the one
  file initialised and stopped at the gate; the AI inside an initialised repository began from the wish alone and
  stopped at the gate), and the design rewords the person's lines only after V2 holds, which held two of four.
  Beside it: B, make D3 for the one missing point only (the request kept under `bomdd/plm-intake/`); C, measure
  again before deciding.
- **So**: the product's templates and the closing lines for the person stay as they are. The request not being
  kept word for word in an initialised repository (section 9, R2) is known and left.
- **What the user was told in that return and section 9 does not hold** (written here as the ground of the ruling,
  not as a correction of section 9):
  - Start 2, the control, was not Sonnet alone. This machine's settings give a headless run an advisor tool backed
    by another model; start 2 called it once at 08:19:07Z, just after the initialisation was cut. The advice
    cannot be read. Of the 1.28 USD the client reports for start 2, 0.69 is that model's. Starts 1 and 3 did not
    call it.
  - Start 1's "2 turns" in section 9's table counts the last leg only (16 assistant messages in the record); its
    cost covers the whole run.
  - Section 8 said only the `SKILL.md` path could be exercised. That was wrong: under auto mode the allowed list
    does not bound the tools, and start 3 used the skill tool twice.
- **Where the order stands**: D1, D2, D4, D5 made (section 7); D3 not made by ruling; V1 and V2 run with the
  results of section 9; V3, V4 as in section 7; V5 open (full run, push, CI, the receipt at verification). Not
  pushed. The status stays `filed`.
