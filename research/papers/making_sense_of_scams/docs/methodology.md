# Methodology, technical requirements và architecture

Nguồn P1 = paper.yaml primary6pages; P2=Mendeley v1. Technical schema là repository contract
EXTENSION, paper không có published JSON Schema. Source responsibility và acceptance ở matrix.

```mermaid
flowchart LR
  RAW[Immutable native TXT] --> READ[Strict reader and speaker mapping]
  ANN[Manual request annotation] --> CUT[Cut raw prefix before request]
  READ --> CUT --> MERGE[Merge same speaker and construct A B rounds]
  MERGE --> LEX[Lexical set Jaccard]
  MERGE --> SYN[Dependency parser and label Jaccard]
  MERGE --> ENC[Local or supplied embeddings]
  ENC --> SEM[Normalized cosine]
  ENC --> EMA[Separate A B EMA states]
  LEX --> OUT[Typed trajectories and evidence IDs]
  SYN --> OUT
  SEM --> OUT
  EMA --> OUT
  OUT --> TEMP[Trailing summaries and patterns]
  TEMP --> HINT[Deterministic hints 0 to 4]
  OUT --> EXP[Experiment statistics and local exports]
```

Paper architecture: four measures, recent5 display, textual hints, offline Exp1 and human Exp2.
Repository architecture: independent package, shared Conversation adapter, pluggable tokenizer,
dependency parser and embeddings; no model/network initialization at import. No LLM generation,
product pipeline, database or agent orchestration. CLI constructs adapters explicitly. Native
schema speaker A/B has no automatic user/assistant meaning. Shared adapter requires explicit
role→speaker map; unsupported system turn fails rather than inventing speaker ownership.

| ID | Provenance; source | Behavior / acceptance |
| --- | --- | --- |
| MLA-01 | EXPLICIT P1 §III p2 | Ordered adjacent A/B round; merge consecutive same speaker; original source IDs retained |
| MLA-02 | EXPLICIT P1 §III p2 | Independent lexical unique lowercase non-stopword Jaccard; known sets match hand calculation |
| MLA-03 | EXPLICIT P1 §III p2 | Independent relation-label-set Jaccard; repeated labels count once |
| MLA-04 | EXPLICIT P1 §III p2 | L2 embeddings/cosine; positive/negative/zero-vector cases verified |
| MLA-05 | EXPLICIT P1 §III p2 | Separate zero-initialized speaker EMA; streaming=batch, reset/isolation and alpha edges verified |
| MLA-06 | EXPLICIT P1 §IV.A p3 | Manual financial boundary, final40 rounds; no later message appears in prefix evidence |
| MLA-07 | UNDISCLOSED P1 §III–IV p2–5 | Actual tokenizer/stoplist/parser/encoder/alpha unavailable; must not claim exact score reproduction |
| MLA-08 | EXTENSION links MLA-07 | Configurable regex tokenizer, stoplist, local spaCy/local sentence-transformer adapters or supplied features; configs identify choices |
| MLA-09 | EXTENSION P1 §IV.A ambiguity | Cut raw before merge, strict A/B anchoring; default reject orphan, explicit optional drop_unpaired_edges recorded in report; no silent repair |
| MLA-10 | EXPLICIT P1 §IV.B p5 | Hint0/1/2/3/4 condition gating; recent5 rounds only displayed |
| MLA-11 | UNDISCLOSED P1 Fig1–2 p3 | Original pattern thresholds/keywords/templates/UI unavailable |
| MLA-12 | EXTENSION links MLA-11 | Explicit heuristic slopes, configurable keywords, descriptive human text/evidence/limits; no risk probability |
| MLA-13 | EXPLICIT P1 §IV.A p4 | Round means95CI, percase Spearman, 2-sided Wilcoxon medianρ0; export tables/plots without fabricated outputs |
| MLA-14 | EXTENSION links MLA-13 | Student-t CI, valid-case sample counts, tie/undefined handling; original CI UNDISCLOSED |
| MLA-15 | EXPLICIT P1 §IV.B p4–6 | Human judgments P/R/F1, perround confidence1–10, fiveconditions, participant-level Friedman/pairedWilcoxon |
| MLA-16 | UNDISCLOSED P1 §IV.B p4–6 | Exact stimuli/non-scam provenance/human raw data/counterbalance schedule/confidence aggregation absent |
| MLA-17 | EXTENSION links MLA-16 | Typed study records, complete-pair validation, explicit aggregation/early-stop policy, future randomized balanced assignment helper |
| MLA-18 | EXTENSION ScamMind | FULL/PARTIAL/NONE context, missing info/evidence/model IDs; NONE returns no fabricated trajectories |
| MLA-19 | EXPLICIT P2 version1 | Preserve83nativeTXT/license/hash; derived files separate, no text committed/logged |

Boundary failures: native reader rejects unmapped preamble/empty blocks; labels inside bodies require
manual mapping/profile review and are not automatically classified. Preprocess rejects missing/stale annotation or boundary
speaker mismatch. Parser/encoder exceptions propagate with component boundary; no fallback fake.
Numeric errors occur before EMA mutation. Batch analysis creates fresh state for each conversation.
Analysis binds the exact observation content using observation_sha256; hint content changes fail.
Missing context is valid result; corrupted data is an error. Statistical insufficiency returns null
with reason, never a fabricated significant p. Exports contain IDs/metrics, not raw conversation.

Dependency graph: package→scammind-contracts/Pydantic/PyYAML/stdlib. Optional statistics→SciPy,
plots→Matplotlib, models→spaCy/sentence-transformers (installed manually only). No imports from
CASE/SCRIPTMIND/PreScam; shared providers unchanged. Dependency injection functions as future
replacement boundary, not a claim that original unpublished backends were recreated.
