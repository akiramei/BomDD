# Review brief — the kit's text of ECO-129 (order 9.46)

You are reading text that one AI session wrote and that nobody else has read. Your job is to find where it is wrong.
You judge from the side of the person who will rely on it, not from the writer's side. You are not asked to approve
it, and "no finding" is an acceptable result only if you say what you read to reach it.

All paths are relative to the repository root, which is your working directory. Do not `cd` elsewhere.

## What the text is for

A product repository gets a copy of `method/` as `bomdd-kit/method/` and the skills below as
`.claude/skills/<name>/SKILL.md` (`{{METHOD}}` in the text becomes the kit's path). An AI session in that product
follows these files when it carries out a change (an "ECO").

The person who asked for this (the user) said what they are in trouble with and what they expect — their words:

> 私が今一番困っているのは、AIに作業依頼して、目的を達成しても別の目標を自分で建てて、それを達成するまで作業をしつづることです。
> 本来30分出終わる仕事を24時間やり続けたようなことがあり、それを何とかしたいと考えています。

> 私が期待しているのは、作業者が自己ループに陥らないことです。…ビルドした。ビルドエラーなし。みたいなタイミングで、評価者が完了しているか判断。
> 完了していれば、ここで打ち切る。みたいに、作業者から仕事を取り上げるタイミングがあることです。

> 製造側がコードを書き、ビルドをした後、テストや動作確認をするまえに、依頼元に制御を返す、もしくは作業継続の是非を判断を依頼する

> 製造側に作業指示を出すのはControl Plan/M-BOM/Routingの担当AIもしくは、彼が指名した監視役。私には完了条件の通知を行うだけ。

> 「私と条件を共有する」は、Routing担当が私に完了条件を伝えるだけでよい。裁定は不要です。もし、完了条件が不適切だった場合は、
> 現場の修正ではなく、工程の見直しやルール作りの範疇と考えています。

## What you read

The text under review:

- `method/templates/product-profile/change-management.md` — rules R4, R8, R9 and section 4 (read the whole file for
  context; R9 is the new rule)
- `method/templates/product-profile/skills/eco-fix.md`
- `method/templates/product-profile/skills/factory-delegate.md`
- `.claude/skills/factory-delegate/SKILL.md` — this repository's copy of the same skill
- `method/templates/product-profile/skills/eco-accept.md`
- `method/templates/product-profile/skills/eco-turn.md`

What it is to be read against:

- The tool: `method/tools/work-certificate.py` — its header, its `--help`, and its code. Where the text and the tool
  differ, the tool is what a product will meet.
- The design and the user's rulings, in `bomdd/60-change-order-eco-129.md`, **these line ranges only**:
  1303-1422 (9.3 the change), 1454-1484 (9.5 what it will not do), 2002-2098 (9.23), 2194-2221 (9.26),
  2294-2340 (9.29), 3145-3224 (9.42, the part on piece 7), 3318-3375 (9.44).
- The rest of the kit, unchanged by this work: the other files under `method/templates/product-profile/` and
  `method/templates/product-profile/skills/` (`AGENTS.product.md`, `CLAUDE.product.md`, `eco-file.md`,
  `bomdd-next.md`, `operator-layer.md`, …).

**Do not read**: lines 3226-3317 and 3376 onward of the order, `bomdd/60-change-register.yaml`, the commit messages
(`git log`), and the files under `bomdd/reports/eco-129-work-certificate/` other than this brief. They hold the
writer's own list of weak points; your reading should not start from it. Use `offset`/`limit` when you open the
order.

## What you look for

1. **Text against the tool.** Every subcommand, option, verdict word (`CERTIFIED`, `NOT YET`, `LIMIT`, `NO LEDGER`,
   `NOT ASKED`, `CHANGED AFTER CERTIFICATE`, …), exit code and refusal name that the text states — is it what the
   code does? Quote the code line.
2. **Text against the design.** Sentences in the text that the design ranges above do not say; things the design
   says that the text lacks or says differently.
3. **One ECO, walked literally.** Take a session in a product that follows `/eco-fix` step by step for a change to
   `src/`, with a factory that can be started as a command. At which step, by which words, is the work taken away
   from the worker? From the session itself? Where can a session that follows every sentence still go on working
   with nothing in the text ending it? Where is the user told something, and where must the user answer?
   Then the same walk for a session that writes the code itself and never calls the tool: what, by the text, shows
   that to the user, and when?
4. **Contradictions.** Between the files; between R9 and R4/R8; between the two copies of `/factory-delegate`
   (`git diff --no-index` on them — which differences are more than the header and the tool's path?).
5. **The rest of the kit.** Does any unchanged file still tell the session to write the product code itself, to have
   the factory run the tests, or otherwise say the opposite of R9, with nothing pointing to R9?
6. **A reader in a product.** A term used and never defined, a step that names a file or an output the reader cannot
   find, a sentence that can be read two ways with different actions.

## What you may do

- Read and search files in this repository.
- `python method/tools/work-certificate.py --help` and `python method/tools/work-certificate.py <subcommand> --help`.
- `git diff --no-index -- method/templates/product-profile/skills/factory-delegate.md .claude/skills/factory-delegate/SKILL.md`

Nothing else. In particular: no edit, no new file, no commit, no `git log`, no network; do not run
`work-certificate.py` with `designate`, `run`, `request`, `export`, `verify`, `count`, `--selftest` or
`--place-check`; do not run `v1_kit.py`, `v2_kit.py`, `self-conformance.py` or `codex`; do not start other agents.
If you think something can only be settled by running it, say so as a finding marked "not checked".

## What you return

Your last message is the report, and it is the only thing that is read. One pass; do not polish.

1. **What you read** — files and line ranges, and anything in "do not read" that you opened anyway.
2. **Findings**, most serious first, at most 20. For each:
   - the kind: `wrong against the tool` / `differs from the design` / `a session can keep working` /
     `contradiction` / `rest of the kit` / `reader cannot follow`
   - `file:line` and the words quoted
   - what it conflicts with — `file:line` and the words quoted (the tool's code, the order, the user's words above,
     or another line of the text)
   - what would happen in a product because of it, in one sentence
   - `read` (you saw both lines) or `inferred`
3. **The two walks** of item 3, as short step lists.
4. **What you did not check.**

Do not propose rewrites longer than a sentence. Do not report style.
