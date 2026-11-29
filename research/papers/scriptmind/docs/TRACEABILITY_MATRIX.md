# Implementation traceability

P=ORIGINAL_PAPER, C=ORIGINAL_CODE, R=REPRODUCTION, A=ADAPTER; provenance lớp EXPLICIT/INFERRED/
UNDISCLOSED/EXTENSION theo researchpolicy. EXPLICIT nói nguồn công bố, không nói experimental replication.

| ID | Source / page | Provenance | Behavior / acceptance | Implementation / verification | Status |
| --- | --- | --- | --- | --- | --- |
| SM01 |§3.1, Table 8 pp.14,23 |EXPLICIT/P;R prompt |Context/S→label, next, rationale;non_scamlabel only |schemas.py, inference.py, prompts/csit.md;parser/mocktests |Implemented, not benchmarked |
| SM02 |README pinned, Table 7 pp.22–23 |EXPLICIT/C;A |Preserve nativefields;map aliases separately, benignGT rationale allowed |datasets.py, normalization.py;native/GTtests |Implemented;full archiveunverified |
| SM03 |§3.2/Table 1/B pp.13–15,21–23 |EXPLICIT/P;UNDISCLOSED splits |Load splits;aggregatecounts, duplicates, case overlap;missing IDs reported |datasets.py/assets.py;fixture/downloadertests, manifest |Partially implemented;full CSIDblocked |
| SM04 |B.3/E.5 pp.22,29–31 |EXPLICIT/P;R schema |One intent/selected scammer row;unique case/position, known catalog |AnnotatedUtterance, behavior_sequences, taxonomyconfig;sequence tests |Implemented representation;SBS datablocked |
| SM05 |C Eq1 pp.24–25 |EXPLICIT/P;UNDISCLOSED estimator |SR uses suppliedprediction error SD, not guessedvariance |statistics.standardized_residual;hand example |Partially reproduced;exactanalysisblocked |
| SM06 |C pp.24–25 |INFERRED/R |Separate independence expected/residual method tag |independence_transition_report;transition test |Implemented assumption, not paper exact |
| SM07 |C/G pp.24,33 |EXPLICIT/P;Rstandard |PairedKappa/Pearson, rejectundefined |statistics.py;handcomputabletests |Implemented, not original datasets |
| SM08 |§4/Table 2 p.16 |EXPLICIT/P;UNDISCLOSED FP denominator |ID alignment, invalid coverage, both denominators |evaluation.classification_report;imbalanced/missingtest |Implemented, not benchmarked |
| SM09 |G Tables14–15 pp.33–34;judgecode |EXPLICIT/P, C;R |Scalarjudge0–1, human1–7, mockseparate |ProviderJudge, HumanRating, parse_judge_score;mock/rejectiontests |Implemented interface/mock;real validation not run |
| SM10 |§3.3 p.15, trainer/README |EXPLICIT/P, C;UNDISCLOSED actual settings |Record knownhyperparams, null missing;no implicit training |training.py/config;dry-runvalidationtest |Partially reproduced;executionblocked |
| SM11 |E/H pp.26–38 |EXPLICIT/P;Rschemas |Cohorts98=90+8, threegroups,5stages, Likert1–7 |CognitiveProtocol/Experiment;config/stagetests |Implemented representation;data unavailable |
| SM12 |H Tables19–23 pp.36–38 |EXPLICIT/P;Rstandard stats |t/ANOVA, completebalanced uncorrected RM;marknoGG |statistics.py, cognitive.py;hand-test statistics |Partially reproduced;authoranalysisnotrun |
| SM13 |Tables2/3/14/16/18–23, Figs3/9–11 |EXPLICIT/P |Allmodelresults archived, not local performance |results/reported, REPORTED_RESULTS.md;PDFvisualcheck |Documented only |
| SM14 |A/F pp.20,32 |EXPLICIT/P;EXTENSION UI |Consent/transcript/alerts/retrospective concepts only |UI_UX_RESEARCH.md, ETHICS_AND_PRIVACY.md |Documented only;no recording |
| SM15 |Sharedcontractpolicy;taskinstruction |EXTENSION/A |Sharedprovider/no paperimports;dropcontinuation at defensiveboundary |inference.defensive_export;shared boundary/mocktests |Implemented adapter;not product integrated |
| SM16 |Officialrepo/Drive/Law&Order |EXPLICIT/C;R |Versionedsource, checksums, license/loginblockers, read-only raw |assets_manifest, repository_manifest, assets.py;hash/login/path tests |Partially available;access rights blocked |

“Implemented” chỉ code chạy với verifiedstructuraltests, không original performance. Trạng thái
toàn module: IMPLEMENTED_NOT_BENCHMARKED, resources/training/cognitiveexperimentsblocked.
Exact verification instructions ở [reproducibility](REPRODUCIBILITY.md), gaps ở [limits](LIMITATIONS.md).
