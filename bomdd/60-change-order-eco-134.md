# Change Order — ECO-134 (the product's standard is one page: the AI fills what the specification leaves open and reports it; people approve once, on the real thing; measured again on the subject BomDD lost on)

> Request: the user, 2026-12-17. The manager rates a rival harness highly and asks what became of BomDD. On its policy:
> 「新ハーネスは強制的に守らせません。AIの創造性を最大限に生かせるために、仕様に無い空白を埋めます。ただし、埋めたことを人間に報告し、
> 事後承諾を許します。守らないが、沈黙はさせない、という方針」. To the proposal of §1: 「作り直して再戦」.
>
> Records are English-primary. ECO-133 stays open; its W1 to W7 are kept and not changed here.

## Equipment

- Filing: requested/resolved `claude-fable-5-2`, Claude Code (desktop app), provenance **self-reported**.
- producer: EQ-006

## 0. Basis

A comparison made outside this repository on 2026-12-13 (one small change to an existing product, then the product made again
from the documents the change left; one run per method): BomDD took 16:50, the longest of four; asking the AI directly 12:04;
the shortest 5:26. Of BomDD's 9:11 for the change, 18 seconds wrote code, 249 tested and 147 kept records. The product made
again from BomDD's documents met 14 of the 43 checks of compatibility with the old one, and had to be repaired.

## 1. Change request (frozen at filing)

As shown to the user and accepted:

- **P1 — what the specification leaves open.** The AI fills it, goes on, and reports it. (Was: ask, or leave it undecided.)
- **P2 — approval.** Once, on the real thing, with what the AI decided beside it. (Was: the ruling and the golden.)
- **P3 — asked first.** Only the purpose, what was already agreed, and what cannot be undone.
- **P4 — machine checks.** They look for a change that was not reported, not for a step that was not followed.
- **P5 — entry.** A request in ordinary words starts the work; the AI chooses the way.
- **P6 — purpose.** Written once at the start in the user's words, and read again at the end; no work outside it.
- **P7 — lessons.** Only one that changes a later decision, kept by the AI.
- **P8 — compatibility.** The promises the change touches stand in the specification as concrete examples, so that the product
  can be made again without its code.

Not in it, so not changed: ECO-129's certificate (R9), the two-gate rule and every other rule of the heavy track, process-core.

## 2. Pieces

- **Piece 1 — the smallest form, then the measurement.** `AGENTS.product.md` holds the whole procedure of an ordinary change;
  `CLAUDE.product.md`, `change-management.md` and `eco-file.md` send an ordinary change there; `bomdd-start.md` and the
  initialiser's notices follow P1 to P3 and do not wait for the equipment's qualification, which runs behind the work.
- **Piece 2 — P4's check.** Made after the measurement shows what goes unreported. Until then P4 is not met.
- The rest (the other skills, the playbook, the onboarding pack) after the user has seen the numbers.

Decided by the AI in piece 1 (P1 applied to itself):

- An existing product is entered by `--skills-only --no-qualify` and no migration of its old documents; the specification grows
  from what each change touches.
- The initialiser leaves `structure_check` (E12) off when the product has no `30-ebom.yaml`. Found by walking the page through on
  a toy: the acceptance commit was always blocked, because there is no BOM to measure. The checker itself is not changed.
- What goes to the heavy track: moving or deleting stored data, changing a published interface, authentication and safety, what
  cannot be undone, or on request.
- One entry in the register is the whole record of an ordinary change; no order file, no separate review.
- The list in step 2 (results, interface, storage, failure) was written by a producer who had read which checks BomDD failed
  before. It names kinds, not this subject's items; another subject has to show that it is general.

## 3. The measurement (frozen before piece 1 is written)

- **Place.** Outside this repository, on copies. The originals are not written to; the judges, the task and the brief are
  used unchanged, except that a new arm's letter is admitted and its files listed. Nothing of theirs is committed here.
- **Arms.** E: the kit of piece 1's commit, installed by following `bomdd-start.md`. C: the task given directly. Two runs each, in the order
  E, C, E, C, one at a time. C is run again because the old prompts cannot be read and the program that runs the model is
  not the same; the model and its effort are the same.
- **Stages.** Installation (E only); the change; the judge of the change; the product made again by a new session from the
  task and what the change left under `bomdd/` (E) or the task alone (C); the judge of it; if it fails, one repair with
  the recovered contract that all earlier methods were given, and the judge again.
- **Time.** The wall clock of each whole run, from its start to its exit, plus the judges'; and the old instrument's marks,
  which leave out the start and the last reply. Both are reported, and the installation apart.
  (Added before any run.) The limits below are read on the old basis, the one 16:50 and 5:26 were counted on: first mark to
  `done`, plus the judges, plus 52.3 seconds for the recovered contract when it is used.
- **Read as.** Better than before: E's total under 16:50 and not over 1.2 times C's. P8 works: more than 14 of 43 at the
  first attempt; fully, 43 without a repair. Level with the shortest: 5:26 or less. Every run is reported, also a failed one.
  When the instrument fails, not the product, the run is undecided; it is repaired, run again in the same place in the order,
  and reported as such. The total of a run whose change the judge refused is not set beside 16:50.
- **What the numbers will not show.** The producer has read which checks failed before; the sessions are not told, and the
  standard's text names no item of the subject. Two runs are not a distribution. The subject is one small function. All the methods
  wrote down their assumptions when told to, so this subject does not show P1's or P4's difference.

## 4. Acceptance

required_gates: [V1, V2, V3, V4]   # V4 added with piece 2 (§6)

- **V1** — piece 1 is in the kit; `--quick` exits 0.
- **V2** — the measurement of §3 is run and reported whole.
- **V3** — the full self-conformance exits 0 before a push; CI is green for the pushed commit.

## 5. Result of the measurement (2026-12-17, all four runs)

Old basis of §3, minutes and seconds. No run failed as an instrument; the judge accepted all four changes.

| Run | Installation (wall) | Change | Made again, first version | Contract and repair | Total | Old compatibility, first version | Wall clock of the total |
|---|---|---|---|---|---|---|---|
| 1 E | 2:05 | 6:24 | 11:22 | none | **17:46** | **43/43** | 18:22 |
| 2 C | - | 3:49 | 10:45 | 9:30 | **24:03** | 1/43 | 24:51 |
| 3 E | 2:32 | 6:53 | 13:30 | 5:55 | **26:18** | 41/43 | 27:12 |
| 4 C | - | 3:21 | 13:37 | 10:06 | **27:03** | 3/43 | 27:54 |

Read with §3's limits, as written before the runs:

- **Better than before: not reached.** Both totals of E are over 16:50. (Not over 1.2 times C's: held; means 22:02 and 25:33.)
- **P8 works: reached** (43 and 41, over 14). **Fully: once in two.**
- **Level with the shortest, 5:26: not reached.**

Facts beside it; they do not replace the limits:

- C itself took 12:04 in the earlier comparison and 24:03 and 27:03 now. The model, its effort and the tokens written per second
  are about the same; the same request now makes the model write 2.6 to 2.9 times as many tokens for the product made again
  (14,615 before; 38,044 and 42,930 now). The program's version and the way it is started differ; which of them does it was not looked for.
  So 16:50 and 5:26 cannot be set side by side with these totals as speeds. The other methods were not run again.
- The change took E 3 minutes longer than C in both pairs (6:24 and 6:53 against 3:49 and 3:21): reading the standard,
  filing, the specification. E got it back where the product was made again.
- Run 3 lost two checks for one cause: the specification it wrote does not mention the member look-up, an interface the product has and the
  change did not touch. Run 1 wrote it down. The standard asks for the promises the change touches; whether the untouched
  ones are written is left to the session. This is the gap between 41 and 43.
- Run 4's first judging holds about 60 seconds of the outside checks waiting for a stop, as C's and B's did before.

Checks on the measurement: no command of the product-making sessions named a path outside their own folder except the clock and the browser's
program; the judge, the earlier trials and the other folders of the run are not named in any of them. The installation qualification passes
on a copy of both installed products; in run 1 the first attempt failed on three items because the box's user owned the
files. The operational part passed in run 1 and was not run in run 3 (the copy failed on a folder only the box's user can read).
An unrelated session of the same model, not started here, ran during the second half of run 3 and all of run 4.
The box was slow at first on this version (12 seconds for each command); an empty `LOCALAPPDATA` for the program alone removed
that before run 1, the same for both arms.

V1: `--quick` exit 0. V2: run and reported whole. V3: not done. P4 (a machine check for what was not reported) is not built.

## 6. Piece 2, on the user's words of 2026-12-17

The user, on §5: the aim is the part where BomDD is so far behind that its merits cannot justify it. 「BomDDが2日だが、メリットとして〇〇が
ある、主張出来ればよいのです。…ベンチマーク勝負に陥らないように気を付けて。」 So the subject is not measured again, and 43 of 43 is not pursued.

What the record of a product showed when it was read for that merit: an independent look found, before the user did, that saving after leaving a
search erased a stored note, and that a long keyword pushed the search button out of reach. Piece 1 had removed the independent
look from the ordinary change. To 「1 回だけ戻す」 (one look, on the final form, behind the user's own trial, for harm and for
decisions not reported, without a document) the user answered: 「1 回だけ戻す」.

- **P4 is now held by this look**, not by a machine: a script cannot tell which line of a difference was a decision.
- **Which changes.** The proposal said "a change of existing behaviour". Read literally it leaves out an added function, and the erased
  note was found in one. The page says: a change that touches operation, behaviour or data; not one of wording or appearance alone.
- **Decided by the AI:** 30 minutes at most; harm is reported with the steps that reproduce it; after a repair only those steps are run again,
  no second look; one line `second_look:` in the entry, so that a look not taken shows; `applied` waits for it.
- **Not enforced.** No validator reads `second_look:`. Process-core is not changed (§1).
- **Limit.** Looks do not add up: a change of nine days in the same product had many and still left eleven issues.

**V4** — the look is run once, as the page words it, on a real change delivered without one; what it found and how long it took are
written here, also when it found nothing.

## 7. Piece 2 made, and the look run once (V4, 2026-12-17)

`AGENTS.product.md` has the look as step 8 and the acceptance as step 9; the first product that uses a light track has the same step.

Run once on a small change that product had received the day before without a look (one dialog; 29 lines of code). A fresh agent, 24
minutes, on copies since deleted. It found no lasting loss and nothing stuck, and it found, reproduced by running the version before and after:

- **Two small harms the change had brought in.** Text a person wrote is gone when they have to leave the dialog to set something up first,
  and the specification says two opposite things about it; and, rarely, a notice with its retry button disappears. Read again in the code by the
  maker: both hold. The maker's own tests, the full suite and the user's acceptance had passed both.
- **Three decisions not reported**, one of them the line that causes the second harm.

So the look is worth its place on this one case. One case is not a rate, and the whole cost in a change that also repairs what the look finds is not
yet seen; it ran here after the acceptance, not behind the user's trial. Whether the product repairs the two is its user's decision.

V1 to V4: V1 `--quick` exit 0 again; V2 done; V4 done; V3 not done.

## 8. クローズ (closure, 2026-12-25, verified on the user's 「閉じる」; V1-V4 met; the time limit of §3 not met; limits declared)

**The word.** The user, 2026-12-25: 「閉じる」 — the answer to 「ECO-134(作り直して再戦)を、時間は未達と記録したうえで閉じますか?」, asked
with the three results below and with the push of this closure commit named.

**What is recorded as the result** (§3's own reading, §5's figures):

- Under 16:50: **not met** (17:46 and 26:18). Level with 5:26: not met.
- More than 14 of 43 at the first attempt: **met** (43 and 41). Fully, 43 without a repair: once in two.
- One independent look is back in the ordinary change (piece 2). Used twice, it found something twice: §7's two small harms after a
  delivery, 24 minutes; and, on that product's next change, where the step was used as written, one omission of the maker's own
  repair, 10 minutes, before the build was handed over. That product's user accepted the step as its rule on 2026-12-25.

**Gates.**

- **V1 — PASS.** Piece 1 and piece 2 are in the kit; `--quick` exit 0 on each commit of the window and on this one.
- **V2 — PASS.** §5: all four runs, the undecided instrument and the old basis included.
- **V3 — PASS for `54599c4`.** The full self-conformance on a clean linked work tree at `54599c4`, 2026-12-25 03:48:22 to 04:07:57
  +09:00: exit 0, 1,174.2 s (C11 990.3 s), `[cleanup] 残置 0 件`; the witness's tree equal to `HEAD^{tree}`. Pushed from that tree
  on the branch `push-54599c4` on the user's 「両方 push」 (`75505d5..54599c4`); the pre-push hook let it through. CI 51649949447, read
  by the full SHA: dotnet, fast (ubuntu-latest), fast (windows-latest) — success. The seven commits before it have no run of their
  own. Owed for this closure commit: the full run, the push and CI.
- **V4 — PASS.** §7.

**Window.** `75505d5` → `519dd82`, `80790bd`, `9e38a4f`, `1922c1b`, `285c076`, `2dffdec`, `1250d8e`, `54599c4` (diff_audit.head; the
window is closed). Counted from `git log --name-only`: 8 commits, no merge, 8 paths, none outside `allowed_paths`. Seven name
ECO-134; `54599c4` is ECO-129's `waiting_on` line in the register, an allowed path. The diff and the messages were searched for the
home folder's path and the user's address: none.

**Declared.**

- The times of 2026-12-13 and of this measurement are not comparable as speed: the direct arm, unchanged in its task, took 24:03 and
  27:03 where it had taken 12:04 (§5). Between the arms of the same day BomDD was shorter by about three and a half minutes on
  average, over two runs each.
- The producer knew which checks had failed before; the subject is one small function (§3).
- After §5 the user set the aim: not the benchmark, the part where the gap is too large for the merits to carry (§6). **That part
  is not measured here**: an ordinary change of middle size in a product, nine days against an estimate of one or two. The light
  track has been used on three small changes of one product and on none of that size.
- What the look adds to the whole when it runs behind the user's trial is not measured; neither use ran there. `second_look:` is
  read by no tool. The heavy track is unchanged.
- No independent inspection of this ECO. No line in `method/improvements.md`.
- The measurement's folder is outside this repository and is not deleted; deleting it is the user's word.

### 較正 receipt (/calibrate self-application - trigger ①: verified promotion; receipt_author_role = producer; no check new or changed; one tool changed, `bomdd-init.py`, 14 lines in `80790bd`)

Made after C17 refused the closure without it: the producer wrote §8 first and had not started the assessment.

- **The claim (one sentence).** The kit holds the one-page standard with one independent look; measured as §3 fixed it, it is not
  faster than before and keeps the old behaviour where the direct way does not; `54599c4` passed the full run and CI.
- **査定した主張と判定** (the claims assessed and their verdicts; measurement × evidence):
  - "43, 1, 41 and 3 of 43 at the first attempt": **observed / eligible** — read again at this closure from the four runs' outputs
    outside the repository (`first-score`, `old_compat`); they equal §5.
  - "17:46, 24:03, 26:18, 27:03": **observed / conditionally eligible** — transcribed in §5 on the day; not derived again here. The
    judges and the clock's marks are the earlier comparison's, used unchanged; they are not this repository's instruments.
  - "The installer still installs" (`bomdd-init.py`): **observed / conditionally eligible** — two installations in the measurement,
    and the installation check exit 0 on copies of both (its operational part in run 1 only). Which standing check runs the 14 changed lines was not looked for.
  - "The full run passed on `54599c4` before the push": **observed / eligible** — exit read alone; every check's line PASS (C9 is
    not in the local run); the witness's first line equal to `HEAD^{tree}`; the push a separate step after it.
  - "CI is green on `54599c4`": **observed / eligible** — the run's head compared with the full SHA; three jobs, each success.
  - "The window is inside `allowed_paths`": **observed / eligible** — two controls red where expected (`method/tools/` dropped:
    `80790bd`; the register dropped: `54599c4`, `285c076`, `519dd82`).
  - "The look found two harms in 24 minutes" (V4): **observed / conditionally eligible** — a sub-agent's report on copies since
    deleted; both harms read again in the code; later, in that product, two of the tests written for their repair failed before
    it. The 24 minutes are the sub-agent's own.
  - "Used again, 10 minutes, one omission": **observed / conditionally eligible** — the harness gives 623 s; two tests written from
    the finding failed before the correction and passed after. The correction was looked at by nobody else.
  - "This closure commit passes the full run and CI"; "a change of middle size does not grow to days": **unknown** (not run) — no
    eligibility given, none used.
- **検出した計器欠陥と帰属** (instrument defects found, and attribution): none in this repository's checks. In the measurement, one:
  the installation check first failed three items because the box's user owned the files of the copy — the way the copy was taken,
  not the product; run again on a copy, it passes, and its operational part was not run for run 3 (§5). In the product's use of the look: 12 tests failed because the user's application was
  running, the producer's omission, run again closed.
- **宣言した検出力の限界** (declared limits of detection):
  - The assessor is the producer (playbook §9). No blind arm, no known-bad arm for this assessment.
  - Two runs an arm; one small subject; the earlier times are not comparable as speed (§5).
  - Two looks are not a rate. Neither says what a look misses: the second look's own correction went unread.
  - Nothing here measures the standard on a change of middle size, the part the user named.
- **Battery, row by row:**
  - **Q1 asked.** §8 first said `--quick` exit 0 "on this one" before it had been seen; it was then red on C17. Kept, and true
    only after this receipt: the exit is read before the commit.
  - **Q2 asked.** The judges' labels are the earlier comparison's, independent of this kit; the window count has two controls.
    The look has no known-bad arm: its two finds were confirmed by tests that failed, its silences by nothing.
  - **Q3 asked.** "The look is worth its place" rests on two cases, each a find; no case shows it passing a sound change.
  - **Q4 asked.** The session that made the product again was given the task and what the change left; its log was read for
    reads outside them on the day: none. Not read again here.
  - **Q5 asked.** The three failed items of the installation check were not counted as a product failure nor as a pass; C9 is
    not counted as passed locally (CI's dotnet job). The closure commit's runs are unknown, above.
  - **Q6 asked.** Full run, then its exit, then the push, as three steps; CI's conclusion read before this closure was written.
  - **Q7 NA.** No standing check added.
  - **Q8 NA.** No gate added; `second_look:` is read by no tool (declared).
  - **Q9 asked.** Work tree HEAD `54599c4`; witness tree `3219d748` equal to its tree; CI run 51649949447's head the same SHA.
  - **Q10 asked.** Above and §8.
  - **Q11 asked.** One class explains run 3's two losses: an interface the change does not touch is written or not from run
    to run (§5). The totals hide it; it is not repaired, on the user's word that the benchmark is not pursued (§6).
