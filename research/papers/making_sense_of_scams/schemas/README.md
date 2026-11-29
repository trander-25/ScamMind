# Data contracts — EXTENSION schema, không original author schema

Pydantic [schemas.py](../src/scam_alignment_reproduction/schemas.py) là source of truth.
14JSON Schemas được xuất bằng `python -m scam_alignment_reproduction.cli schemas`. Required fields
được liệt kê ở từng JSON `required`; unknownkeys rejected/frozen, numericnonfinite rejected.
Cross-field validators chạy trong Pydantic; JSON Schema không diễn tả đầy đủ các semanticconstraints.

| Model | Fields quan trọng / constraints |
| --- | --- |
| Message | message_id unique theo Conversation, speaker A/B, nonblanktext, timestamp_raw/awaretimestamp_parsed optional, source_ids optional |
| Conversation | conversation_id, orderedmessages, source_sha256 optional64hex, context FULL/PARTIAL/NONE; NONE không có messages |
| DialogueRound | conversation_id, contiguous round_index1+, a.speakerA,b.speakerB và distinctIDs |
| AlignmentScore | round_index, value nullable[-1,1], evidence_ids, undefined_reason bắt buộc khi value=null |
| AlignmentTrajectory | level lexical/syntactic/semantic/situation, contiguous scores1..N; Jaccard nonnegative |
| DiscourseState | conversation_id, round_index0+, alpha[0,1], separatefinitevectors a/b; update function enforce consistentdimensions |
| AlignmentPattern | stable_surface_declining_meaning, start/endrounds, evidence, EXTENSION/unvalidatedlimitation |
| SensemakingHint | condition0..4, visiblelevels/recent_scores/summaries/patterns/keywordmatches/evidence/text/context/limits/provenance |
| AnalysisConfig | IDs/mandatoryalpha, configurable resources/window/tolerances/keywords/boundarypolicy; extra keys rejected |
| AnalysisResult | ID/observation_sha256/context/analyzedrounds, exactly4orderedtrajectories matchingN, recent_summaries, patterns, evidence, missinginfo, config, limits, resourceprovenance |
| FinancialRequestAnnotation | ID/source SHA/annotator/status; verified requires rawrequestID+speaker; nonverified cannot supplyboundary |
| DatasetMetadata | dataset/version/source/license/hashes/filecount/transformations/provenance |
| StudyTrial | participant/dialogueIDs, condition0..4, strictbooltruth/judgment, finalround1..20, exactlyoneconfidence1..10per exposedround |
| ExperimentResult | run/resultkind/experiment/time/source/data/config/model/env/metrics/limits; paper_reported kind deliberately excluded |

Message không dùng shared user/assistant roles để biểu diễn bilateral A/B. `from_shared` yêu cầu
explicit rolemap, preserve messageIDs/content/timestamps; systemrole unmapped fail. Raw timestamp
nếu không có timezone không tự gán UTC; parse_timestamp utility cần format/timezone tường minh.
Native TXT label-block profile không có per-message timestamp chuẩn hóa để parse; giá trị thiếu
giữ null, không infer time từ ordinal. No riskprobability, intentlabel hoặc financialoutcome fields.
Evidence dùng originalmessageIDs, không copy rawtext vào AnalysisResult/ExperimentResult.
