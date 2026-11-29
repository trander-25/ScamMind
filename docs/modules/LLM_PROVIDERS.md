# Module: scammind-llm-providers

Distribution nằm trong `packages/llm_providers`; exports LLMProvider, FakeLLMProvider và
FakeResponseExhausted. Phụ thuộc contracts/Pydantic/standard library; không SDK hoặc network I/O.

## Interface đang có

```python
async def generate(request: ModelRequest) -> ModelResponse: ...
async def generate_structured(request: ModelRequest, schema: type[OutputT]) -> OutputT: ...
```

`OutputT` là BaseModel subtype; schema thuộc caller. Consumer nhận LLMProvider bằng tham số;
composition root mới tạo adapter/config. Không tự tạo provider registry/factory. JSON Schema
có thể lấy từ `schema.model_json_schema()` khi adapter thật cần, nhưng fake chỉ validate JSON
scripted response, không gửi schema tới model hoặc kiểm tra vendor schema subset.

## Fake behavior và lỗi

Khởi tạo bằng iterable response strings. `generate` kiểm provider_id=fake trước khi tiêu thụ
response; lấy FIFO, giữ request_id/model_id và ghi successful dispatch vào `.requests` tuple.
Hết response raise FakeResponseExhausted, provider không khớp raise ValueError. Fake không áp
temperature/max_output_tokens lên text vì không có generation thật.

`generate_structured` gọi generate rồi `schema.model_validate_json`; malformed JSON/schema
mismatch raise Pydantic ValidationError. Response đã tiêu thụ và request đã ghi nhận kể cả
parse fail, giống một dispatch đã xảy ra; không retry/repair. Cancellation theo semantics của
coroutine bình thường; fake không có suspension point nội bộ hoặc bảo đảm thread safety.

Chỉ dùng trong một event loop/test instance. Khi gather nhiều lời gọi, thứ tự phản ánh thứ tự
dispatch thực tế, không hứa hẹn map theo request_id. Không dùng cùng fake state qua nhiều threads.
Request được giữ trong RAM để assertion, không tự log/persist; không dùng dữ liệu nhạy cảm.

## Giới hạn và mở rộng

Chưa có real provider, streaming, tools, multimodal, usage, timeout/retry/error normalization.
Protocol không cam kết provider thật chấp nhận mọi Pydantic schema hoặc optional parameter.
Khi thêm adapter cần mapping/validation rõ, model config từ ngoài, test offline phù hợp và
ADR nếu interface thay đổi. Xem ADR-0003 và `tests/test_providers.py`.
