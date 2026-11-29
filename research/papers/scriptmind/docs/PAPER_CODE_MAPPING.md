# Paper ↔ source ↔ actual assets

| Component | ORIGINAL_PAPER | ORIGINAL_CODE | Actual local assets | Kết luận / local |
| --- | --- | --- | --- | --- |
| Labels |scam/non_scam Table 8 |vishing/non_vishing prompts/README |FullCSID missing |Adapter explicit aliases;raw preserved |
| Native records |Partialcontext +3targets B.4 |README keyed records/output object;loaderDataFrame |RelatedFII/FSC/detection use othertargets |Separate native/related/canonical schemas;full native unverified |
| Train/dev/test |CSID balanced22712 |task_SA paths;no split generation |CSID Drive sign-in |No verifiedcounts, balance per split, case leakage |
| SBS |Selectedaligned1utterance/intent |No SBS preprocessing |FII list not alignment |Representation + validation only;original analysis blocked |
| Model inference |CSITTable8 |CommercialSDKscripts |No weights |Independent provider adapter;fake only |
| Fine-tuning |QLoRA,5epochs, PagedAdamW, attention+FF |q/k/v/o targets;README3epochs/adamw_torch |Actualsettings missing |Paperreferenceconfig;training dry-run blocked |
| ACC/F1/FP/FN |Table 2 |No complete metriccode |No scored original test outputs |Standardlocaldefinitions, both FP/FN denominators |
| Semantic quality |Table 15, judge/humanG |gpt4o-mini scalar judge |No human rating vectors |Judge interface/mock + Pearson;not originalvalidation |
| SR |Eq1 witherrorSD |No BSAcode |No original SBS/E variance |ExplicitSD function + separate independence assumption |
| CSED |E/H design andstatistics |No CSEDanalysiscode |No participantdata |Typedprotocol/measurements +standard stat helpers;tablesarchiveonly |
| UI |A conceptdesign |No mobile app |Figures only |Documentation/defensivecontract;no recording |

Mọi raw data giữ nguyên ở ignored storage; normalization tạo object mới. Không “sửa” source
snapshot để giống paper. Để exact reproduction cần authors giải thích discrepancies và cung cấp
authorized resources. Traceability hiện tại ở [matrix](TRACEABILITY_MATRIX.md).
