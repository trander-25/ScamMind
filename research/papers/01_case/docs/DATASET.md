# Datasets và ground truth

| Tập/nguồn | Nguồn và quy mô công bố | Mục đích/annotation/ground truth | Availability/format/split gaps |
| --- | --- | --- | --- |
| Domain-specific examples cho Generator | §IV-C p.2; không nêu count | Ground specialist persona; không mô tả labels | Không có text examples gốc hoặc split |
| Golden dataset | §IV-E p.3, §V-D p.4; không nêu tổng size | Manually curated transcripts + structured extraction; ICL và accuracy ground truth | Không được cung cấp; không URL tải trong PDF; encoding/schema đầy đủ và split không nêu |
| Structured safety eval prompts | §V-B p.4; không nêu size | Central safety curated adversarial + handcrafted contextual; policy compliance | Prompt set/rubric/labels không công bố |
| Human Red Teaming | §V-A/B p.4; không nêu size | Expert adversarial discovery | Không có attack transcripts hoặc scoring details |
| Human quality/utility conversations | §V-C p.4, Table II p.6; không nêu count | Trained expert ratings theo guidelines | Không biết rubric, class distribution, denominator từng metric |
| Post-launch safety sample | §VI-B p.5; approximately 3,600 samples | Human/monitoring validation hai policy tiers | Không đồng nhất size này với quality hoặc IE sample |
| IE production sample | §VI-B p.5; 3,000 live conversations | Binary/MO compared to human reviewer labels | Không đủ căn cứ coi đây là tổng golden set hoặc held-out split đã công bố |
| Engagement sessions | §VI-A pp.5–6, Fig.5 | Số agent queries user trả lời/session | Không công bố exact total/window/split; chart percentages có rounding |

Ground truth phụ thuộc domain-expert training ở §V-A, không phải labels từ tự dự đoán của
Extractor. Paper không cho số raters, annotation overlap, adjudication process, agreement
statistics hoặc guideline text. Không tự khai annotation quy trình riêng như Google.

## Dữ liệu repository — hoàn toàn synthetic

`prompts/examples/extraction.json` là hai ICL examples dự án tự viết; `examples/demo_fixture.json`
là hội thoại và scripted outputs; `examples/evaluation_fixture.jsonl` là labeled format minh họa.
Không có record nào lấy từ Google dataset. Provenance `synthetic_fixture` phải được giữ khi xuất
report/artifact; không dùng fixture để ước lượng detection efficacy.

Operational label record gồm example_id, data_origin, conversation, expected_is_user_scammed,
expected_possible_scam_mo. Đây là project format, không claimed original golden format. Khi
thêm real data cần manifest/license/access/PII rules, annotation protocol, source/version/hash,
dedup/split và kiểm tra ICL/test leakage. Không tự tải bất kỳ dataset nào trong Phase 1.
