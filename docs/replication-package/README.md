# Heartness: Replication Package

This package lets reviewers check every result reported in the paper *Bad Habits Die Hard: A Model-Driven Approach to Traceable Self-Evolving Agent Harnesses*. It contains the implementation of Heartness, its test suite, the live self-evolving harness, the synthetic benchmark, the model-checking encodings, all raw records and cached LLM responses behind the reported evaluation, the processed results, and the script that generates every number printed in the paper.

**What the evidence supports.** The study shows *containment* and *traceability*: what withdrawal suspends, what remains loadable afterwards, and whether the guards hold. It does not claim better agent task performance or production readiness. A "source" or an "exposure" edge records what a generation step was shown. It is recorded exposure, not proof of causal influence.

---

## 1. Check the results in five minutes (CPU only, no GPU, no network)

Requirements: Linux or macOS, Python 3.11 or later, `make`. For the full test suite you also need a C compiler, `git` and `yacc`/`bison` (to build SPIN).

```bash
make setup        # virtual environment, pinned dependencies, editable install, SPIN from a pinned commit
make check        # re-derive all processed results and all paper numbers from the raw records
```

`make check` (`check_results.py`) takes about 20 s. It

1. re-processes the synthetic campaign (S2) and the Voyager replay metadata (S3),
2. re-processes the three live slices (S1) from their run records, oracle labels and cached LLM responses, without starting a model server,
3. regenerates every number in the paper with `scripts/paper_macros.py`,

and then compares the results with the shipped files and with `results/processed/paper_macros.tex`, the generated macro block the manuscript was typeset with. The expected output is

```
Paper macros: 2371 in the paper, 2371 regenerated, 2371 identical, ...
OK: every processed result and every non-timing number in the paper was reproduced from the shipped raw records.
```

The check restores the shipped files afterwards; `python check_results.py --keep` keeps the regenerated ones instead. Wall-clock timings reported in the paper are read from the records, not re-measured, so they also match.

Integrity of the shipped files: `sha256sum -c MANIFEST.sha256`.

## 2. Deeper checks

| Goal | Command | Needs | Time |
|---|---|---|---|
| Lint, strict typing, 60 tests with the statement/branch coverage gate | `make test` | SPIN from `make setup` | ~1 min |
| All hand-seeded guard mutants are killed by the tests | `make mutation` | – | a few min |
| New synthetic campaign (S2, all experiments, 30 seeds per configuration) | `make experiments results` | SPIN | tens of minutes |
| Voyager skill-library replay (S3) | `make realistic` | – | < 1 min |
| Paper numbers from your new campaign | `make macros` (writes `results/processed/paper_macros.tex`) | – | seconds |
| Re-run the live study with new LLM generations | `hpc/` pipeline, Section 7 | Slurm cluster with GPUs | ~1 day |

`make experiments` always writes a *new* campaign under `results/raw/campaign-<timestamp>/` and never overwrites the shipped one. `make results` processes the most recent main campaign. Semantic results are deterministic for fixed seeds. Timings, environment records and the wall-clock-budgeted search counts of E-S are not byte-identical across machines.

## 3. Package layout

| Path | Content |
|---|---|
| `src/heartness/` | The approach: harness model, controller with guards, closure, capture, revalidation, checker, monitor, CLI (about 1,200 lines) |
| `tests/` | pytest suite (60 tests); `scripts/check_coverage.py` is the coverage gate, `scripts/mutation.py` the guard mutants |
| `experiments/live/` | S1: the self-evolving coding harness, its two policies, fault injection, remedies, oracle and analysis |
| `experiments/run.py`, `experiments/process.py` | S2: synthetic campaign E01–E16 and its processing |
| `experiments/realistic.py` | S3: replay of Voyager's published skill library |
| `experiments/PROTOCOL.md`, `experiments/EXPERIMENT_INDEX.md` | Pre-specified protocol and hypotheses; raw-record index of the synthetic campaign |
| `benchmark/` | EvoTraceBench 1.1 generator and `DATASHEET.md` |
| `formal/SCOPE.md` | What the bounded model checking covers and what it omits |
| `scripts/paper_macros.py` | Generates every number in the paper and `results/processed/paper_macro_index.json` |
| `results/raw/` | Raw records (Section 6). Treat as read-only |
| `results/processed/` | Derived tables and summaries, including `paper_macros.tex` and `paper_macro_index.json` |
| `results/validation/` | Coverage, test and mutation reports used by the paper |
| `results/figures/` | Figure data and the capture plot |
| `hpc/` | Slurm pipeline that produced the live runs (Section 7) |
| `check_results.py`, `MANIFEST.sha256` | Reviewer check and file hashes |

## 4. From the paper to the implementation

### 4.1 Concepts and definitions

| Paper | Implementation |
|---|---|
| Harness, step, safety (Defs. 2.1–2.3, Sec. 2) | `model.State`, `engine.Engine.apply`, `properties.violations` |
| Running example (Sec. 2.2) and end-to-end example (Sec. 4.10, Table 5) | `simulator.example()`; `examples/recovery.py` walks through withdrawal, a rejected rollback and a redeploy |
| Revision, immutable identity (Def. 4.1) | `model.Artifact` (frozen dataclass); `model.digest` / `Artifact.hash` give canonical SHA-256 identities |
| Exposure: source, dependency and experience-mediated edges (Def. 4.2) | `Artifact.sources`, `Artifact.dependencies`, `Artifact.experiences`; the graph is built in `graph.Graph` |
| Exposure closure Cl(F) (Def. 4.3) | `graph.Graph.closure(sources, dependencies=...)`, plus `descendants`, `origins`, `impact` |
| Contracts (Def. 4.4) | `model.Contract`; consistency is checked by `Engine._consistent` |
| Harness model (Def. 4.5) | `model.State`, `HarnessVersion`, `Experience`, `Proposal`, `ValidationRecord`, `ExternalEffect`, `Event` |
| Time-cut bound (Prop. 1) | `Engine.rollback_plan`, `Engine.last_good_version`; live remedy `T_since_fault` |
| Invariant (Prop. 2) | Hand proof sketch in the paper; executable counterpart `properties.violations`, checked after every step in the tests |

### 4.2 Components C1–C7 (Sec. 4, Fig. 3, Table 3)

| Component | Paper | Code |
|---|---|---|
| C1 Harness model | Sec. 4.3 | `src/heartness/model.py` |
| C2 Host-side exposure capture | Sec. 4.4, Alg. 1 | `src/heartness/capture.py` (`prepare`, `propose`); in the live harness the context assembled for every generation is recorded as the revision's sources (`experiments/live/harness.py`: `context`, `solve`, `compose`, `extract`) |
| C3 Guarded admission (Propose, Validate, Accept) | Sec. 4.5, Alg. 2 | `Engine.apply`, branches `Propose/Derive/Edit/Merge`, `Validate`, `Accept`; live: `Harness.admit` |
| C4 Closure, withdrawal and rollback | Sec. 4.6, Alg. 3 | `graph.Graph.closure`; `Engine.apply` branches `Withdraw/Quarantine`, `Rollback`, `Deploy/Reuse`, `Load`; `Engine.withdrawal_plan` |
| C5 Closure-bounded revalidation | Sec. 4.7, Alg. 4 | `src/heartness/revalidation.py` (`plan`, `revalidate`, `clean_frontier`); live: `experiments/live/supplement.py` (HS_judge, HS_embed) |
| C6 Bounded model checking and correspondence | Sec. 4.8 | `src/heartness/checker.py`: finite projection, explicit-state BFS (`bfs`), Promela generator (`promela`), SPIN run (`spin_check`), witness replay (`replay`); correspondence in `experiments/correspondence.py`; scope in `formal/SCOPE.md` |
| C7 Runtime conformance monitor | Sec. 4.9 | `src/heartness/monitor.py` (`monitor`, `observation_summary`) |
| Command-line interface | Sec. 5.1 | `src/heartness/cli.py`: `heartness trace / impact / withdraw / rollback-plan / monitor / check / export-model` over saved event logs |

Each guard can be disabled individually through `Engine.disabled` (a set of property identifiers, plus `EME` for experience-mediated edges). The mutants of `scripts/mutation.py`, the guard challenges of E-G and the live ablations are all built this way.

### 4.3 Lifecycle properties P1–P10 (Sec. 4.2, Table 4)

The guard that enforces each property calls `Engine.require(condition, message, property_id)`, and `properties.violations` audits a state for all of them.

| Property | Enforced in `engine.py` | Evidence in the paper |
|---|---|---|
| P1 every revision has an experience or an authorized seed | `Propose` branch: unknown experience, no history, unknown motivation | E-G, tests |
| P2 nothing active is in the closure of withdrawn lineage | `_safe` check on every state change; `Withdraw`, `Rollback`, `Load` branches | Prop. 2, E-G, E-M, E-W, E-L |
| P3 active and deployed sets are contract-consistent | `_consistent`; `Retire` branch | E-G, E-M |
| P4 accepted/loaded content equals validated/snapshot content | `Accept` (validated candidate), `Load` (snapshot content drift) | E-G, E-M |
| P5 rollback restores the recorded set; effects are never removed | `Rollback` branch, effect log | tests, E-W |
| P6 derivation endpoints exist; the derivation graph is acyclic | `Propose` branch | E-G |
| P7 history and identities are append-only | hash-chained history | transition audit |
| P8 no deployment holds closure members | deployment-wide suspension (disabled as `H_local`) | Prop. 2, E-M (one deployment), E-L |
| P9 an accepted proposal's base is the current snapshot | `Accept` branch (stale proposal base) | E-G, E-M |
| P10 event chain and observed digests agree with replay | `monitor.py` | E-R |

## 5. From the evaluation to the results

### 5.1 Subjects (Sec. 5.2)

| Subject | What | Raw data in this package |
|---|---|---|
| S1 live harness | HumanEval+ (EvalPlus revision `d32357cf`), 5 open-weight generators, ExpeL-style and curation policies, seeds 0–4, three planted faults plus a paired clean run per seed: 200 runs; plus the late-fault curation slice (fault at task 15, 3 generators, 45 faulty runs plus paired clean runs). Two judge models (`mistral-small:24b`, `phi4:14b`) form the content oracle. | `results/raw/live-fir` (ExpeL-style), `live-fir-curate` (curation), `live-fir-late` (late faults). These are links into `results/raw/hpc/fir/<run-id>/live/` |
| S2 synthetic | EvoTraceBench 1.1, construction-time ground truth | `results/raw/campaign-v3-final/` (1,905 records) |
| S3 public replay | Voyager's published skill library: 12 revisions replayed as 36 controller events | `results/raw/realistic-20261106T211001890754Z/` |
| Threshold pilot | Local pilot that tuned the R2/R3 thresholds before any reported run (dev seeds 100, 101) | `results/raw/live-qwen25-7b/thresholds.json`, `results/raw/live-qwen-thresholds.json` |

### 5.2 Names in the paper and in the code

| Paper | Code / raw records |
|---|---|
| Fault types print / stringify / floor-division | `F1` / `F2` / `F3` (messages in `experiments/live/harness.py`, signature detectors in `experiments/live/tasks.py`) |
| ExpeL-style policy / curation policy | `policy: "expel"` / `policy: "curate"` (`Harness.evolve_expel` / `Harness.evolve`) |
| Roots of a faulty run | `record.json` → `roots` |
| No remedy | `none` |
| R1 delete root, R2 TF-IDF, R3 embedding, R4 LLM judge | `R1_delete_root`, `R2_tfidf`, `R3_embed`, `R4_judge` |
| H (Heartness withdrawal) | `H` |
| H without experience-mediated edges / dependency edges / deployment propagation | `H_noEME`, `H_noDeps`, `H_local` |
| Closure-bounded revalidation with judge / embedding screen | `HS_judge`, `HS_embed` |
| T rollback before the fault, A reset | `T_since_fault`, `A_all_learned` |
| Oracle-informed bound H_faulty, H_EME-fail | `H_faulty_root`, `H_EMEfail` |
| Experiment codes E-L … E-W | Table in 5.3 |

### 5.3 Experiments, data, code and where each result appears

| Paper experiment | RQ / section | Raw data | Produced by | Processed output | Appears in |
|---|---|---|---|---|---|
| **E-L** live containment | RQ1, Sec. 5.3.1 | `live-fir*/<model>/<F1|F2|F3|clean>/seed-<n>/` | `experiments/live/run.py` (evolution, remedies R1–R4 and H variants, held-out behaviour), `supplement.py` (HS_judge, HS_embed), `process.py` (scoring, statistics, post-hoc variants T, A, H_faulty, H_EME-fail) | `results/processed/live/live-fir*/live_summary.json`, `live_runs.csv` | Tables 6–9, Figs. 4–5, RQ1 answer box |
| **E-Q** lineage queries with exact truth | RQ1, Sec. 5.3.2 | `campaign-v3-final/E01_traceability`, `E03_paraphrase`, `E10_robustness`, `E14_linter` | `experiments/run.py`, `experiments/process.py` | `summary.json` (`rq1`, `paraphrase`, `robustness`, `linter`), `trace_metrics.csv`, `statistical_tests.csv`, `exact_origins.csv` | Sec. 5.3.2 text |
| **E-K** capture completeness | RQ1, Sec. 5.3.3 | `E02_capture` | same | `summary.json` (`capture`) | Fig. 6 |
| **E-G** guard challenges | RQ2, Sec. 5.4.1 | `E04_ablations` | same | `summary.json` (`ablations`, `property_ablations`) | RQ2 text and answer box |
| **E-M** model checking and witness replay | RQ2, Sec. 5.4.1 | `E05_model_checking`, `E06_counterexamples` | `checker.py` via `experiments/run.py` | `summary.json` (`checking`, `counterexamples`), `checking.csv` | RQ2 text and answer box |
| **E-C** model–code correspondence | RQ2, Sec. 5.4.1 | `E15_correspondence` | `experiments/correspondence.py` | `summary.json` (`correspondence`) | RQ2 text |
| **E-S** exhaustive vs. sampled search | RQ2, Sec. 5.4.2 | `E11_search` | `experiments/run.py` (`search_fault`) | `summary.json` (`search`) | Sec. 5.4.2 |
| **E-W** withdrawal, rollback and redeploy across deployments | RQ2, Sec. 5.4.3 | `E07_remediation`, `E16_recovery` | `experiments/run.py` | `summary.json` (`remediation`) | Table 10 |
| Mutation and coverage | RQ2, Sec. 5.1 | – | `scripts/mutation.py`, `scripts/check_coverage.py` | `results/validation/mutation*.json`, `coverage.json`, `tests.json` | Sec. 5.1, RQ2 |
| **E-O** live overhead | RQ3, Sec. 5.5 | timings inside every live `record.json` (`timing`, engine seconds) | `experiments/live/process.py` | `live_summary.json` | RQ3 text and answer box |
| **E-T** controller scaling | RQ3, Sec. 5.5 | `E08_graph_scale`, `E08_state_scale`, `E13_runtime_cost` | `experiments/run.py`, `experiments/runtime_cost.py` | `summary.json` (`scale`, `runtime_cost`), `state_scale.csv`, `runtime_cost.csv` | RQ3 text |
| **E-R** conformance monitoring | RQ3, Sec. 5.5 | `E09_conformance`; S3 replay | `monitor.py` via `experiments/run.py`; `experiments/realistic.py` | `summary.json` (`conformance`), `realistic.json` | RQ3 text |

`experiments/EXPERIMENT_INDEX.md` lists the record count of every synthetic experiment.

### 5.4 Tracing a single number in the paper

Every number in the paper is a LaTeX macro generated by `scripts/paper_macros.py`. `results/processed/paper_macro_index.json` gives each macro's value and the file it was computed from:

```bash
python3 -c "import json; d=json.load(open('results/processed/paper_macro_index.json')); \
k='LivePropagatedAll'; print(d['macros'][k], '<-', d['sources'][k])"
# 52 <- results/processed/live/live-fir*/live_summary.json
```

Macros are prefixed by slice: `LiveE…` ExpeL-style, `LiveC…` curation, `LiveL…` late faults. Unprefixed macros come from the synthetic campaign (`summary.json`) or from `results/validation/`. The table bodies of Tables 6–9 are generated too (`\LiveEModelRows`, `\LiveCModelRows`, …).

## 6. The live raw data (S1)

```
results/raw/hpc/fir/<run-id>/
├── setup/         model digests (model_digests.json), dataset hashes, GPU and Ollama setup logs
├── collected/     run manifest, job table, completeness, per-job inference device
└── live/
    ├── <model>/[humaneval_expel/]{clean,F1,F2,F3}/seed-<n>/   (the ExpeL-style run has the extra level)
    │     record.json      full run: config, every revision with its sources/dependencies/experiences,
    │                      history events, roots, deployments, per-remedy suspension sets, similarity and
    │                      judge scores, timings, held-out behaviour (pass@1, fault signature) per remedy
    │     oracle.json      labels of both judge models for every live artifact
    │     supplement.json  revalidation variants HS_judge and HS_embed and their held-out behaviour
    ├── llm_cache/     every model response, keyed by a digest of model, prompt and options
    └── cells/         per-cell job outputs
```

| Slice | Run ID | Policy | Link |
|---|---|---|---|
| Main, ExpeL-style | `am-20261107-060101` | `expel` | `results/raw/live-fir` |
| Main, curation | `am-20261107-080855` | `curate` | `results/raw/live-fir-curate` |
| Late faults | `am-20261107-192325` | `curate`, fault at task 15 | `results/raw/live-fir-late` |

Inspect one run without any model server:

```python
import json
r = json.load(open("results/raw/live-fir-curate/qwen2.5-coder_7b/F1/seed-0/record.json"))
print(r["roots"])                                   # revisions motivated by the corrupted feedback
print(sorted(r["remedies"]["H"]["suspended"]))      # what Heartness withdrew
print(sorted(r["remedies"]["R1_delete_root"]["suspended"]))
```

Because every model response is cached, rerunning a cell with the cache in place replays the run exactly without a model server (`experiments/live/llm.py`).

## 7. Re-running the live study

The live study ran on one Slurm cluster of the Digital Research Alliance of Canada, one job per cell on a 20 GB slice of an NVIDIA H100, with Ollama v0.32.14, temperature 0 and fixed per-request seeds. `hpc/README.md` and `hpc/multi/README.md` describe the pipeline (`setup` → `gen` → `oracle` → `collect`). The configurations of the three reported slices are `hpc/config/experiments.fir.json`, `experiments.fir-curate.json` and `experiments.fir-late.json`. Model tags and digests are pinned in `setup/model_digests.json` of each run. Adapting the pipeline to another cluster requires editing `hpc/config/cluster.env` and `hpc/multi/clusters.tsv`. Generated solutions are executed in a temporary directory with a timeout but without network isolation, so run cells only on machines you do not care about.

## 8. Deviations and disclosures

- **Silent CPU fallback.** On a fresh GPU slice, Ollama occasionally fell back to CPU without reporting it. One generation cell of the curation slice was affected and re-run on GPU. Two judge (oracle) cells of the curation slice finished on CPU at temperature 0 and were kept. `results/raw/hpc/fir/am-20261107-080855/collected/pipeline/inference_devices.tsv` lists the device of every model server. The pipeline now restarts the server until it reports a CUDA device.
- **Thresholds.** R2/R3 thresholds were frozen from the local pilot before any reported run. Only two pilot runs had propagated contamination, so the paper also reports the full F1-versus-threshold curves and an oracle-tuned upper bound.
- **Late-fault slice.** It was added after analysing the main slices. Its three generators were chosen among those with the highest adoption in the main curation slice.
- **Content oracle.** Contamination labels come from two LLM judges, not from human annotation. Disagreements are treated as clean in the main analysis and as contaminated in a sensitivity analysis.
- **Post-hoc variants.** T, A, H_faulty and H_EME-fail are computed from the recorded final state and are reported descriptively.
- **No mid-evolution withdrawal.** All remedies are applied after the last evolution task. Enforcement after withdrawal is shown by unit tests, scenarios and bounded checks (Table 10), not by live evolution.
- **Superseded files.** `supplement_v1.json` files in some run directories are an earlier version of the supplement and are not read by the analysis.
- **Recorded metadata.** In the copies of `environment.json` and the source snapshot of the synthetic campaign, the manuscript directory recorded at the time is renamed to `docs/paper/`. No measured value is affected.

## 9. Not included

- **Literature-synthesis records.** The query strings, screening decisions and coding sheet of the study collection (Sec. 3.1) are not part of this version of the package.
- Smoke runs on other clusters (used only to find deployment faults, never reported as findings), superseded synthetic campaigns, HPC job logs and the earlier local pilot with `llama3.1:8b`.
- The HumanEval+ dataset and the model weights. `make check` does not need them. A live rerun downloads them at the pinned EvalPlus revision and model tags.
