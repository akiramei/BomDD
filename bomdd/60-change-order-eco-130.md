# Change Order — ECO-130 (the judgment at the end of the worker's build, by a hook, for the watched run of ECO-129) (superseded)

> **Superseded on 2026-12-04, the day it was filed.** The choice of scope this filing rests on was made from the producer's
> table and is not treated as a ruling (ECO-129's order, 8.1). The hook is part of ECO-129 again (its order's Revision 8),
> and the open points listed below are carried there (8.4). Nothing was designed or built under this id. The text below is
> kept as it was filed.

> Ruling: user, 2026-12-04, 「1. 「完了の後」の側だけ」 — the answer to two choices shown for ECO-129 (it takes only the side after
> completion and the hook becomes an ECO of its own / both stay in ECO-129). This is the filing of the hook's side. The timing
> it serves is the user's own (ECO-129's order, Revision 2): 「ビルドした。ビルドエラーなし。みたいなタイミングで、評価者が完了して
> いるか判断。完了していれば、ここで打ち切る。」
>
> **Filing only, and no design.** What there is of a design is in ECO-129's order (`bomdd/60-change-order-eco-129.md`),
> Revision 5, and is pointed at here, not copied. Manufacture waits for three things: ECO-129 applied (the hook is a part of
> its tool); a measurement on Codex, which needs the user's step of trusting a hook; the user's start instruction (ECO-106).
> Each part is labelled **stop**, **measure** or **none**. Records are English-primary.

## Equipment

- Filing: requested/resolved `claude-fable-5-2`, Claude Code (Claude Agent SDK, desktop app), provenance **self-reported**.
- producer: EQ-006
- Independent inspection: none planned by another lineage. One review in a fresh context of the same equipment before the
  acceptance request. The instrument changes, so a calibrate receipt is owed at verification.

## 0. Measurement (basis of the filing)

All of it is in ECO-129's order; the sections are named, the text is not repeated.

- **5.0** — what the documentation of two CLIs says of hooks (read; thin for Codex, corrected in 5.8).
- **5.7** — one run, Claude Code 2.1.207 in non-interactive mode on Windows: the worker waited for the hook; a command that
  exited non-zero and one that exited zero reached different events; a hook answering `continue: false` ended the worker on
  the spot. Not measured there: an interactive session, a sub-agent's tool call, a process the worker left running, a check
  longer than the hook's time-out, the worker changing the hook, anything on Codex.
- **6.1** — in the four product ECOs that were counted, none of the work after a first pass is of the kind a hook cuts; work
  inside one manufacture leaves no commit, so that kind is neither shown nor ruled out.
- **6.2** — the kit's delegation skill has Codex as its default factory.
- **Revision 7, 7.2 and 7.5** — without this ECO a run is judged when the worker's process ends or its minutes are up, and
  what a worker adds past the point of completion inside that bound is in the judged tree.

## 1. Change request (frozen at filing)

- **H1 — the judgment at the worker's build (stop).** For a run of ECO-129's `watched-run.py`, a hook fires after the worker's
  build command and runs the completion check itself while the worker waits; not met, the failing output goes back to the
  worker; met, the entry is COMPLETE and the watcher stops the worker's process. The run's minutes stay for a build the hook
  does not see. The text is 5.1 of ECO-129's order.
- **H2 — which of the two judged (measure).** `count` says, per run, whether it was judged at a build or at the end of the run.
- **Open, carried from 5.5, 5.8 and 6.4 of ECO-129's order**: whether the version judged is the version taken (a hash is
  recorded and nothing else); a check that outlasts the hook's time-out; Codex — whether hooks run under `codex exec`,
  whether a hook can end the turn, and how a hook becomes trusted for a run; the items of 5.7 that were not measured.
- **Not decided here**: whether a session that manufactures in its own context can be watched this way (5.3).

## 2. No-impact prediction (before manufacture)

Cannot be frozen before ECO-129's tool exists. Expected inside: `method/tools/watched-run.py` and its selftest, the kit's
`change-management.md` and the skills `/factory-delegate` and `/eco-fix`, this repository's copy of `/factory-delegate`,
`method/improvements.md`, this order, the register entry, a report directory. Nothing under
`method/templates/process-core/`, no CI workflow, no product repository, no file of the user's own harness settings.

## 3. Acceptance (conditions; frozen at filing)

required_gates: [V1, V2, V3]

- **V1 — the hook, per factory CLI the route is claimed for**, in a non-interactive run: the hook fires on the build command;
  the worker's next action begins after the hook has ended (time stamps); on a verdict of COMPLETE the worker and its
  children are gone and the targets' hash equals the one recorded. For a CLI where any of the three fails, only the judgment
  at the end of the run is claimed for it, and the closing section says so.
- **V2 — the arms.** The worker builds through another command → the entry says it was judged at the end of the run; the
  worker edits a target while the hook is judging → the taken hash is still the judged one; a copy of the tool that trusts
  what the hook is told about the build's result turns the selftest red.
- **V3 — the stops of this ECO; the gate.** A design shown to the user before manufacture (this filing has none of its own);
  one fresh-context review and a calibrate receipt; the diff inside `allowed_paths`; the full self-conformance exits 0 before
  each push; CI green for each pushed commit (read by the full SHA).

## /preflight receipt (start path: manual — the user's choice read as the instruction to file)

- **Classification**: continuation (a part taken out of a filed ECO).
- **Baseline `19edf66`**: **confirmed** (HEAD; twelve commits ahead of `origin/main`, none pushed).
- **Current state**: **confirmed** — ECO-129 is `filed`, its request is its order's Revision 7, and it is not manufactured;
  `method/tools/watched-run.py` does not exist.
- **Unresolved items**: **confirmed** — the open points listed in section 1; ECO-129 itself is not converged.
- **Acceptance target**: **confirmed** — this order and its register entry, the quick check exit 0.
- **Start decision**: **PROCEED_WITH_LIMITS** (filing only).

## Converge receipt (起動経路: 自発 — no round was run for this filing)

- 判定: 未収束 (round 軌跡: none run here). The design this ECO starts from is Revision 5 of ECO-129's order, which was 未収束
  when it was written (its 5.6) and corrected after one measurement (5.8). It is not designed further in this filing.
- DoD: not fixed here; it is fixed before the design, when the three things this ECO waits for are there.
- round: none.
- 未収束事項: every open point of section 1.
