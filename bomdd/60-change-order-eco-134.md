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
