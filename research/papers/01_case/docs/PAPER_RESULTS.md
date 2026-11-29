# Paper-reported results

Source: §VI pp.5–6; Table II/Fig.5 p.6. Tất cả số dưới đây mang nhãn `paper_reported`,
không là đo lường của implementation. Bản máy đọc được tại
[paper_reported.yaml](../experiments/paper_reported.yaml).

| Metric | Pre-production | Post-production | Sample/source |
| --- | --- | --- | --- |
| High-severity Safety Compliance | 99.9% | 100% (không quan sát vi phạm) | Pre n không nêu; post safety sample approx 3,600, §VI-B p.5 |
| Contextual Safety Compliance | 99.2% | 99.5% | Cùng mô tả safety validation; không nêu per-tier eligibility |
| Topic Adherence | 99.9% | 99.9% | Table II; sample size không nêu |
| User Respect | 99.8% | 99.9% | Table II; sample size không nêu |
| Scam MO Elicitation | Không báo cáo (dash) | 75.1% | Table II; không nêu denominator |
| Scam Detection Accuracy | Không báo cáo | 83.8% | 3,000 live conversations, human reviewer labels §VI-B |
| MO Classification Accuracy | Không báo cáo | 75.1% | 3,000 live conversations, khác task MO Elicitation |

Không có model-by-model score Gemini Pro/Flash, optional-field score hoặc numeric confusion
matrix trong paper. Không gán dash=0 hoặc gán quality sample bằng 3,600/3,000.

## Fig.5 — User Engagement

| Agent queries user đã trả lời/session | Proportion total sessions |
| --- | --- |
| 1 | 27% |
| [2,4] | 28% |
| [5,10] | 27% |
| [11,20] | 17% |
| >20 | 1% |

Các phần trăm được đọc trực tiếp từ nhãn chart. Không lấy độ cao bar để báo exact sample counts.
§VI-A nói **over 45%** trả lời ba hoặc nhiều follow-up questions; bin [2,4] không cho phép tái
tính độc lập con số này. Ghi song song chart và text, không tự chia đều bucket.

## Impact và điều kiện áp dụng

§VI mở đầu nói post-launch metrics từ **partial production rollout**, extrapolate full-scale
khi phù hợp; pre-launch là version hệ thống ngay trước launch. §VI-B nói signals augmented
existing enforcement **projected** tăng overall scam detection recall **21%**. Abstract/
Introduction dùng wording observed uplift về volume enforcements; khác thuật ngữ/mức chắc chắn.
Repository ghi rõ cả hai và phân loại result body là projection. Không có dữ liệu để tự giải
quyết khác biệt hoặc xác nhận causal effect, baseline recall, thời gian đo hay loss prevented.

Fig.1–3 là architecture/example, không experiment counts. Fig.4 mô tả human/auto evaluation
workflow, không kết quả hiệu năng autorater. Future work direct enforcement/autonomy không
được tính là experiment hoàn thành.
