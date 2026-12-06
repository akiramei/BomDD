# Review brief — the tool, its selftest and the checks of ECO-129 (order 9.56)

You are reading code and checks that one AI session wrote. An earlier reading (by another reader) covered the text
that tells a product how to use the tool; nobody but the writer has read the tool as code, its selftest, or the
scripts that were used to say "this piece is done". Your job is to find where they are wrong. You judge from the
side of the person who will rely on them, not from the writer's side. You are not asked to approve anything, and
"no finding" is an acceptable result only if you say what you read to reach it.

All paths are relative to the repository root, which is your working directory. Do not `cd` elsewhere.

## What the tool is for

The person who asked for this (the user) said what they are in trouble with and what they expect — their words:

> 私が今一番困っているのは、AIに作業依頼して、目的を達成しても別の目標を自分で建てて、それを達成するまで作業をしつづることです。
> 本来30分出終わる仕事を24時間やり続けたようなことがあり、それを何とかしたいと考えています。

> 私が期待しているのは、作業者が自己ループに陥らないことです。…ビルドした。ビルドエラーなし。みたいなタイミングで、評価者が完了しているか判断。
> 完了していれば、ここで打ち切る。みたいに、作業者から仕事を取り上げるタイミングがあることです。

> 製造側がコードを書き、ビルドをした後、テストや動作確認をするまえに、依頼元に制御を返す、もしくは作業継続の是非を判断を依頼する

The tool `method/tools/work-certificate.py` is the part that is meant to stop and to measure: a work instruction
names a responsible, a build command, completion check commands and a limit; the worker's work is judged by the
tool running those commands itself; a pass is a certificate that holds the deliverables' hashes; a request after it
is refused; a worker started through the tool is ended at the certificate, at the limit or when the minutes are up.

## What you read

Under review:

- `method/tools/work-certificate.py` — **all of it**: the header, the six commands, the place of the check, the
  ledger, the ending of a started worker on Windows and on Linux, and **the selftest's body** (the arms and their
  helpers).
- `method/tools/self-conformance.py` — the check `C20c` only (search for `C20c`): how it runs the tool's selftest,
  what it takes as a pass, and what it does when the tool is missing, slow or prints something unexpected.
- `bomdd/reports/eco-129-work-certificate/mutants.py` and `mutants_check.py` — nine copies of the tool with one
  line changed each; the script says whether the selftest turns red at an arm named for the copy.
- The scripts that were the completion checks of pieces of this work, in the same folder: `v1_kit.py`, `v2_kit.py`,
  `v3_kit.py`, `v4_kit.py`, `v5_playbook.py`, `v6_item.py`. Each has a header that says what it checks.
- Two items of the method that name the tool: in `method/bomdd-playbook-v1.md` the item that holds
  `work-certificate` (search for it), and in `method/improvements.md` the items `EXP-20261204-06` and
  `EXP-20261204-07` (search for the ids; the file is very large — do not read it whole).

What it is to be read against:

- The tool's own header and `--help` (and each subcommand's `--help`).
- The design and the user's rulings, in `bomdd/60-change-order-eco-129.md`, **these line ranges only**:
  1303-1422 (9.3 the change), 1454-1484 (9.5 what it will not do), 1516-1562 (9.8 the acceptance V1-V6),
  2002-2098 (9.23), 2194-2221 (9.26), 2294-2340 (9.29, with the amended V1, V2, V4), 2433-2540 (9.32, the arms of
  `run` fixed before the code), 2682-2778 (9.36, the arms of `verify`, `export`, `count`), 2832-2922 (9.38, the
  nine copies and C20c), 2998-3065 (9.40).

**Do not read**: any other line of the order (the sections that report results hold the writer's own list of weak
points — your reading should not start from it), `bomdd/60-change-register.yaml`, the commit messages (`git log`,
`git show`), the files `*-output*.txt` and `review-brief-kit-text.md` in the reports folder, and anything outside
this repository. Use `offset`/`limit` when you open the order.

## What you look for

1. **Where the tool says more than is true.** A path on which `request` or `run` answers `CERTIFIED` while the
   build or a completion check did not pass, was not run, was run on other files than the certified ones, or could
   not be measured. A path on which a request after a certificate, after `LIMIT` or after the minutes is taken.
   A path on which `verify` or `count` says nothing about a deliverable that changed.
2. **Where the work is not taken away.** A started worker, or something it started, that is still running after
   the tool has answered; on Windows and on Linux separately. A way the minutes or the count of requests can be
   made not to run out.
3. **Cannot-measure taken as a pass.** A missing file, an empty list, a command that could not start, a timeout,
   an unreadable ledger, a second process writing at the same time: does each end in a refusal or an error, or in
   an answer that reads as fine? Check the exit codes against what the header says.
4. **The code against the design ranges.** A rule of 9.3, 9.23, 9.26 or 9.29 that the code does not do, does
   differently, or does only on one system.
5. **The selftest.** An arm that cannot fail; an arm whose name says one thing and whose code checks another; a
   known-bad arm that is red for a reason other than the one it is there for; an arm that depends on the clock or
   on the machine; a helper whose fault would turn every arm green. Arms the design ranges fix that are not there.
6. **C20c, `mutants.py`, `mutants_check.py`.** A way C20c passes without the selftest having passed. A way
   `mutants.py` prints RED for a copy whose own arm did not fail, or prints the closing line when a copy stayed
   green.
7. **The six check scripts.** For each: one concrete tree on which the script exits 0 while a thing its header
   says it checks is false. (Reading only — do not run them.)
8. **The two method items against the tool.** A name, an output line or a claim in them that the tool does not
   print or do.

For each finding give: what is wrong; where (`file:line` on both sides when two places disagree); what would
happen in a product because of it, from the user's side; whether you saw it in the lines or inferred it; and how
heavy it is — H: the work is not taken away, or a certificate is wrong; M: a wrong or missing measure; L: the rest.

## What you may and may not do

- You may read and search files in this repository, and run `python method/tools/work-certificate.py --help` and
  `python method/tools/work-certificate.py <subcommand> --help`.
- You may not edit, create or delete any file, commit, or run anything else: not the tool's `--selftest` or
  `--place-check`, none of its six commands, not `mutants.py`, `mutants_check.py`, the check scripts or
  `self-conformance.py`, not `codex`, not another agent. (The tool's ledger lives in the git directory; a command
  run here would write to it.)
- Do not correct anything and do not propose a design. Findings only.

## Your report

Your **last message** is the report; nothing else is collected. Put in it, in this order:

1. What reached you before you read anything: say plainly whether your context already held something about this
   work (titles of recent commits, an index of notes, instructions of the project) and what it said about it.
2. What you read: each file, and whether whole or which part; and what you did not get to.
3. The findings, numbered, heaviest first, each with the five things above.
4. What you looked for and did not find (so that "no finding" can be told from "not looked at").

You have one pass. Nobody will answer questions; if something is unclear, say so in the report and go on.
