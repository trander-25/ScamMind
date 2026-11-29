# Components, configuration và reuse

Mọi source path dưới `src/scam_alignment_reproduction/`. P1=primaryPDF; EXPLICIT formulas không
đồng nghĩa backend/threshold original. Không component nào tự gọi LLM/network.

| Component / file | Input→Output; dependencies | Configuration / failure / reuse / locator |
| --- | --- | --- |
| Native reader / ingestion.py | TXT+reviewedlabelmap→Conversation; stdlib/sharedadapter | encoding explicit, strict unmapped preamble/empty block, unknown third label insidebody cần manualaudit; reusable adapter EXTENSION/P2 |
| Preprocess / preprocessing.py | Conversation+manualannotation→mergedA/Brounds | source hash/identity/boundary check; final40filter; default rejectorphans, optional explicit edge drop; P1III/IV.A p2–3 |
| Lexical / alignment/lexical.py | texts+Tokenizer+stopwords→Jaccard/null | unique content sets, lowercase; empty unionnull; swap tokenizer without changing formula; P1III.b p2 |
| Syntactic / alignment/syntactic.py | texts+DependencyParser→label setJaccard/null | ROOT/punct/subtype handling defined by supplied parser, not independently invented; failedparser propagates; P1III.c p2 |
| Semantic / alignment/semantic.py | vectors→normalizedcosine/null | finite/nonempty/same dimension; zero normnull; overflow-safe; encoder injected; P1III.d p2 |
| Situation / alignment/situation_model.py | perroundvectors/ID→score+DiscourseState | mandatoryalpha; separateEMA/no state renorm; atomic updates/reset/order/isolation; P1III.e p2 |
| Backends / backends.py, interfaces.py | text→tokens/labels/vectors | regex EXTENSION, suppliedfeatures content SHA-bound, optional localspaCy/localSentenceTransformer; missingfeatures/models fail |
| Temporal / temporal.py | trajectories→recentmean/slope/ρ/patterns | trailingwindow only, nofuture smoothing; minvalidcounts; heuristic tolerances unvalidated EXTENSION |
| Pipeline / pipeline.py | Conversation+config+injectedbackends→AnalysisResult | freshstate/batch, validate roundownership/order/text/evidence; FULL/PARTIAL/NONE; errors stay at input/backend boundary |
| Hints / hints.py | AnalysisResult+exactprefix+condition→SensemakingHint | fiveconditions, configurablekeywords, last5; onlyHint4gets cross-level patterns so ablations cannot leak hiddenlevels; P1IV.B p5/EXTENSIONtext |
| Evaluation / evaluation.py | human labels/ratings→metrics/CI/pairedtests | optionalSciPy, explicitundefined/completepairs/Holmextension; nojudge/personsimulation; P1IV p4–6 |
| Experiments / experiments.py | annotatedcohort→aggregate/report/CSV/plot | optionalSciPy/Matplotlib; no realstudy automatic; runprovenance; original 47 caseIDs notinvented |
| CLI / cli.py | paths/config→offline commands | explicit composition, UTF8stdout, no implicitnetwork, rawoutputs callercontrolled ignoredpaths |

AnalysisConfig required: config_id, alpha∈[0,1], tokenizer_id/parser_id/encoder_id. Optional:
stopwords, recent_rounds(default5), low_slope_tolerance(.02), high_decline_threshold(.02),
keywords(empty), boundary_round_policy(reject). All defaults EXTENSION; recent5 is paper UI
choice but using it for threshold pattern analysis is EXTENSION. YAML safe_load→Pydantic, unknown
keys rejected. No environment/secret/model routing. `paper_reference.yaml` metadata uses null for
undisclosed settings; cannot serve as runtimeconfig. Experiment YAML files preserve protocol;
runtime parser consumes AnalysisConfig only, does not silently merge metadata defaults.

Local model adapters require existing directories, no autodownload/trust_remote_code. Config IDs
must record model/revision/pooling/truncation/tagset/stoplist and directory checksums before realrun;
raw model params are not asserted original. Supplied feature store JSON has parser_id,encoder_id,
features[SHA256(exactmergedUTF8text)]={dependency_labels:[...],embedding:[...]}. CLI checks IDs
against config; source file hash joins runrecord. A stale content hash fails, no vector guessing.

Reusable candidates: set-based similarity, stable cosine, separate-speaker state, strict evidence
round builder, prefix summaries, paired evaluation utilities. Current ownership remains paper-local;
promotion needs stable neutral contract and independent evaluation. Local NLP adapters can be swapped
by protocols without changing original mathematical operators; no paper-to-paper dependency needed.
