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

required_gates: [V1, V2, V3]

- **V1** — piece 1 is in the kit; `--quick` exits 0.
- **V2** — the measurement of §3 is run and reported whole.
- **V3** — the full self-conformance exits 0 before a push; CI is green for the pushed commit.
