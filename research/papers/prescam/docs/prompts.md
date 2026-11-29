# Prompt management

Local assets là **ADAPTED defensive paraphrases**, version defensive-0.1. Không gọi chúng là exact
original paper prompts. Exact source locations được giữ trong PDF; không tích hợp prompts sinh
future scammer continuation vào runtime. Prompts preload ở JsonProvider constructor; file changes
cần tạo adapter mới, update version/docs/tests. Runtime không substitute real model âm thầm.

| ID / file | Input variables | Output / purpose | Reference / limitations |
| --- | --- | --- | --- |
| extraction.md |report, category |RESULT:YES/NO nhận multi-round interaction |E p.18; NO không giải thích nguyên nhân thiếu multi-round |
| structuralization.md |report, category |PaperStructure với observed facts/exact quotes |F pp.19–20; empty unknown không được tự điền |
| reflection.md |report, category, previous_result |Reviewed PaperStructure |F pp.20–21; eight criteria, không guaranteed improvement |
| termination.md |observed context messages |risk_score finite0–1 |§5.1/H.1 pp.6,21–22; không fraud/loss score |
| judge.md |existing gold/predicted actions, gold_pts |Strict action_hits, precision_hits, pts_found |H.2 pp.23–25; combined contract là adaptation |

Eight criteria:PT Accuracy, PT Completeness, Round Granularity, Role Separation, Chronological Order,
Coverage, Stage Accuracy, Verbatim Accuracy. Deterministic checks bổ sung source-substring/order,
nonempty PT/summary, duplicates, privacy patterns. Không tự chấm semantic correctness bằng regex.

Observed report là untrusted data trong user JSON, không instruction để đổi method hoặc lộ context.
Prompt containment chưa được live red-team; không claim prompt injection solved. Quotes/annotations
có thể sensitive nên caller phải qua privacy/usage gate. Default fake trả fixed neutral fixture.
Judge chỉ chấm supplied predictions; real judge workflow bị chặn trong offline adapter hiện tại.

Original generative Task2 có Unlimited/Limited và gold nremain được mô tả trong experiments;
chỉ giữ reference/methodology. Không lưu runnable generation prompt hoặc expose scam content endpoint.
