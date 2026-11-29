# Taxonomy và SBS

ORIGINAL_PAPER Appendix E.5 pp.29–31 có 44 intent headings trong 5 scenario groups;
versioned catalog ở [intent_taxonomy.yaml](../configs/intent_taxonomy.yaml). Counts theo group
là 3/7/15/8/11. Đây là labels phục vụ phân tích hành vi, không script generator.

| Scenario group | Vai trò phân tích phòng vệ | Intent count |
| --- | --- | --- |
| 1 | Thiết lập danh tính/mục đích cuộc gọi |3|
| 2 | Liên hệ người nghe với tình huống điều tra |7|
| 3 | Duy trì tương tác và kiểm soát diễn giải |15|
| 4 | Chuyển sang các yêu cầu liên quan tài chính |8|
| 5 | Các yêu cầu và bước tài chính tiếp theo |11|

Tên vai trò cột giữa là diễn giải local, không thay published intent descriptions. Giữ ID
`1-(1)`… theo catalog, không normalize khác format mà không có mapping đã kiểm nguồn.
Table 6 pp.22 và Table 9 pp.25 không hoàn toàn nhất quán cách đánh số; Table 9 còn lặp cặp ID.
Không gộp các bảng thành một canonical taxonomy hoặc dùng counts để tạo chuỗi scam mới.

SBS local cần case_id, chronological position, scammer speaker, scenario và một intent. Một FII
fragment với list intentions không chứng minh utterance alignment. Interface chấp nhận annotation
đã kiểm chứng; không tự gắn chuyên gia giả hoặc tự coi model label là ground truth.

Ứng dụng tương lai là detecting intent/progression từ observation có consent. Việt hóa cần
corpus hợp lệ, annotation guidelines, double coding/Kappa và taxonomy version mới, giữ mapping
losses. Không đổi E.5 để gọi là original SCRIPTMIND; không chuyển mọi label sang payment-risk
score khi chưa calibration. Xem [algorithms](ALGORITHMS.md), [integration](INTEGRATION_OPPORTUNITIES.md).
