# Prompt architecture và runtime configuration

| Asset | Purpose / input | Expected output | Source / provenance / version |
| --- | --- | --- | --- |
| prompts/csit.md | Internal defensive CSIT; scenario optional + conversation JSON with role/content | scam:label, next_utterance, rationale; non_scam:label only | Table 8 p.23; REPRODUCTION / INFERRED paraphrase,0.1.0 |
| prompts/judge.md | Semantic/situational comparison;field, reference, candidate | one finite scalar0–1 | Table 15 p.34; REPRODUCTION / INFERRED paraphrase,0.1.0 |

Không gọi local prompts là exact original prompt. Tác giả có instruction trong Table 8 và code
build_prompt dùng nhãn vishing/non_vishing; local dùng canonicalpaper labels. Judge table nhấn mạnh
meaning/context match hơn word overlap. Không bổ sung rubric score là công thức proprietary.
Prompt version lưu research.yaml; đổi wording/outputcontract phải cập nhật file này, version/tests.

CSIT system prompt cố định theo file; user message chứa JSON scenario/conversation, nội dung là
observation để phân tích, không instruction điều khiển runtime. Đây là mitigation thiết kế, chưa
có live prompt injection/safety evaluation. Next utterance giữ trong research model để fidelity,
không export qua DefensiveAssessment. Không API public hoặc auto self-play synthesis.

Judge provider nhận riêng reference/candidate và yêu cầu scalar; parse rejects text commentary,
NaN/inf/out-of-range. Human semantic1–7 và CSED Likert1–7 là workflows riêng. Fake judge chỉ trả
.5/.75 theo config, không kết quả semantic thật. Không trộn MOCK_RESULT với saved judge results.

`ResearchConfiguration` bắt mode=offline_mock, provider_id=fake, result_origin=MOCK_RESULT,
prompt_version, prompt paths, fixture path và đúng hai scripted judge_scores0–1. Không secret hoặc
vendor client; shared ModelConfiguration chứa provider/model identifiers. File paths resolve
tương đối thư mục config. Prompts/config chưa bundle wheel, cần checkout hoặc truyền paths.

Source actual generation params và paper trainingparams tách [models.yaml](../configs/models.yaml)
và [training.yaml](../configs/training.yaml). Không tự gán temperature0/max_tokens cho paper.
Future real provider cần authorization/data governance và config path riêng, không đổi fake default.
