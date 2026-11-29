# Implementation status, traceability và reproducibility audit

Status ngày2026-11-28: **OFFLINE_IMPLEMENTED; ORIGINAL_EXPERIMENTS_BLOCKED**.
Implemented = có executable code; Tested = đã chạy focused synthetic verification; Experiment-ready
= đã có inputs/settings/rights đúng cho một run; Executed = run thực tế đã diễn ra; Reproduced =
đã đối chiếu scientific results với protocol và uncertainty. Các trạng thái không thay thế nhau.
Package có thể chạy offline ngay; original Exp1/Exp2 **không** experiment-ready với tài nguyên hiện có.

P1=arXiv2604.23973v1, P2=LoveFraud02v1. RequirementIDs ở [methodology](methodology.md).
Source paths implementation dưới `src/scam_alignment_reproduction/`.

| Component / Req | Paper specification | Artifact availability | Implementation status | Verification status | Remaining gap |
| --- | --- | --- | --- | --- | --- |
| Rawdataset MLA-19 EXPLICIT | P1IV.A p3; P2v1 | 83 TXT/CC BY4 | Acquired immutablebytes; acquisition script+manifest | Executed83SHA256checks | Privacy/third-party reuse review for future distribution |
| Processeddataset MLA-06 EXPLICIT | P1IV.A p3,47×80 | Originalprocessedfiles unavailable | Pipeline implemented, cohort not fabricated | Synthetic40roundintegration | Original47IDs/transformations absent |
| Financialannotations MLA-06/16 | ManualfirstrequestP1IV.A p3 | Originalboundaries missing | Schema/template/validator implemented | Stalehash/requestspeaker/boundary tests | Manualreview83 cases; original cohort equivalence unknown |
| Preprocess MLA-01/09 | A/BIII p2; merge/filterIV.A p3 | RawTXT available | Reader/encoding/map/merge/cut/edgepolicy/final40 | Native syntheticreader, leak/orphan/order tests | Rawaliasmap percase/manualformat review; original anchoring unknown |
| Lexical MLA-02 EXPLICIT | III.b p2 uniquecontentJaccard | Formula available | Implemented independently | Handcomputed1/3, lowercase/dedup/empty | Originalstoplist/tokenizer absent |
| Syntactic MLA-03 EXPLICIT | III.c p2 dependency label sets | Formula available | Implemented independently | Labelset1/3withrepeatedroot | Parser/tagset missing |
| Semantic MLA-04 EXPLICIT | III.d p2 L2cosine | Formula available | Implemented independently | Positive/negative/orthogonal/zero/huge/nonfinite/dim tests | Originalencoder/revision/pooling absent |
| Situation MLA-05 EXPLICIT | III.e p2 separateEMA | Formula available | Streaming/batch/reset/atomicstates | ExactEMA .8, isolation/alpha edges/firstcos invariance | Formalism vs early-score narrative unresolved |
| Sentenceencoder MLA-07/08 | Pretrained only III.d p2 | Name/checkpoint UNDISCLOSED | Protocol/suppliedfeatures/localST adapter | Suppliedbackend tested; localpretrained inference notrun | Need reviewedlocal model/revision/truncation settings |
| Dependencyparser MLA-07/08 | Relations only III.c p2 | Model/tagset UNDISCLOSED | Protocol/suppliedfeatures/localspaCyadapter | Suppliedlabels tested; spaCy inference notrun | Need reviewedlocalparser/revision |
| Alpha MLA-07/08 | α∈[0,1] III.e p2 | Actualvalue UNDISCLOSED | Mandatory runtimeconfig; demo .4 EXTENSION | Range/edge/state tests | Noexactoriginalvalue |
| Cross-levelpatterns MLA-11/12 | III p2/Fig1 p3; IV.A p4 | Qualitativepattern only | TrailingOLS EXTENSION | Controlleddecliningfixture, insufficientcontext tests | Thresholdvalidation/benignspecificity missing |
| Hints MLA-10/12 | FiveconditionsIV.B p5/Fig2 | Screenshot available, noUIcode/templates | Deterministicstructuredhints EXTENSION | 0–4gating/hiddenlevelisolation/recentprefix tests | Notexactoriginal hints |
| Exp1 MLA-13/14 | Means95CI/Spearman/WilcoxonIV.A p4 | Rawavailable, annotations/settings missing | Executablecohortpipeline/CSV/JSON/plot | Synthetic1case40roundrun/export only | Originalrun notexecuted; no successful reproduction |
| Exp2 MLA-15/17 | 30 people/20 cases/20 roundsIV.B p4–6 | Stimuli/forms/rawrecords missing | Schemas/evaluator/assignmenthelper | Syntheticrecordstatistics only | No actualhuman study/consent/UI; originalreproductionblocked |
| Ablation MLA-10/15 | Hint2/3vs4TableI p5 | Reportedtable available | Gatedoutputs/pairedconditioncomparisons | Fixturetests | Humanraw data unavailable |
| Humanconfidence MLA-15/17 | Scale1–10/Fig4 p5–6 | Rawratings absent | Observedonlytrajectory/CI/Friedman/Wilcoxon | Syntheticcompletepairs/missingratings tests | Originalaggregation/early stop/correction unknown |
| Reportedresults EXPLICIT | TableI/Fig3/Fig4 p4–6 | PDF/sourceavailable | Archived paper_reported JSON/docs | Manuallychecked fullPDF+sourceTable | No independentlygenerated scientific results |
| Contextintegration MLA-18 EXTENSION | Notoriginalexperiment | Sharedcontracts available | Adapter/FULL/PARTIAL/NONE output | Prefix/no-context/evidence/JSONroundtrip | Productintegration/promotion deliberatelynotdone |

## Kiểm tra thực sự đã chạy

- Acquisition command:83 files,5,556,226 bytes,83hash matches; 78UTF8-sig/5cp1252 candidates qua
  strictdecode structural inspection. Không full NLP processing hoặc remeasure637.67 messages.
- `pytest research/papers/making_sense_of_scams/tests -q` với statistics/plots extras: **22passed**.
  Bao gồm numericalmath/validation/preprocessing/prefix/hints/integration và temporary synthetic plot.
- Ruff check/format, strictmypy(src/scripts/tests), CLI demo/schemaexport và foundation validation
  được lưu kết quả cuối trong [verification.json](../results/verification.json).

Không chạy original 47caseanalysis, pretrained model inference, LLM/API, fine-tuning, full research benchmark,
human study hoặc simulatedparticipants. Không tạo reproduction performance claim. `results/original/`
chỉ paper-reported; `results/reproduction/` ignored cho actual future runs; fixture outputs ở root artifacts.

## Trước khi bắt đầu real evaluation

1. Xin original code/settings/47 caseIDs/manualboundaries và studyresources nếu có; cập nhật bounded
   discovery thay vì assume missingforever. Pinrights/revisions/source hashes.
2. Review native speaker labels/encoding, annotate first financial request bằng humanprocedure,
   audit dualreview/agreement nếu thiết kế thêm; không gọi newannotations là authorannotations.
3. Chốt alpha/tokenizer/stoplist/parser/encoder/pooling/truncation/edgepolicy/CI cho một explicit
   approximateprofile; giữ exactoriginalprofile blocked nếu chưa đủ.
4. Chạy Exp1 có runmanifest, compare trajectories/rhos/CI bằng predefinedcriteria, không tune để épfigure.
5. Với Exp2, cần legitimate matchedbenignstimuli, ethics/consent/participantprotocol, counterbalance,
   preregisteredaggregation/power/multiplicity/early stophandling. Confidence không correctness.
6. Đánh giá Vietnamese/Full/Partial/falsepositive và over-reliance riêng trước promotionADR.
