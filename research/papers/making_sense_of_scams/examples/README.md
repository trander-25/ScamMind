# Synthetic fixtures và input formats

`synthetic.json`:5 rounds neutralprojecttext, dependency labels fixed, 2Dcos/sinvectors do dự án tạo.
Không LoveFraud02, pretrained encoder hoặc scientificclassification. Metadata ghi generator/version.

Exp1 input manifest JSON array (paths theo workingdirectory), không commit bản có raw data:

```json
[
  {
    "path": "data/raw/multi_level_alignment/lovefraud02/v1/files/<original-name>.txt",
    "conversation_id": "reviewed-pseudonymous-id",
    "speaker_map": {"<reviewed-native-label-A>": "A", "<reviewed-native-label-B>": "B"},
    "encoding": "utf-8-sig",
    "annotation": {
      "conversation_id": "reviewed-pseudonymous-id",
      "source_sha256": "<actual-64-character-SHA256>",
      "annotator_id": "reviewer-pseudonym",
      "status": "verified_financial_request",
      "request_message_id": "line-<original-physical-speaker-label-line>",
      "requesting_speaker": "B"
    }
  }
]
```

Template trên là format guide, chưa hợp lệ để chạy cho đến khi thay placeholders và manualreview.
Default strictpolicy từ chối unpairedtrailingA; chọn configboundarypolicy explicitly để bỏ orphan
và dùng40completeearlierrounds, không đưa financial requestB vào score. Metadata/status không
thay manual judgment first financial request. Annotatornotes không ghi PII.

Feature store: `{ "parser_id": "<id/revision>", "encoder_id": "<id/revision>", "features":
{ "<SHA256 of exact merged text>": { "dependency_labels": ["ROOT","nsubj"], "embedding": [1,0] } } }`.
Example labels/vector chỉ minh họa; actualfeatures cần đúng mergedtext/provenance. Hashtext là
binding, không anonymization đủ mạnh cho việc publicfeature store. Giữ privateignored.

Study records JSON array theo StudyTrial.schema.json. Final decision có thể sớm; ratings1..finalround
required, không dùng repeatlastvalue đến20. Không tạo fake humanreport; synthetic tests chỉ xác minh
statistical utilities. balanced_assignments helper là EXTENSION future protocol, không original schedule.
