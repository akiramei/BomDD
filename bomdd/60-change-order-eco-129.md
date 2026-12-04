# Change Order — ECO-129 (completion conditions in the kit, with a count of the work done after the first pass)

> Ruling: user, 2026-12-04, "起票する" — the answer to "未収束の設計案を、打ち切って起票しますか?". The thread behind it, in the
> user's words: 「私が今一番困っているのは、AIに作業依頼して、目的を達成しても別の目標を自分で建てて、それを達成するまで作業を
> しつづることです。本来30分出終わる仕事を24時間やり続けたようなことがあり、それを何とかしたいと考えています。ViewTubeではその対策を
> 行い、これに期待しています。」 Asked whether that countermeasure goes into the kit as text only or with something that measures, the
> user answered 「測るものを付ける」.
>
> The design was put to the user as **未収束 (6 → 2 → 1)**; "起票する" is the cut-off for the six parts as they were shown. What
> the producer decided while writing this order, and the user has not seen, is listed apart in section 1.
>
> Each part is labelled **stop**, **measure** or **none** (the standing caveat of 2026-10-29). **Filing only.** Manufacture waits for
> the user's start instruction (ECO-106). Records are English-primary.

## Equipment

- Filing: requested/resolved `claude-fable-5-2`, Claude Code (Claude Agent SDK, desktop app), provenance **self-reported**.
- producer: EQ-006
- Independent inspection: none planned by another lineage. One review in a fresh context of the same equipment before the
  acceptance request (context independence). One instrument is new, so a calibrate receipt is owed at verification
  (activation-map `instrument-change`). The user may name an inspector at the start instruction.

## 0. Measurement (basis of the filing)

- **What the kit says today**: `method/templates/product-profile/change-management.md` has rules R1-R8 and no hit for "R10" or
  "完了条件" (grep, 2026-12-04, tree of `a16a65e`). Its R8 repairs every in-scope finding of the 実体 layer by default, up to two
  reviews (lines 66-91); playbook §8.5 is the source of that default (`method/bomdd-playbook-v1.md` line 1045 on).
- **What one product did**: ViewTube wrote its own rule R10 (its ECO-VT-284; `bomdd/process/change-management.md` lines 214-262
  at `6e6cd6b0`): completion conditions written from the user's words, the agent's readings listed apart, a completion check,
  and on its first pass the worker starts no further work on its own; a report; the user chooses which findings are corrected.
  It has no machine check and no count (the user's word there: 「検査なしで進めて」; that product's gates are frozen).
- **A hand count on that product's history** (the producer's reading of commit subjects and bodies, 2026-12-04; no tool; the
  labels are the producer's, not the product's):

  | ECO | first commit → first pass | first pass → last commit | commits after the first pass, by cause |
  |---|---|---|---|
  | ECO-VT-283 (before R10) | 2 h 15 min | 9 h 21 min | **no cause: 3** (`698d41da`, `52084c53`, `76949f18`) |
  | ECO-VT-285 | 46 min | 33 min | none |
  | ECO-VT-286 | 18 min | 3 h 36 min | the user's choice: 1 |
  | ECO-VT-287 (withdrawn) | 58 min | 10 h 49 min | the user's choice: 5; a condition not met: 1; no cause: 0 |

  Read with care: four ECOs of one product and one producer; the "first pass" of ECO-VT-283 is a reading back onto work done
  before the rule existed; the hours include the time the user took to answer.
- **What is recorded in the method**: OBS-20261204-04, `watch 1/3`, machine face なし (`method/improvements.md`, the section of
  2026-12-04). By the rule of `/lesson-promote` (3:A) a proposition with neither a stop nor a measure does not enter the body.
- **Trailers**: the process-core validator reads only the trailer names its profile gives (fix, accept, ruling) and only the
  final trailer block (`method/templates/process-core/tools/process-validator.py`, the header's lines 110-111 and
  `parse_trailers()`). A trailer of another name already lives in a product's history unread by it: `BomDD-ECO-Probe` in
  ViewTube. Every existing trailer of this family carries an ECO id as its value.
- **How a product reaches a method tool**: the kit points at `{{METHOD}}/method/tools/<tool>` (as it does for `loop-count.py`);
  the kit does not carry a copy.
- **How the kit commits today**: `/eco-fix` makes one `fix(eco-NNN)` commit at its step 5, after the mechanical acceptance, the
  juxtaposition (3.5) and the review (3.6). Work between a first pass and that commit would not be in the history at all.

## 1. Change request (frozen at filing)

**The six parts as shown to the user:**

**P1 — R10 in the kit's change-management (none; its measure is P4 and P5).** `change-management.md` gains R10, "完了条件と
合格後の打ち切り". The number matches the product rule it comes from; R9 is left unused. Content:
- the ECO body carries the completion conditions — what must be true for the request to be met — written from the requester's
  own words, quoted where they are quoted, each written so that it can be checked;
- what the producer adds (an example, a number, a drawn dimension) is listed apart as the producer's readings; a reading is not
  a condition unless the requester adopts it;
- the completion check judges each condition as met, not met or not judgeable, with its evidence; not judgeable goes to the
  requester, and the producer does not decide it;
- **on the first pass of the completion check the producer starts no further work on the ECO on its own**: no product change, no
  new instrument, no added test or mutant, no record beyond what the steps that follow need;
- the report: what was achieved, condition by condition, with its evidence, and every finding with its weight and a proposed
  treatment; nothing outside the conditions is dropped silently;
- the requester chooses which findings are corrected. A finding that shows a condition not met in fact goes back to the
  completion check without a choice; every other finding is corrected only when the requester names it;
- it applies to ECOs filed after a product takes this text in; an earlier ECO gets it only if the requester asks. The looped
  route (§3.5) is outside it.

**P2 — one sentence in the kit's R8 (none).** After the first pass, R8 still lists every finding and sorts it by layer; a finding
that touches no completion condition is not repaired by default and goes to the report (R10). Without the sentence the two
rules give opposite defaults for the same finding.

**P3 — the skills (none).** `/eco-file`: the conditions and the readings sections, shown at the filing stop. `/eco-fix`: the
completion check after the mechanical acceptance; the first-pass commit and its mark; the stop of own-initiative work; a cause
on every later commit. `/eco-accept`: run the count and put its output in the closing section. `/eco-turn`: its one line that
says "R1〜R8" is corrected.

**P4 — two commit trailers, defined in the kit's §4 (measure — the input of P5).**
- `BomDD-ECO-Pass: <ECO id>` on the commit of the first pass;
- `BomDD-ECO-Cause: <ECO id> <cause>` on every later commit of that ECO, where the cause is one of `choice` (a correction the
  requester chose from the report), `condition` (a condition judged not met, by the completion check or the requester) and
  `closing` (the report, the records, the acceptance request — nothing the conditions are judged on).

**P5 — the count (measure).** `method/tools/after-pass-count.py`, read-only on a git history. For each ECO id given it prints:
the number of commits; the time from the first commit to the first pass; the time from the first pass to the end and the
number of commits in it; those commits by cause — `choice`, `condition`, `closing`, **no cause**; or **no mark** when the ECO
has no first-pass mark, in which case the after-pass numbers are not given (not zero). `--selftest` builds scratch histories
and runs known-good and known-bad arms. `self-conformance.py` runs the selftest as C20c (a missing tool is a FAIL). No
`--check` mode and no hook: the count stops nothing.

**P6 — one item in playbook §8.5 (none by itself; it names P5 as its measure).** After the completion conditions are met,
further work needs a cause the requester gave; the default dispositions of this section apply to findings that bear on a
condition. **The text is shown to the user before it is woven in** (the review stop of `/lesson-promote`); if it is not
approved, P6 is dropped and the rest stands.

**Decided by the producer while writing this order — not shown to the user before the ruling:**
- **K1 — the first pass is its own commit.** At the first pass `/eco-fix` commits the tree as it stands, with the completion
  check's result in the ECO body, as `pass(eco-NNN): <summary>` carrying the mark and no state transition (the same shape as
  the looped route's candidate commits, kit §4). Without it the kit's single fix commit would hide everything after the pass.
- **K2 — the value of the cause trailer carries the ECO id first**, as every trailer of the family does, then one cause word.
  An unreadable cause word counts as no cause and is listed.
- **K3 — which commits belong to an ECO**: a commit whose subject has the scope `(<id>)`, case-insensitive, or whose final
  trailer block has a `BomDD-ECO-*` trailer whose value begins with the id. Order is the first-parent order of the given
  revision (default `HEAD`).
- **K4 — times are committer dates**, and the output says how many of the ECO's commits have an author date that differs (an
  amend or a rebase rewrites committer dates).
- **K5 — the end** is the commit with the accept trailer (default `BomDD-ECO-Accept`, an option names another); it is shown on
  its own line and needs no cause. With no accept commit the end is the ECO's last commit and the output says "not accepted".
  A second mark does not move the first pass; repeated marks are counted and shown.
- **K6 — the report rides the stop that exists.** The kit's R4 has two kinds of human gate, the ruling and the golden. The
  report and the requester's choice are given at the golden presentation (golden n/a: the acceptance request), where R8
  already shows what is left; chosen corrections follow and the presentation is made again for what changed. R4 is not
  changed. The product rule this comes from orders it differently (report, choice, corrections, then the heavy inspection and
  the golden). **This point was found while writing the order, after the three rounds** (the converge receipt).

**Not included:**
- **No stop.** No validator rule, no hook, no session-start display. A session can skip the mark, write any cause, or go on
  working; the count shows the first as "no mark", cannot see the second, and shows the third only as commits and hours.
- **No distribution.** A product gets the text and the trailers when it takes the kit in by its own ECO. ViewTube keeps its
  own R10; nothing here changes that repository.
- **No self-application.** BomDD's own ECOs do not use R10 or the trailers.

**Not chosen:**
- **A record file per ECO** (the form of the looped route's `bomdd/loops/eco-NNN.yaml` and `loop-count.py`): the tool and the
  schema exist, but one more hand-kept file per ECO; a forgotten trailer shows in the history afterwards as "no mark", a
  forgotten file shows as nothing.
- **A gate at acceptance** (refuse the accept commit when a commit has no cause): considered in round 2 and dropped — the
  cause word is the producer's own label, so a gate on it would be passed by writing one.
- **Text only** (P1-P3 without P4-P5): the question the user answered with 「測るものを付ける」.

## 2. No-impact prediction (before manufacture; frozen)

- **Diff:** the kit's `change-management.md` and four skills, `method/tools/after-pass-count.py` (new),
  `method/tools/self-conformance.py` (C20c), `method/bomdd-playbook-v1.md` (P6, only if approved), `method/improvements.md`
  (one tracked item), this order, the register, `bomdd/reports/eco-129-after-pass-count/`.
- **Verdicts:** nothing under `method/templates/process-core/`; the validator, its hooks and CI's workflow are not in the diff.
  The full self-conformance prints the same lines apart from the new C20c line. A product history with the two trailers gets
  the same validator verdicts as the same history without them.
- **Products:** none changed.

**Declared at filing — what this will not do:**
- **No number appears when this ECO is applied.** Self-application and distribution are both outside it; the count has
  nothing to read until a product takes the kit in and files an ECO under R10. Which product that is, is **not decided**.
- **The causes are the producer's own labels.** `choice` written on a commit nobody chose is counted as `choice`. The
  commit count and the times do not depend on the labels.
- **Work that is not committed is not seen**, and the hours after the first pass include the time the requester takes to
  answer (the finding of round 3).
- **Building too much before the first pass is outside it**; it shows only as the time to the first pass.
- **Whether it reduces the hours is not shown.** The tracked item of V6 is where that is counted.
- **Two texts of R10 exist** after this ECO, the kit's and ViewTube's; they differ at K6.

## 3. Acceptance (conditions; frozen at filing)

required_gates: [V1, V2, V3, V4, V5, V6]

**Gated:** V1-V6.

- **V1 — the text is in the kit and reaches a product.** R10, the R8 sentence, the two trailers in §4 and the skills' steps are
  in the files of P1-P4; a product scaffolded by `bomdd-init` carries them; every bullet of P1 can be pointed at by line.
  `/eco-turn` no longer says the rules end at R8.
- **V2 — the count, on scratch histories it builds itself** (shapes only; no subject, id or hash copied from a product):
  - known-good: a marked ECO with one `choice`, one `closing` and an accept commit gives exactly those numbers and the two
    times; an ECO shaped like the hand count's worst row (five `choice`, one `condition`) gives 5 / 1 / 0;
  - known-bad, each for its own reason: a later commit with no cause trailer is counted as **no cause**; a mark written in the
    body and not in the final trailer block is not read (the ECO is "no mark"); with two marks the first is the first pass
    and "repeated marks: 1" is shown; an unknown cause word is no cause and is listed; an unmarked ECO gives "no mark" and no
    after-pass numbers; an ECO with no accept commit says "not accepted"; an id with no commit exits 2.
  - the instrument itself: a copy that reads the mark anywhere in the message, and a copy that counts a missing cause as
    `closing`, each turn the selftest red; the unchanged tool passes.
- **V3 — on a real history, read-only.** Run on a product history that predates the trailers: every ECO is "no mark", and its
  commit count, first and last commit times equal what `git log` gives for the same commits (K3). The hand count of section 0
  is **not** a reference for the tool — the history has no marks, and the labels there are the producer's reading.
- **V4 — the validators do not move.** In a scratch product from `bomdd-init`: a `pass(eco-NNN)` commit that touches a
  protected path under an open ECO, and later commits with cause trailers, pass the commit-msg hook and `validate`; the same
  history without the two trailers gets the same verdicts.
- **V5 — the wiring.** The full self-conformance shows a C20c line; with the tool moved away it is FAIL.
- **V6 — the stops of this ECO; the gate.** P6's text was shown and the user's answer is recorded before any change of the
  playbook; a tracked item is registered in `method/improvements.md` (the first three ECOs filed under the kit's R10 in a
  product: their count output; the product not decided at filing); one fresh-context review and a calibrate receipt; the diff
  is inside `allowed_paths`; the full self-conformance exits 0 before each push of this ECO; CI is green for each pushed
  commit (read by the full SHA).

Conditions are frozen at filing; results go to the closing section.

## /preflight receipt (start path: manual — the user's "起票する" read as the start artifact)

- **Classification**: filing of a decided change (filing only).
- **Baseline `a16a65e`**: **confirmed** (HEAD; not pushed — `origin/main` is `22632a4`). The working tree holds one untracked
  directory of another piece of work (`bomdd/reports/count-survey-20261110/`); this filing does not touch it.
- **Next number 129**: **confirmed with a gap**. The last committed entry is ECO-126. ECO-127 and ECO-128 were written on
  2026-12-04 by another piece of work, never committed, and taken out of the working tree on the user's "外す"; they are kept
  outside the repository. Their numbers are not reused here because that work may come back under them (ECO-125 did reuse a
  number, for a draft that was withdrawn for good). No check requires consecutive numbers (`self-conformance.py`, searched).
- **The kit's rules and the validator's trailer reading**: **confirmed** (section 0).
- **The source rule**: **confirmed** as read at ViewTube `6e6cd6b0`; that repository moved once during this session's earlier
  work, and nothing here depends on its later state.
- **No ECO in progress on the same files**: **contradicted in two files**. The one open entry, ECO-079 (implemented since
  2026-09-15, not closed), has `change-management.md` and `eco-accept.md` of the kit in its allowed paths, and this ECO
  changes both. ECO-126 changed the same two files while ECO-079 was open. Whether the sections overlap was not read line by
  line at filing; it is read at the start of manufacture.
- **The producer's equipment**: **confirmed** (EQ-006).
- **Start decision**: **PROCEED_WITH_LIMITS** (filing only).

## Converge receipt (completion conditions in the kit with a measure; 起動経路: 自発 — self-triggered at the design)

- 判定: 未収束 (round 軌跡: 6 → 2 → 1; the limit of three rounds reached, no round at zero). The cut-off is ruled: the user's
  "起票する", 2026-12-04, for the six parts as shown. It is not put to the start instruction again.
- DoD: **the list fixed before the draft is not in the session's record** — it was held in the producer's working context and
  did not survive a context compaction. The items below were rewritten at filing from the converge template and the report
  that was shown to the user; the marks are against the rewritten list.
  - ✘ D1 each rule hangs on an event that must happen — the mark and the cause are written by the worker, and the count is run
    by a skill's step; what does not depend on them is that commits exist and a missing mark shows as "no mark";
  - ✔ D2 each part has a place that exists (the kit's R8 and §4, the four skills, `method/tools/`, `c20_loop_instruments`);
  - ✔ D3 each check has an arm that turns red for its own reason (V2);
  - ✔ D4 each state has an owner (the mark and the cause: the worker at the commit; the tracked item: the inventory of
    `/lesson-promote`);
  - ✘ D5 one authority — two texts of R10 will exist, and they differ at K6;
  - ✔ D6 each part labelled stop, measure or none; limits written.
- round 1 (6): the count is started by prose only; two texts of R10; the opposite default of R8 and §8.5 → P2 and P6; whether a
  new trailer name collides with the validator → read, it does not; the causes cannot be checked → declared, and the times and
  commit counts kept label-free; uncommitted work is not seen → declared.
- round 2 (2 new): the number of the rule → R10, R9 unused; whether acceptance is gated on the count → no (not chosen).
- round 3 (1 new): the hours after the first pass include the requester's waiting → declared.
- **After the rounds, at the writing of this order (not a round; the trajectory above is as it was shown)**: 2 more — the kit's
  single fix commit would hide the work after the pass → K1; the report and the choice against R4's two kinds of gate → K6.
  That two points appeared at the next reading is itself a sign that the design has not settled.
- 未収束事項: the form (no round at zero); K6, which the user has not seen and which makes the kit's R10 differ from the
  product's; D1 and D5 above. Whether the rule shortens the work after the first pass is a prediction and is not verified
  here.

## Revision 1 (2026-12-04, after the filing commit `addd69a`, before manufacture)

**Why.** After the filing was reported, the user pasted into this session an excerpt of the conversation in which the
product rule was made ("以下はやり取りの一部です。"). It carries no instruction to this session; it is input. Read against
sections 1-3, the filed request leaves out things the user asked for there in so many words, and one of the producer's
details (K6) runs against the flow the user confirmed there. Source of the quotations below: that excerpt as pasted; apart
from the two sentences the product's R10 itself quotes, they were not compared with the product's records.

Sections 0-3 above stay as filed. Where this revision and a filed sentence differ, this revision is the one read.

### Completion conditions of this ECO (from the user's words; shown with this revision — not yet answered)

The filed order had none. The user's words in this session: the trouble (an AI that has met the purpose sets itself another
goal and keeps working, and 「それを何とかしたい」); 「ViewTubeではその対策を行い、これに期待しています。」; and 「測るものを付ける」.

- **C1 — the countermeasure taken in that product is in the kit.** Checked against what the user asked for there (A1-A3 below)
  and what the filed P1 already carries (the report, the requester's choice).
- **C2 — something measures it.** On a product history, a number comes out for the work done after the purpose was met.

The purpose itself — that such work gets shorter — is **not** a condition this ECO can be judged on: no number appears until a
product uses the kit (section 2).

**The producer's readings, not conditions:** the number R10 and leaving R9 unused; the R8 sentence's wording (P2); the two
trailer names, their value forms and the cause words (P4, K2); the tool's name, its output lines and C20c (P5); K1, K3, K4, K5;
N1 and N2 below; the item in playbook §8.5 (P6); every figure and arm in V1-V6. The user chose none of these; each can be
changed without touching C1 or C2.

### A — taken in from the user's words

- **A1 — a reviewer who judges the completion conditions.** 「指示内容に対して、完了条件を定め、私と条件を共有する。完了条件を
  満たしているかを判断するレビュアーを立てるようにして。」 P1 gains: the completion check and the report are judged by a reviewer
  in a fresh context that does not read the worker's transcript and judges from the requester's side. Its inputs, and nothing
  else: the requester's words verbatim, the completion conditions, the producer's readings listed as not conditions, and what
  is judged with its evidence. It returns a verdict per condition and one conclusion (met, not met, not judgeable), recorded
  in the ECO. **Whether a finding shows a condition not met is judged by that reviewer or the requester, never by the
  worker.** As filed, the worker could judge "not met" itself and go on under the cause `condition`, and the count's main
  number (no cause) would stay at zero.
- **A2 — the completion check holds the conditions and nothing else.** No value that is only the producer's reading is in it.
  In the excerpt the user asks what happens when a worker that has not reached its own reading does not regard the work as a
  candidate at all; the answer ruled into the product's R10 (its step 2) is that the first pass is the pass of a check made
  of the conditions only, so it does not wait on the worker's view of its own work.
- **A3 — the order of the flow, with the heavy inspection once at the end.** 「作業完了->完了条件を確かめる->合格なら打ち切り/
  不合格なら継続->レビューで指摘->指摘内容を直す」; on which findings are corrected, 「判断できる作業者、レビュアーは存在しない
  のでは？」 — the requester chooses; and 「影響範囲だけテストして、単体で動作することが確実になり、最後に重いテストをするはず。」
  The kit's flow under R10 is therefore: work with light tests only (the build, the ECO's probes, the changed test classes) →
  the completion check → on its first pass, the cut-off and the first-pass commit (K1) → the juxtaposition (R7) and the review
  (R8) → the report → the requester chooses → only the chosen findings are corrected, with light tests → the full mechanical
  acceptance once, on the final form → the golden (golden n/a: the acceptance request).

### B — the producer's details that are withdrawn

- **K6 is withdrawn.** It put the report at the golden presentation; the full acceptance would then run before the choice and
  again after every chosen correction.
- **P3's "the completion check after the mechanical acceptance" is withdrawn**; A3 gives the order.
- **The report of 2026-12-04 said the order of inspection weight differs by product and would not be added. That is taken
  back**: it is in the user's words.

### C — decisions the withdrawal makes necessary (the producer's readings; not seen by the user; not converged)

- **N1 — how R4 counts the new stop.** The report is a stop before the golden. The kit's R4 names two kinds of human gate; it
  gains one clause, as it did for the looped route: the report stop is where the requester chooses which findings are
  corrected, counted under the ruling kind, and the kinds stay two.
- **N2 — a fourth cause word, `inspection`**: a commit that repairs a red of the full mechanical acceptance on the final form.
  Without it such a repair would be counted as no cause.

### What V1-V6 read

No gate is added and `required_gates` is unchanged. V1 reads P1 as revised (A1, A2, the flow of A3, N1). V2 reads P4 with four
cause words; its arms gain `inspection` as a counted cause. V4 reads the flow of A3 (the first-pass commit comes before the
full acceptance). V3, V5 and V6 are as filed.

### Corrections of the filed text

- P3's correction of one line in `/eco-turn` stands under "the six parts as shown to the user"; the user was shown three
  skills, not that line.
- K1 calls the first-pass commit "the same shape" as the looped route's candidate commits. Only the absence of a state
  transition is the same; `pass(eco-NNN):` is a new prefix, and whether the commit-msg hook accepts it is a prediction (V4).
- The /preflight row gives ECO-079 as "implemented since 2026-09-15". That is the entry's date field; the day it became
  implemented was not read.

### The trajectory after the ruling

The cut-off was ruled on 6 → 2 → 1. Since then: at the writing of the order, 2 (K1, K6); at the reading after the filing
commit, 2 (no judge; the order of inspection) and the three corrections above; at the user's excerpt, 2 more (the check could
hold a reading; the order had no completion conditions of its own), one disposition reversed (the order of inspection) and
one detail withdrawn (K6), which brought N1 and N2. **The basis of the ruling has changed**; the design is 未収束, and sending
it back is one of the answers open to the user.

### What still differs from the product's R10 after this revision

The kit's text names no drawing comparison at a drawn viewport, no capture plans and no acceptance project — those are that
product's instruments; the kit says R7, R8 and "the full mechanical acceptance". The product's rule has no trailers and no
count. N1 exists only in the kit.

## Revision 2 (2026-12-04, after `1a961d5`, before manufacture) — the completion conditions in the user's words

Shown C1 and C2 of Revision 1, the user answered with what is expected (verbatim):

> 私が期待しているのは、作業者が自己ループに陥らないことです。今回の例だと、273pxや8行に固執して、第三者に渡らずにループし続ける
> ことを避けたい。つまり、ビルドした。ビルドエラーなし。みたいなタイミングで、評価者が完了しているか判断。完了していれば、ここで
> 打ち切る。みたいに、作業者から仕事を取り上げるタイミングがあることです。

**The completion conditions of this ECO are these words.** C1 and C2 of Revision 1 were the producer's wording and are
superseded. Written so that each can be checked:

- **U1 — the work does not stay with the worker in a loop of its own**: it reaches a third party without waiting for the
  worker to judge that it is finished.
- **U2 — there is a timing at which that happens**, of the kind the user names: the build was run and has no errors. It is an
  event that can be seen from outside the worker, early and often.
- **U3 — at that timing an evaluator judges whether the request is complete**, and the evaluator is not the worker.
- **U4 — if it is complete, the work is cut off there: it is taken away from the worker.**
- **U5 — something measures it** (「測るものを付ける」, as before).

**The producer's readings, not conditions:** which event is used in a given product (the user's is an example — "みたいな");
how the evaluator is started and by what; how the work is taken away; what is counted for U5; and everything listed as a
reading in Revision 1.

**The request as filed and revised does not meet these conditions** (the producer's reading of its own text):

- **U1, U2 — not met.** In P1 and A3 the flow is "work → the completion check", and the worker decides when its work is ready
  for the check. No event outside the worker brings the work to the evaluator. A worker that keeps working toward a reading of
  its own never gets there — the case the user names.
- **U3 — met in part.** A1 gives the judgment to a reviewer who is not the worker, but the reviewer is called by the worker.
- **U4 — not met as said.** P1's cut-off is carried out by the worker itself ("the producer starts no further work on its
  own"); nothing takes the work away.
- **U5 — met in part.** The count shows work after the first pass. It does not show how long the work stayed with the worker
  before any evaluator saw it; the time to the first pass contains that and does not separate it.

The same reading applies to the text of the product rule this request copies (its steps 1 and 2 are the worker's own move from
work to check); how that product runs it in practice was not looked at.

**State.** The design does not meet the completion conditions and is not ready for manufacture; it has to be made again around
U2-U4. No design is written here. A way that stops the worker by the harness's permissions was declined before for reasons
that still hold (EXP-20261010-02) and is not proposed again. `status: filed` stays; `required_gates` is unchanged until the
design is.

## Revision 3 (2026-12-04, after `45012da`, before manufacture) — where it sits in BomDD, and who decides the conditions

Two statements of the user, in answer to the direction the producer had sketched (the worker as a separate, bounded run):

> BomDDでは、Control Plan/M-BOM/Routingの担当が作業指示を行います。この時、指示を受けたAIに対して、Routing担当が完了条件を決めて
> 監視者を付けると考えていました。

> 「私と条件を共有する」は、Routing担当が私に完了条件を伝えるだけでよい。裁定は不要です。もし、完了条件が不適切だった場合は、
> 現場の修正ではなく、工程の見直しやルール作りの範疇と考えています。

**What they settle (rulings; they change the request of section 1 and Revision 1):**

- **Who decides the completion conditions**: the one who derives the Routing and issues the work instruction (playbook: the
  orchestrating AI that derives M-BOM, Control Plan and Routing). The conditions belong to the work instruction, not to the
  ECO's filing.
- **Sharing is telling.** The Routing owner tells the user the conditions; no ruling is asked and no stop waits for an answer.
  P1's "shown at the filing stop, and the answer recorded" and the filing step of P3 fall away in that form.
- **A watcher is attached to the AI that received the instruction**, by the Routing owner. The evaluator of U3 is that
  watcher: it does not wait to be called by the worker.
- **A completion condition that turns out to be wrong is not repaired on the floor.** Neither the worker nor the watcher
  changes it during the work; it goes to a review of the process or to rule-making.

**The producer's readings of these words (not rulings):** the event the watcher acts on is written by the Routing owner in the
work instruction; "a review of the process or rule-making" is, in this repository's terms, a process ECO or a return to the
method, and the product at hand keeps the paths it already has (a golden that fails returns to the same change).

**What does not survive from the earlier text:** the conditions "written from the requester's words at filing and shown at the
filing stop" (P1, P3); the reviewer "called at the completion check" (A1, as a caller's step); the direction sketched in the
report of Revision 2 where an unnamed "side that starts the runs" held the control. The report of findings outside the
conditions and the requester's choice among them (P1, A3) are not touched by these statements.

**State.** Unchanged: the design is to be made again, now on this frame — work instruction, completion conditions decided by
the Routing owner and told to the user, a watcher who judges at an event and takes the work away. No design is written here.
