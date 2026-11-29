# Implementation report — 2026-11-28

Hoàn thành phạm vi offline của yêu cầu Multi-Level Alignment. Original experimental reproduction
chưa được thực hiện và còn blocked bởi artifacts/settings chưa có. Không mở phase khác.

## Resources và knowledge preservation

- Đọc supplied arXiv v1 đủ6pages, xem6renderedpages/4figures/TableI và đọc official LaTeX source.
  Authorlab PDF byte-identical suppliedPDF; Crossref xác nhận COMPSAC2026/July/pages1207–1212.
- [Manifest](../resources/manifest.json) index28resources, phân loại official/related/unverified/
  unavailable và lưu searchlog, license, accessdate, version, evidence, limitations.
- LoveFraud02 v1:83TXT/5,556,226bytes, toàn bộ83SHA256 khớp publisher. Raw names/bytes,
  metadata/license/URLs/acquisitiontimestamp preserved.83files nằm rootignoreddata/raw;
  acquisition script có thể chạy lại mà không overwrite divergent raw.
- Officialsource archive631872bytes chứa manuscript/BibTeX/4PNGs; không code/annotations/results.
 17citedreference metadata archived. Relateddatasets index-only hoặc đã có local ở module khác;
  không download duplicate. DirectIEEE/Scholar access limits được ghi riêng.
- Research docs bao phủ từng section, formulas/IAM, schemas, resources, experiments/stats,
  originalresults/ablations, limitations, decisions và proposedScamMind/Vietnamese integration.
  SupplementalMarkdown có sai significance/percentage interpretation đã được chỉ rõ.

## Architecture và implementation

Independent workspace member `scammind-research-alignment`, core dùng shared contracts/Pydantic/
PyYAML/stdlib. Ingestion→manualannotationcut→merge/A-Brounds→fouralignmenttrajectories→trailing
summaries/patterns→condition-gateddescriptivehints. Separate speaker EMA có streaming/batch/reset/
isolation. Shared Conversation adapter yêu cầu rolemap rõ; không duplicateLLMProvider hoặc gọi API.

14JSONSchemas/Pydanticmodels gồm bilateraldata, scores/state/hints, AnalysisResult, annotations,
configuration, datasetmetadata, experimentreport và StudyTrial. Evidence giữ sourceIDs/order,
observationSHA bind exact analyzedcontent; altered prefix/hint body bị reject. NONEcontext trả
alignment unavailable; PARTIALcontext nêu giới hạn history, không fabricate scores.

Exp1 runner nhận nativefilemapping+manualannotation, dùng final40completepre-requestrounds,
fourmeasures, mean95CI, percaseSpearman/two-sidedWilcoxon, JSON/CSV/PNGexport/runmanifest.
Exp2 có humanjudgment/confidenceschemas, P/R/F1/CI/Friedman/pairedWilcoxon/Holm/ablationutilities,
seededfutureassignmenthelper; không originalUI hoặc actualhumanstudy. LocalspaCy/ST adapters có
thật nhưng pretrainedruntime chưa verified; suppliedfeatures backend và math đã tested.

## Assumptions và gaps

Alpha0.4/configstoplist/regex/numericnulls/edgehandling/slopeheuristics/hinttext/Student-tCI/Holm/
confidenceaggregation là EXTENSION. Originalbackends/alpha/stoplist/thresholds/keywords/templates
UNDISCLOSED. P1 zeroEMA+cosine không giải thích earlyscore thấp; giữ formalism thay vì fitfigure.
No original47caseIDs/boundaries hoặc human20stimuli/rawjudgments/ratings/forms/schedule.
Do đó không claim exactscores, reproducedpatterns, humanbenefit, fraudprobabilities hoặc lossreduction.

## Verification thực sự

[verification.json](../results/verification.json) lưu commands/results:

- 22focusedofflinetests passed; includes synthetic40round integration/export/plot và nofutureleakage.
- 45foundationtests passed do workspace membership thay đổi; foundation offline smoke passed.
- Ruff check/format và strictmypy21sourcefiles passed; uvlock check passed.
- Demo5syntheticrounds,14schemaexports, CLIingest/annotationtemplate và CLIExp1synthetic1case40rounds
  chạy thành công. Synthetic PNG đã xem; không phải Fig3 reproduction.
- Hashaudit318protectedfiles: không thay đổi CASE/APP/SCRIPTMIND/PreScam/sharedpackages/apps/pipelines.
  Registry/rootdocs/PLANS/ADR0008/lock đồng bộ. Repo chưa có committedbaseline; dùng SHA256baseline
  để review preservation thay vì giả vờ gitdiff đủ thông tin. Không commit/push.

Không chạy pretrainedmodels, API, original47caseanalysis, actualhumanstudy, training hoặc largebenchmarks.
Paper-reported JSON tách hoàn toàn khỏi implementationverification và future localreproductionreports.

## Chạy và bước tiếp theo

Tại repositoryroot:

```powershell
uv run --locked --package scammind-research-alignment python -m scam_alignment_reproduction.cli demo
```

Các lệnh acquisition/annotation/experiment trong [README](../README.md). Trước real evaluation:
thu originalresources hoặc chốt explicitapproximateprofile; manualreview/annotation và rights;
pinencoder/parser/alpha/stoplist/edgepolicy/statistics; chạy Exp1 có provenance; thiết kế legitimate
humanstudy và matchedbenigncontrols nếu làm Exp2. Futurecapabilities có thể reuse math/state/
prefixevidence/hints/statisticalinterfaces, nhưng promotion cần evaluation/ADR riêng.
