# Results ownership

- `reported/`: số liệu tác giả, source table/page và `locally_reproduced:false`; không sửa để
  khớp narrative. Kiểm lại PDF và ghi changelog khi sửa transcription.
- `verification.json`: kiểm tra implementation, không scientific model performance.
- `mock/`, `reproduced/`: outputs private được Git-ignore; chỉ tạo khi có run hợp lệ.
  Không đưa raw conversations/participant records vào Git hoặc logs.

Mock scores chỉ kiểm orchestration. Saved prediction metrics cần input/run provenance;
không tự coi là REPRODUCED_LOCALLY. Xem docs/EVALUATION và REPRODUCIBILITY.
