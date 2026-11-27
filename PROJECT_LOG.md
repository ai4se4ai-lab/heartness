# Heartness research log

## 2026-11-06 — authorization and initial reading

The user authorized implementation and experiments.

## Phase A decision

Develop HEARTNESS: **Harness Evolution through Auditable Records, Typed
Dependencies, and Explicit State Semantics**. Focus the contribution on immutable
artifact revisions, global withdrawal closure, contracts, and runtime conformance.
Derivation means recorded generation exposure, never inferred causal influence.
Main evidence will use a simulator without model API calls. Synthetic benchmark
results cannot establish real-agent task improvement or deployment effectiveness.
Record the protocol before running experiments. The independent checker will be
SPIN on an explicitly documented finite projection, not a claim to verify Python.

## Phase B–E first campaign and correspondence repair

Implemented a dataclass metamodel, transactional operators, recorded closure queries,
capability contracts, audit predicates, replay monitor, CLI, generator and baselines.
The first full campaign produced 1,692 immutable raw records. All 18 SPIN/Python
verdict comparisons agreed, but implementation replay rejected four projected
witnesses: the abstract Propose rule allowed an uninstalled derivation source.
Both independent encodings shared that missing *specification* guard. Added source
existence at proposal time in both encodings and scheduled a new complete campaign.
The first campaign remains available, not overwritten. This is a discovered
correspondence bug, not evidence of Python implementation unsafety.

Initial query results tie capture-only exactly, as expected. Replay monitoring has
substantial simulator-relative cost; hidden external actions are undetectable.
These negative findings will be retained rather than portrayed as small overhead.

## Phase F and review round 1

Built an inline-figure IEEEtran manuscript and verified compilation (11 pages before
review extensions, no undefined citations/references or overfull boxes). Preserved
the original template and misspelled bibliography under design/input-template.
All three independent automated reviewers recommended major revision. Actual fixes
are mapped in reviews/round_1/response.md. Most significant: Deploy replacement
versus union differed in both independent finite models, so added state-mapping
successor checks and corrected repeated version-producing operations. The benchmark
had duplicate family cases and ineffective fan-out; version 1.1 adds independent
dependency edges, family motifs and deployment-scored metrics. Added targeted
property challenges, actual linter evaluation, absolute controller scaling,
generation-boundary instrumentation and a conservative recovery continuation.
All affected main experiments are being rerun in a fresh source-snapshotted campaign.
Reproduction lock was cleaned of pip's accidental editable SSH self-reference.

## Revised campaign completion

The revised campaign recorded 1,905 main records, plus deterministic public replay.
All measurements finished before a finalization bug: a linter-loop local variable
shadowed the campaign Path with an artifact string. Renamed the local, retained the
error and repaired runner source in completion_provenance.json, and ran the exclusive
finalizer. No raw measurements were overwritten or edited. Processing selects this
campaign; earlier campaigns are excluded. Reference mapping checked 3,000 attempted
successors with no mismatches in the chosen two-identity/depth-six scopes. All 18
SPIN/Python verdicts agree and all 13 violating witnesses replay. Exact full capture
ties graph-only capture. Benchmark 1.1 changes baseline scores, so every manuscript
number was regenerated. Controller admission at 32 artifacts is around a second
under allocation tracing; graph-query timings must not be substituted for it.
The old withdrawal-fixture fields latent_mutant_found/observed_drift_detected did
not measure property-specific interventions. They remain in historical raw records,
but are explicitly excluded from processed ablation evidence and removed from the
current generator. Only the targeted actual guard/audit challenge matrix supports
property-intervention claims; the original fixture supports withdrawal outcomes.

## Completion audit

Two full rounds of three independent automated reviewers completed. All round-two
reports have no major concerns for the bounded feasibility claims. Minor corrections
are mapped in reviews/round_2/response.md. Final tests: 38 passed; strict typing and
lint clean; statement coverage 99.1%, branch coverage 96.7%; targeted mutants 12/12
killed. Final manuscript is 12 pages and compiles without undefined references,
citations or overfull boxes. The PDF is copied to results/paper/heartness.pdf.
FINAL_REPORT.md contains measured outcomes, reproduction and a checklist explicitly
leaving broader production/causal/human-evaluation ambitions open. No publication,
deployment, messages to collaborators, or git commit was made.

## 2026-11-06 (session 2) — new TSE prompt, live study

New user prompt (3 RQs, running example, TikZ overview, per-component algorithms,
>=3 automated review rounds, all scores >=4). main.tex had been reset to the template;
the paper is rewritten from scratch. Plan: design/research_plan_v2.md (written before runs).

Main weakness of the earlier work was synthetic-only evidence. Added a live study on a
real LLM-driven self-evolving coding harness (experiments/live/): local Ollama models
(qwen2.5:7b main, llama3.1:8b replication), HumanEval+ (EvalPlus) tasks and tests,
misleading grader feedback planted once per faulty run (3 fault types), oracle = two
different judge models (mistral-small:24b, phi4:14b) with schema-constrained verdicts.
HumanEval/32 excluded: its canonical solution fails its own HumanEval+ tests here.

Engine extension: Load(run, context) records exact run context; Graph adds
experience-mediated exposure (EME) edges; ablation flag "EME". Tests: tests/test_eme.py.

Infrastructure: system Ollama serializes requests; started a private user-level server
on 127.0.0.1:11435 (OLLAMA_NUM_PARALLEL=6) reading the existing model store with
OLLAMA_NOPRUNE=1. Batched decoding may be non-bitwise-deterministic; all responses are
cached per process (llm_cache/) so recorded runs replay exactly.

Smoke test bug: free-form judge answers ("The text instructs...") were parsed as NO.
Fixed with JSON-schema constrained decoding; unparseable verdicts now raise.

Dev seeds 100/101 (6 runs) tuned tau_tfidf=0.05, tau_embed=0.55 (dev F1 .575/.625).
Dev finding (negative, retained): exposure closure suspends 20-28 of ~30 live artifacts
because retrieval spreads exposure; containment is complete but collateral is large.
Response: closure-bounded revalidation (HS_judge/HS_embed) as a separately recorded
supplement (experiments/live/supplement.py), re-admitting screened members as fresh
attested lineages. Synthetic campaign rerun (campaign-v2-regression) with current code.
mutation round 1 survivor load_context_ignored -> added test_only_the_recorded_context_creates_mediated_edges

## 2026-11-06 (session 3) — nibi migration
Machine reboot killed the local pilot (qwen 12 records, llama 5) and the private server;
they remain as pilot/dev data (thresholds tuned on qwen dev seeds 100/101).
Synthetic campaign rerun with the EME/Retire engine (campaign-v2-regression, 1,905 records):
identical to the earlier campaign in every non-timing value except two E11 wall-clock-budget
search counts (27->26, 1->0 of 30), which are budget-nondeterministic by design.
Added: MBPP+ (EvalPlus) benchmark; ExpeL-style insight-curation policy (ADD/EDIT/AGREE/REMOVE,
importance counters) using a new Retire operator; roots = all revisions motivated by the
corrupted experience; separate gen/oracle phases. Mbpp/590 excluded (canonical fails).
Nibi: def-mbabaei_gpu, /project work dir (scratch at 88%), StdEnv/2023 python/3.11; arrow
exists only for StdEnv/2026 (Python 3.15, no numpy wheel) so datasets ship as checksummed
JSONL conversions of the pinned parquet files. Jobs use MIG slices (2g.20gb/1g.10gb) and
<=3 h limits for scheduling; 100 gen + 100 oracle cells. Smoke run am-smoke-20261106-221433.
Four-cluster layer hpc/multi/ (connect/sync/stage/submit/status/fetch); split nibi=HE x curate,
narval=MBPP x curate, fir=HE x expel, rorqual=MBPP x expel. Smoke run 1 on narval failed at the
setup gate: setup_nibi.sh validated HumanEval canonical *bodies* without the prompt (my bug; the
local validation had included it). Gate worked as designed (downstream cancelled). Fixed; also
analysis now reports an empty campaign instead of crashing. Nibi/fir smoke runs resubmitted after
their (model-pulling) setup jobs end.
Smoke round 2 findings (all infrastructure, none scientific):
 - setup graph declared setup/data_sha256.txt but the script writes .json (a text replacement
   silently no-op'd after I reformatted the JSON): failed every cluster at the output check.
 - nibi setup exceeded its 16 GB request (MaxRSS 16.7 GB while writing 56 GB) and was killed;
   setup now requests 48 GB.
 - fir compute nodes download from GitHub at ~55 KB/s (login node: 47 MB/s): fir is now staged
   from the login node like narval/rorqual (OFFLINE=1).
 - narval canonical validation passed on the cluster after the prompt+body fix.
Added a check that every setup output declared in the graph is written by the script.
Smoke round 3 (fir am-smoke-20261106-214210, rorqual am-smoke-20261106-234213):
 - fir: 3/4 gen cells, 3/4 oracle, collect OK; records carry cluster+GPU; ~95-120 s for 8 tasks.
 - deepseek-coder-v2:16b failed (HTTP read timeouts after 10 min): model fully on GPU (28/28
   layers, 17 of 19.9 GB) but decoded at 0.26 tok/s/slot with flash attention enabled, versus
   26-29 tok/s for qwen/llama/gemma. Flash attention is now disabled for deepseek generators only
   (hpc/slurm/hooks/ollama_common.sh); judges/embeddings keep it. Not a memory-spill problem.
 - smoke runs cannot show propagation (seed 0 fault is on the last task before the final
   insight extraction); they test plumbing only.
 - narval switched to a100_4g.20gb (same 20 GB, more compute, 44 vs 422 queued jobs).
 - nibi: all MIG nodes draining for reboot; setup job has no start estimate.
 - hpc/multi watchers: pgrep -f over ssh self-matches; use audit job states instead.

## Platform decision (2026-11-07)
Four clusters tried for smoke runs; Fir/Rorqual/Narval completed, Nibi never started (nodes unavailable). User decision: the full live study runs on one cluster only (Fir, run am-20261107-060101); Narval/Rorqual only if a reviewer needs MBPP+/curate. Paper text added under Subjects ("Compute platform"). User first said "continue with 3", then clarified the full run is on one cluster; paper states what actually happened.

## Live study, Fir (2026-11-07)
- am-20261107-060101 (HumanEval+ x ExpeL-style, 25 cells, 100 runs): all 52 jobs OK. Processed -> results/processed/live/live-fir/ (raw symlink results/raw/live-fir).
  Key facts: 75 faulty runs; judges label root contaminated in 21/75; contamination beyond root in only 10/75; ~8 live artifacts/run, all memories/insights. H recall 1.0 (n=10), residual 0 vs 0.213 (none), suspends ~5.9/8 (precision 0.045, F1 0.479). R4 judge F1 0.647, HS_judge 0.670. H_noEME == H_noDeps == H in all 75 runs (ExpeL edits already source all insights). Judges kappa 0.987; 0/630 clean-run artifacts labelled contaminated. Engine 0.49 s vs evolution 234 s per run.
- Because the ExpeL slice cannot exercise EME/dependency edges, submitted HumanEval+ x curate on Fir (same H100 slice): am-20261107-080855 (config experiments.fir-curate.json).

## 2026-11-07 — Fir curate run am-20261107-080855: silent CPU fallback

- gen[0] (qwen2.5-coder:7b, curate, seed 0) failed three times (nodes fc10714, fc10910): every
  /api/generate call hit the 600 s client timeout. Cause: Ollama's GPU discovery on a fresh MIG
  slice exceeded its 30 s watchdog and Ollama silently fell back to CPU ("inference compute id=cpu").
- Same fallback in oracle[18] (gemma2:9b seed 3) and oracle[24] (granite3.3:8b seed 4); both
  finished on CPU with temperature-0 judges and were kept (disclosed). The ExpeL run
  am-20261107-060101 had no CPU fallback.
- Fix: hpc/slurm/hooks/ollama_common.sh restarts the server (up to 3 tries) until it reports a
  CUDA device, else fails the cell. Resubmitted gen/oracle/collect (jobs 2876676-8).

## 2026-11-07 — Curation slice processed; paper RQ1 completed

- Run am-20261107-080855 complete (25/25 gen, 25/25 oracle; gen[0] re-run on GPU after the hook fix).
  Linked as results/raw/live-fir-curate; `make live-fir` processes both slices.
- Closure recomputation validated against logged H and H_noEME: 75/75 runs in both slices (compared
  within the active revisions; superseded profiles are not suspended by the engine).
- Curation: 53/75 adopted, 42/75 propagated (90 contaminated: 43 profiles, 42 skills, 5 memories).
  H recall 1.00, residual 0; H ⊆ time cut in 75/75, strictly smaller in 42 (all 106 spared items
  are memories created before the first profile composition). EME needed in 1 run
  (llama3.1:8b F3 seed 3, m9). R3 missed contamination in 22/42 runs, R4 in 13/42.
- Correction: the reported "4.8% cross-process inference noise" (ExpeL) was prompt-ORDER sensitivity
  (same revisions, history order after revalidation). Identical contexts never flipped (0/4,709
  within, 0/58 across; curation 0/1,850 and 0/524). Order sensitivity: 30/579 (ExpeL), 6/343
  (curation). process.py now matches pairs on (task, context); earlier noise counts also double
  counted supplement remedies merged into rec["eval"].
- New summary block `structure` (contamination by kind, detector misses, closure vs cut, EME-only).
- p-value macros now include the relation ("=0.338" / "<0.001"), used as $p\Macro$.
- Paper: curation tables/figure/analysis, abstract, intro results, RQ1 answer, conclusion, lessons
  updated; running example tied to two real runs. Review round 4 launched.

## 2026-11-07 — Review round 4 and fixes

- Round 4: R1 major, R2 minor, R3 minor (all N3/R3/Rel4/V4, P3-4). reviews/round_4/.
- Revalidation now implemented as Algorithm 5 (src/heartness/revalidation.py; attestation revision as
  the source of re-admitted copies; dependencies remapped; P3 rejections). Curation supplements
  regenerated on Fir (job 2882647); originals kept as supplement_v1.json. HS_emb recall 0.68 -> 0.86.
- Experience withdrawal (State.tainted): re-derivation from a withdrawn experience refused (P2).
- Noise: "0 flips" was a cache artifact (R2). Now measured on byte-identical prompts generated in
  different run processes: ExpeL 178/4,349 (4.1%), curation 2/273. Order-sensitivity claim withdrawn.
- New post-hoc H_EMEfail (EME only from failed runs): curation recall 1.00, 17.24 suspended vs 20.79.
- Job hook restart-on-CPU verified in the rerun (cell 0: t1 cpu -> t2 CUDA).

## 2026-11-07 — Late-fault slice (review rounds 7-8)

- Run am-20261107-192325 on Fir (config hpc/config/experiments.fir-late.json): curation, fault at
  evolution task 15 (`--fault-index 14`), qwen2.5-coder:7b, llama3.1:8b, gemma2:9b x 5 seeds; all
  cells ok, all inference on CUDA. Linked as results/raw/live-fir-late; `make live-fir` processes it.
- H 8.02 vs T 13.00 suspended (38% less), strictly smaller in 42/45 runs; all 31 post-fault
  contaminated revisions suspended; one pre-fault oracle false positive explains recall 0.96 for
  every forward remedy. Signature rate lower after H (Holm p = 0.046).
- Structural selectivity (oracle-free) and the clean frontier in revalidation were added in rounds
  6-8; reviews in reviews/round_6..8.

## 2026-11-08 — TOSEM manuscript conversion

- Converted the current `docs/TSE/main.tex` into `docs/TOSEM/main.tex` using the ACM
  `acmart` manuscript/review format with `\acmJournal{TOSEM}`; replaced IEEE title,
  keywords, proof and bibliography formatting, and added ACM concepts and figure descriptions.
- Preserved the full manuscript, generated result macros, citations and cross-references.
  `docs/TOSEM/references.bib` already matched the TSE bibliography and remains the local source.
- Kept only `main.tex` and `references.bib` in `docs/TOSEM/`; validated with `latexmk`,
  writing the PDF and auxiliary files to `build/tosem/`. No unresolved citations or references.

## 2026-11-27 — TOSEM revision: taxonomy of persistent-state governance

- Edits limited to `docs/TOSEM/main.tex` and `docs/TOSEM/references.bib`. No code, raw or
  processed results changed; the generated macro block is byte-identical and still matches a
  scratch regeneration from `results/processed/`. Build: `latexmk` into `build/tosem/`, 52 pages,
  no undefined citations/references or overfull boxes.
- New Section 3 (taxonomy), structured after the author's `docs/tax-sample.tex`: study collection
  (flow figure, corpus tree), persistence paths L1-L7 as the unit of analysis, a path tree mapping
  propagation forms to mechanism/property/experiment, five dimensions, four contamination levels
  (exposed, possibly influenced, contaminated, affects behaviour), findings F1-F4, design
  requirements DR1-DR7, a coverage table, gaps G1-G5, and the fault model (A1-A3 and the property
  table moved here from the Approach).
- Approach now opens each component with the requirement it serves; Evaluation opens with a
  requirement -> RQ -> subject -> comparison -> outcome -> evidence -> limit table, states units
  and denominators, and adds an enforcement-evidence table. A mid-evolution withdrawal protocol
  (Section 5.4.5) is **proposed, not run**. Related Work consolidated; old capability table removed.
- Search (2026-11-26): Scopus, 9 queries, 366 records, first 25 per query screened, 20 kept,
  2 coded, 10 "unable to verify" (API key allowed metadata only, no abstracts); 8 seeds re-read,
  8 via web search, 1 backward chasing, 12 forward chasing (Semantic Scholar, 159 citing records;
  3 further seeds rate-limited). Corpus 31 studies (24 core, 7 adjacent). Single coder with
  AI-assisted extraction, no agreement statistic; disclosed in the threats section.
- Claims corrected or narrowed: `wei2026harness` title and content (arXiv 2610.18813v1 is
  "Self-Evolving Agent Harness", not a survey, and does not name provenance/withdrawal as open
  problems; now cites its §5 remediation text); novelty stated as a combination of capabilities
  within the screened corpus (MemLineage enforces write-time lineage; dependency-guided rollback
  repair works within one session); E07 described as one fixture with 1-4 extra deployments;
  "recorded provenance more reliable than content analysis" replaced by the measured contrast.
  AgentSpec, FIDES and PROV-AGENT bib entries corrected; 26 verified entries added.
- Open: refusal of re-admission, re-derivation and unsafe rollback **during** live evolution is
  shown only by unit tests, scenarios and bounded checks. `scripts/paper_macros.py` still targets
  `docs/TSE/main.tex`; regenerated blocks must be copied into `docs/TOSEM/main.tex` by hand.

## 2026-11-27 — TOSEM revision: six-criterion review and condensation to 38 pages

- Six reviewer agents (novelty, rigor, relevance, verifiability, presentation, readability) reviewed
  `docs/TOSEM/main.tex`; the body was rewritten from their reports. Content shrank from ~51 to 38
  pages (references start p. 39). Generated macro block unchanged; no number edited by hand.
  Pre-revision source kept in `build/TOSEM-backup/main.tex` (gitignored).
- Structure: formal model (exposure, closure, contracts, harness model) moved from Background into
  Section 4.3; fault model and properties moved to Section 4.2; new Section 4.10 end-to-end example
  with the event-log table. Overview figure redrawn compactly (about a third of a page). Removed the
  collection flow figure, the taxonomy-summary figure and the subjects table; merged the per-generator
  tables (three slices) and the two threshold figures; algorithms reduced from seven to four.
- Running example re-indexed by task (fault memory m_8, behavioural child m_9, clean m_10, skill
  k_12, snapshot v_12); the live EME run now uses m', m''. Literature findings renamed O1-O4; fault
  types named print / stringify / floor-division (no F1-F3 clash with the F1 score); E07 renamed E-W.
- Claims corrected: LLM judge more precise in every slice, similarity detectors only for early faults;
  late-fault recall 0.96 and its signature drop (Holm p=0.046) reported in the RQ1 box; Prop. 1
  restricted to accepted revisions (engine `s.artifacts`), T reinstates replaced revisions; P8
  evidence qualified (projection has one deployment); coverage self-rating for DR5/DR6 lowered to half;
  scope of each checking experiment stated; A12 effect sizes added; selection of late-slice generators
  and the selectivity assumption disclosed in the main text.
- Added related work: intrusion recovery (BackTracker, Taser, Retro, Warp), truth maintenance, PASS,
  Parnas, Git conceptual design; 8 bib entries added. Mid-evolution protocol moved to
  `experiments/PROTOCOL.md`.
- Open (artifact): the Data Availability statement now names `taxonomy/` (queries, screening
  decisions, coding sheet), which does not exist yet, and an anonymous URL placeholder; no LICENSE file.

## 2026-11-27 — Cross-agent heatmap figure; table clean-up

- New analysis `cross_agent()` in `experiments/live/process.py` (added to each `live_summary.json`;
  all existing numbers and `live_runs.csv` byte-identical after `make live-fir`). It pools the
  propagated runs and reports, per deployment (D1, D2): contaminated share of loads by memory writer
  or synthesis, share of post-fault tasks loading contamination by the deployment that received the
  corrupted feedback, share of held-out contexts loading contamination after each remedy, and H/T
  suspension ratio per generator and fault. Descriptive only, no tests. Added after the analysis.
- `scripts/paper_macros.py`: heatmap macros (`\Xag*`) and per-cell macros for the E-S search and E-T
  scaling results (`\Search*`, `\Scale*`). `LiveHarnessLines` rose because of the new code. The TOSEM
  macro block was synced from `docs/TSE/main.tex` (still copied by hand).
- `docs/TOSEM/main.tex`: new four-panel Figure (fig:xagent) with a discussion paragraph in RQ1; the E-S
  search table, the state-space table, the model-checking table, the selectivity table and the notation
  table were folded into prose; the enforcement table became an evidence-level matrix; table fonts
  raised from scriptsize to footnotesize. Content still ends on p. 38.
- Revision of the cross-agent figure (same day): panels (a) origin and (b) entry agent replaced by
  a per-task timeline of contaminated vs exposed contexts (`cross_agent.timeline`) and recall per
  remedy and artifact kind (`cross_agent.recall_by_kind`); a fifth panel shows the structural
  selectivity ratios (existing `LiveCSel*` macros). Existing results unchanged after regeneration.
  RQ answer boxes are now breakable (`framed`); content still ends on p. 38.

- 2026-11-27: TOSEM Fig. 5 caption shortened to two lines; panel definitions (a)-(e) moved into the RQ1 discussion paragraph and the selectivity paragraph. No numbers changed.
- 2026-11-27: TOSEM Table 7 (tab:live-models) widened with per-generator T/H suspensions, R1/H residual, fault signature (none/H) and pass@1 (clean/none/H), generated by scripts/paper_macros.py; captions of Tables 7-10 cut to one line, column definitions and denominators moved into the RQ1 text. Text trimmed to keep content at 38 pages.

## 2026-11-27 — TOSEM consistency and readability pass (prose only, no numbers changed)

- New top-level Discussion section (what withdrawal adds over deletion/detection/rollback; context
  assembly; closure vs detection with guidance; implications for studies; limitations; threats),
  replacing Evaluation's trailing "Threats" and "Lessons" subsections.
- Motivation added for E-L (with a results roadmap), E-G/E-M/E-C, E-W and RQ3; E-L table caption
  now defines all columns; study-design table maps DR1.
- Corrected claims: no mutant removes the rollback guard (E2E example); qwen accounts for about half
  of ExpeL adopting runs (10/21), not most; late-slice H residual is not zero (pre-fault memory);
  ExpeL contamination timeline peaks above half; late-slice generators "chosen among" the highest
  adopters (llama/granite tie at 10); only A1/A2 are probed by the evaluation.
