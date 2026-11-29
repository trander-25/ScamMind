# Datasets và provenance

Nguồn: §3.2/Table 1 (pp.14–15), Appendix B (pp.21–23), E/F/H (pp.26–38), official README pinned.

| Asset | Paper/source description | Availability và local verification |
| --- | --- | --- |
| Original scam conversations | 571 Korean prosecutor-impersonation cases,2015–2019;48,229 utterances | Không có full originals ở public snapshot |
| Initial scammer utterances |23,771 trước bước chọn/alignment SBS | Paper-reported; không có aligned full SBS |
| SBS | Selected scammer utterances, one utterance/intent, case chronology | Schema/validation implement; không suy total final SBS từ initial count |
| CSID |22,712 balanced instances;11,356 benign;11,356 scam derived | Full Drive archive redirect sign-in; actual train/dev/test counts UNKNOWN |
| FII English samples |conversation + intention list, optional case/time/file |3 records;case ID1/3;1 distinct case |
| FSC English samples |conversation + output string, case/time/file |8 records;8/8 case IDs;3 distinct cases |
| Scenario Detection samples |conversation + output string, source/time |3 records;0 case IDs |
| Judge human comparison |200 zero-shot +200 fine-tuned samples;two experts, ratings1–7 | No raw ratings/sample selections |
| CSED |98 recruited=90main+8preliminary;30/group;5stages | No raw participant measurement data |
| Neutral fixture |2 hand-written structural records | Project synthetic, only schema/orchestration, no detection benchmark |

English samples đã tải đúng pinned Law&Order commit và checksums trong [manifest](../assets_manifest.yaml).
Chúng là related tasks, **không phải task_SA splits**. Case ID là metadata thật nếu có;
sample key không được dùng thay case ID. Case descriptions/identifier cũng không chứng minh
complete case boundaries hoặc alignment đầy đủ.

## Annotation và split limitations

Hai expert profilers, Kappa .91 được báo cáo. SBS cần verified explicit scam intent, speaker và
ordered utterances. Các public FII record có list annotations, không đủ để xác định một-một
cho từng utterance. Code public không có full preprocessing/SBS construction hoặc case-based
split implementation; filenames `subsample` không phải bằng chứng sampling algorithm.

Reader hỗ trợ keyed-object README và list-of-records mà dataset.py upstream có thể nhận;
full format thực tế chưa kiểm chứng. Không biết train/dev/test size, balancing mỗi split,
dedup/split seed hoặc benign-source mixing thực tế. load_split read-only, không sửa raw files.
dataset_integrity báo label counts, exact-text duplicates, cross-split case overlaps và coverage.
Thiếu IDs => incomplete_or_unverifiable. Có IDs và không overlap vẫn không chứng minh hết semantic/
prefix leakage; cần biết construction/case provenance trước experimental claims.

## Storage và access

Root `data/raw/scriptmind/laworder` và upstream snapshot dưới artifacts được Git-ignore.
Project fixtures ở package data/fixtures; processed/generated private data phải ignored.
CLI download-assets có bounded HTTPS/checksum và từ chối login HTML; không bypass access controls.
Retry: xem [reproducibility](REPRODUCIBILITY.md). Không tự tạo synthetic scam corpus bù CSID.

README Law&Order nêu CC BY-NC4.0/research/noncommercial. Quyền dùng đầy đủ archive,
competition/MoMo/commercial transfer còn cần xác minh riêng; tải được không đồng nghĩa production
permission. Không upload originals lên cloud/LLM API, không đưa raw conversations vào Git/log/docs.
