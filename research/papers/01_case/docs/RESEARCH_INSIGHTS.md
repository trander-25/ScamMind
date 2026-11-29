# Research insights và hypotheses mở rộng

Các observations dưới đây dựa vào paper, không là experiment mới của repository. Extensions
là đề xuất, không kết quả đã đo.

| Insight / nguồn hỗ trợ | Ý nghĩa kỹ thuật / tái sử dụng | Điều kiện và rủi ro | Ý tưởng mở rộng |
| --- | --- | --- | --- |
| Narrative bổ sung on-platform signals (§I/§VII-A) | Thu MO giúp giải thích authenticated payments vẫn bị thao túng; interview/extraction có vai trò khác classifier transaction | User report có bias, thiếu/chưa chắc đúng; không mặc định narrative là ground truth | Compare thêm narrative trên held-out tasks, có invalid/uncertain policy |
| Ask thay vì answer (§IV-C) | Goal-oriented elicitation, success criteria/prompt cần hướng thông tin còn thiếu | Có thể leading questions, distress hoặc hỏi quá mức; case báo cáo sau incident khác phòng ngừa trước payment | Active clarification cho Partial/No Context, đo burden và non-leading behavior |
| Parallel input safety + deterministic dispatch (Fig.2) | Safety không phụ thuộc generated candidate; logic branch test độc lập | Input-safe không đảm bảo output-safe; classifier lỗi/latency ảnh hưởng path | Evaluate thêm output safety như EXTENSION, không gọi đó là paper layer gốc |
| Tách real-time/batch (§IV-A, §VII-A) | Interview responsive, extraction dễ reprocess theo schema/prompt version | Batch tạo delay, memory demo không đại diện reliability Google | Durable store/replay có version nếu có nhu cầu thật, chưa cần distributed infra |
| Schema-guided ICL (§IV-E) | Extraction boundary rõ giúp replace provider, validate output và giữ evidence pipeline | Golden examples/test overlap không biết; partial taxonomy hạn chế transfer | Version schema/adapter và kiểm leakage; nghiên cứu abstention riêng |
| Human/auto hybrid (§V-E, Fig.4) | Reviewer expertise là calibration anchor, không thể chỉ thả một judge tự chấm | Rubric/cadence/stratification thiếu; judge drift cần human cohort | Thiết kế rubric/rater agreement cho domain ScamMind trước live judge |
| Elicitation và classification khác nhau (§V-C/D, Table II) | Interview có thể thu thiếu MO dù extractor tốt hoặc ngược lại | Hai score 75.1% không chứng minh cùng unit/denominator | Đánh giá phân tầng: completeness → extraction correctness → downstream utility |
| Phần lớn gaps là interface/protocol, không model size (§IV) | Các seam generator/safety/extraction/storage có thể thay độc lập | Prompt replacement vẫn có semantic drift; fake chỉ kiểm plumbing | Experimental adapters và ablation có provenance trước promotion |

ScamMind có thể ưu tiên research questions từ bảng trên nhưng chưa có accepted capability.
Mọi promotion phải qua evaluation/ADR; không di chuyển code nghiên cứu chỉ vì tên class có vẻ reusable.
