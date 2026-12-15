# Change Order — ECO-133 (a change is one piece of work: the screen once before it, only the changed part's tests during it, the heavy tests and the evidence once on the final form; replies to the user within minutes)

> Request: the user, 2026-12-16, after the measurement of ViewTube Issue #24 (adding search conditions: a week).
> 「ViewTubeのissue #24、検索条件を追加したたけで１週間もかかりました。これはBomDDが肥大化したことが原因です。」
> Contract First and its sibling projects are the reference for making BomDD lighter. The user's points, in order:
>
> - 「返事待ちなのは、キャプチャーを撮ったりでなん十分も待たせるため、私は黙って待っているわけにはいかないため離席するからです。
>   数分で応答を返すのなら私は離席せず、回答していた。」
> - 「一部を修正して、エビデンスを取り、残りの一部を修正して、エビデンスが無効になり、また、エビデンスを取る、という、
>   ピンポイントに単体テストすればよいのに、僅かな修正でE2Eテストのような重いテストを回すのも理解できません。」
> - 「修正にステップA,B,Cが必要なら、A,B,Cがセットのはずです。…私は、A,B,Cを行う前に画面を作り、A,B,Cを行って、
>   テストをするべきと言っています。」
> - 「コメントの間違いを修正するときには、間違いが複数個所あるのに、１か所直すごとにキャプチャーを撮っていました。
>   各ステップを作業の区切りだと考えているのでは？」
>
> Filed on the user's 「起票して始める」 (2026-12-16). Records are English-primary.

## Equipment

- Filing: requested/resolved `claude-opus-5-5`, Claude Code (desktop app), provenance **self-reported**.
- producer: EQ-006

## 0. Measurement (basis of the filing)

Read from ViewTube's session transcripts (main session and four forks), 2026-12-06 15:16 to 2026-12-15 14:59, and its git
history. The tools and raw outputs are in a temporary folder and are not kept.

- **Elapsed 12,943 minutes** (about 9 days). Waiting for the user's reply 5,963 (46%); the AI's own work 2,382 and
  background runs 2,586 (38% together, 83 hours); tool calls held without a result 2,012 (16%).
- **The waits follow the long runs.** In the user's words above: the AI ran tens of minutes at a time, so the user left.
- **One finding, one fix, one commit, one capture.** ECO-VT-289 delivered four times; each delivery had its own R8 and
  completion reviews (32 completion-review sub-agents across #24; 77 sub-agents, 1,804 active minutes). The fourth
  delivery (`6be36db6`, build 65) changed comments only — 0 code lines — and still ran R8 twice, completion reviews 19 to
  22, a distribution and a real-window check (477 minutes of work, 384 of waiting); its commit hook re-took all 28
  capture plans (219 states, 510 s). ECO-VT-288 and ECO-VT-292 each made their own drawing. ECO-VT-292 deleted two
  sentences and then re-ran R7's capture (27 min) and comparison (22 min); its delivery commit's hook re-took every
  capture plan again (10.8 min).
- **Evidence is tied to the committed content**, so one changed comment voids it and it is taken again.
- **Disk.** On 2026-12-13 the leftovers under ViewTube's `.agent-disposable` were 204 GiB (160 from #24: review copies
  95, captures 37, trial builds 14, per-build trees 8, other 6); free space went from 42.9 to 243.6 GiB when they were
  deleted. Tool calls held by ECO-132's floor while free space was under 30 GiB: 1,357 minutes over five stops.
- **Two estimates of the same change under Contract First** (judgements, not measurements): the producer's 8.5 to 13.5
  hours of work; Contract First's own (Navigator) 12 to 24 hours.

## 1. Change request (frozen at filing)

- **W1 — one change, one piece of work.** The steps a change needs (A, B, C) are collected first and done as one piece
  of work. A finding is not a boundary: when one is found, the same kind of error is searched for everywhere and fixed
  together. No new ECO, build or delivery per finding.
- **W2 — the screen once, before the steps.** The drawing (the screen) is made once before A, B and C, and compared once
  at the end. It is not made again per step or per fix.
- **W3 — tests by size.** During the work, only the tests of the part that changed (a class or a unit; seconds to a
  minute). The full suite, the real-window build and any capture run once, on the final form; after a fix, only that
  final run again. A change that does not change behaviour (a comment) takes no capture, no distribution and no
  acceptance run.
- **W4 — evidence once.** The final passing run is the evidence. Intermediate states take none, and evidence is not tied
  to a commit's content in a way that a comment change voids.
- **W5 — reviews when they are worth it.** R8, R9 and completion reviews are not run by default on every delivery. A
  review runs when the user asks for one or when existing behaviour changes.
- **W6 — replies within minutes.** No message of the user waits more than 5 minutes for a reply. A long run goes to the
  background while the AI keeps answering; a question is asked before a long run starts, not after it.
- **W7 — no transcription to ledgers.** A fact is written once, in its canonical place (requirement, specification,
  test).

## 2. Where (frozen at filing; the exact lines are found in manufacture)

- This repository: the playbook (`method/bomdd-playbook-v1.md`), the product profile distributed to products
  (`method/templates/product-profile/`), the onboarding entry (`method/onboarding/`), and any check in `method/tools/`
  that requires per-delivery reviews, captures or evidence.
- **The products' part is separate**: ViewTube's commit hook that re-takes every capture plan, and its process profile,
  go to an ECO in ViewTube. It is named here and not claimed as done by this ECO.

## 3. Acceptance (frozen at filing)

required_gates: [V1, V2, V3]

- **V1 — the text and the checks.** W1 to W7 are in the playbook and the product profile; every check in `method/tools/`
  that would fail a change made this way (no per-delivery review, no intermediate evidence, one capture run) is changed
  or removed, and the change is listed.
- **V2 — the next real change (measure).** The next change of a product made under these rules is measured the same way
  as #24: no message of the user waited more than 5 minutes for a reply; the drawing was made once; the full suite and
  the captures ran once on the final form (plus once per fix round); a comment-only change took no capture. The work
  (AI plus background) and the elapsed time are recorded beside #24's.
- **V3 — the gate.** The full self-conformance exits 0 before each push; CI is green for each pushed commit (read by the
  full SHA).

## 4. Manufacture — piece 1 (2026-12-16)

- **Where the heavy rules live.** R7 (side-by-side with the drawing's captures before golden, per UI-touching fix) and R8
  (an independent review of every ECO touching `src/` or `test/`, up to two rounds, before golden) are in the product
  profile's `change-management.md` §2 and in `/eco-fix` steps 3.5 and 3.6. The playbook names them only in history.
  ViewTube's completion review is its own rule (R10, ECO-VT-284) and its commit hook's capture sweep is its own — both go
  to the products' part.
- **Checks in `method/tools/`.** None requires R7 or R8: the R7/R8 labels found in `bomdd-run.py`, `work-certificate.py`
  and `bom-structure-check.py` are those tools' own rule or finding numbers; no script under `method/templates/` reads
  "R8 対象外", "セルフゴールデン" or an independent-review record. **V1's second half has nothing to change** (by grep of
  those words; not by running a change made the new way).
- **Changed:**
  - `method/templates/product-profile/change-management.md` §2: a new first item, 「作業の単位と重さ」 — W1 to W7 in the
    profile's words, with R1 to R9 applied inside it; R7 runs once on the final form and not for a change that does not
    change behaviour; R8 runs once on the final form, for a change of existing behaviour or on request, and its
    exemption now covers comments, documents, mechanical changes and additions that do not change existing behaviour.
  - `method/templates/product-profile/skills/eco-fix.md` steps 3.5 and 3.6: the same triggers; one line saying 3.5, 3.6
    and the full suite run once on the final form, only the changed part's tests during the work.
  - `method/bomdd-playbook-v1.md` §8: one paragraph after step 6 (candidate), with #24's numbers and a link to the
    profile.
- **Not changed:** R9 (the worker and the certificate) — its own cost line already says a one-line change costs one
  worker launch; whether R9 stays the default is left to V2's measurement. Products already initialised keep their copy
  of the kit until they take a new one.
- `--quick` exit 0 after the change.
