# Psychological Techniques và Scam Kill Chain

Primary v1 Appendix A/Table 3 p.14. Machine-readable taxonomy ở
[psychological_techniques.json](../taxonomy/psychological_techniques.json); English names giữ nguyên.
Stable IDs, Vietnamese translation và defensive indicators là EXTENSION, definitions là paraphrases
có reference tới exact original definition. Không gọi descriptions local là nguyên văn của tác giả.

| Stable ID | Original name | Tiếng Việt |
| --- | --- | --- |
| authority |Authority |Uy quyền |
| phantom_riches |Phantom Riches |Phần thưởng hấp dẫn |
| fear_and_intimidation |Fear and Intimidation |Sợ hãi và đe dọa |
| liking |Liking |Thiện cảm |
| urgency_and_scarcity |Urgency and Scarcity |Khẩn cấp và khan hiếm |
| pretext_and_trust |Pretext and Trust |Viện cớ và gây dựng lòng tin |
| evoking_social_norms |Evoking Social Norms |Khai thác chuẩn mực xã hội |
| consistency |Consistency |Tính nhất quán |
| social_proof |Social Proof |Bằng chứng xã hội |

Multi-label tuple cho mỗi round, không duplicate/unknown label. Paper-profile round phải có ít
nhất một PT khi được xác nhận; benign/unknown conversation không bị ép thành engagement/PT.
Presence chỉ là nhận diện technique, không chứng minh deceptive intent hoặc scam probability.

## PsyScam mapping

Source PTs.csv/PTClassification.py dùng Authority and Impersonation, Pretext and trust, Reciprocity;
map lần lượt sang Authority, Pretext and Trust, Evoking Social Norms. Mapping Reciprocity là **hẹp→rộng**,
không synonym tuyệt đối; không reverse-map mọi social norm thành reciprocity. Các names còn lại
giữ nghĩa tương ứng; trim source whitespace nhưng unknown label reject thay vì silently discard.
Native names vẫn được giữ ở RelatedAnnotatedReport.native_labels; taxonomy version không bị gộp.
Source codes a, p, f, l, s, t, r, c, sp không được coi là PT IDs chuẩn của PreScam.

## Stages và categories

ScamStage giữ Initial Contact, Engagement, Termination. `outcome` trong prompt/native data là
Termination summary, khác scammed success label. Array order là chronological representation;
textual offsets chỉ kiểm source order, không chứng minh timeline sự kiện khi narrative kể ngược.
ScamCategory enum lấy20names thực tế trong official demo, không một universal fraud taxonomy.
Raw local BBB category vẫn nullable/free text; không ép category ngoài dataset thành “Other”.
