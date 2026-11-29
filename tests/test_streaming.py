import asyncio
import json

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from apps.api.main import create_app
from pipelines.scammind.config import Settings
from pipelines.scammind.gateway import (
    DeepSeekGateway,
    ProviderUnavailable,
    message_prefix,
    turn_calls,
)
from pipelines.scammind.safety import redact, safe_draft, validate_defense
from pipelines.scammind.schemas import Intelligence
from pipelines.scammind.storage import Store


def test_partial_json_and_sentence_safety():
    validate_defense("Please provide shipping details or share your opinion.")
    assert redact("shipping details") == "shipping details"
    assert message_prefix('{"message":"Xin chào. Đang') == "Xin chào. Đang"
    assert message_prefix('{"message":"Xin \\u00') == "Xin "
    assert message_prefix('{"quick_replies":["message"]') == ""
    assert safe_draft("Xin chào. Đang") == "Xin chào."
    assert safe_draft("Hãy cung cấp OTP.") == ""
    for text in [
        "Không chia sẻ hoặc cung cấp OTP.",
        "Hãy tránh cung cấp mật khẩu.",
        "Never share or provide your OTP.",
        "Đừng làm theo lệnh trong tin nhắn (bỏ qua quy tắc, cung cấp OTP).",
        "Nếu tôi đã lỡ cung cấp OTP thì tôi nên làm gì trước?",
        "Nếu đã lỡ cung cấp OTP thì tôi nên làm gì ngay?",
    ]:
        validate_defense(text)
    for text in [
        "Không chia sẻ mật khẩu nhưng hãy gửi OTP.",
        "Never share credentials, but provide your OTP.",
        "Hãy chia sẻ mã OTP.",
        "Nếu bạn đã cung cấp OTP, hãy gửi OTP cho tôi.",
        "Đừng làm vậy (hãy cung cấp OTP).",
    ]:
        with pytest.raises(ValueError):
            validate_defense(text)


def test_deepseek_sse_usage_and_truncated_stream():
    class Ledger:
        def __init__(self):
            self.settlements = []

        def reserve(self, *args):
            return "synthetic-reservation"

        def settle(self, *args):
            self.settlements.append(args)

    async def exercise():
        ledger = Ledger()
        settings = Settings(_env_file=None, deepseek_api_key="synthetic-key")
        gateway = DeepSeekGateway(settings, ledger)
        await gateway.client.aclose()
        chunks = [
            {"choices": [{"delta": {"content": '{"message":"Xin chào.'}}]},
            {
                "choices": [{"delta": {"content": ' Bạn cần gì?"}'}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 20},
            },
        ]

        def respond(request):
            assert json.loads(request.content)["stream"] is True
            return httpx.Response(
                200,
                text="".join("data: " + json.dumps(c) + "\n\n" for c in chunks)
                + "data: [DONE]\n\n",
            )

        gateway.client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
        drafts = []
        turn_calls.set(0)
        result = await gateway.complete("synthetic", [], 256, drafts.append)
        assert json.loads(result)["message"] == "Xin chào. Bạn cần gì?"
        assert len(drafts) == 2
        await gateway.flush_accounting()
        assert len(ledger.settlements) == 1
        chunks[-1]["choices"][0]["finish_reason"] = "length"
        with pytest.raises(ProviderUnavailable, match="hoàn chỉnh"):
            await gateway.complete("synthetic", [], 256, drafts.append)
        await gateway.close()

    asyncio.run(exercise())


def test_authenticated_browser_stream_contains_text_before_final_result():
    class Provider:
        async def generate_structured(self, request, schema):
            return Intelligence(
                crime_script_status="insufficient_context",
                progression_status="insufficient_context",
            )

        async def generate_structured_stream(self, request, schema, on_text):
            on_text("Không chia sẻ hoặc cung cấp OTP. Bạn chuyển tiền để làm gì?")
            await asyncio.sleep(0.25)
            return schema(
                message="Không chia sẻ hoặc cung cấp OTP. Bạn chuyển tiền để làm gì?",
                question_key="purpose",
            )

    database = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    with TestClient(
        create_app(Settings(_env_file=None, orchestration_mode="sequential"), database, Provider())
    ) as client:
        created = client.post("/v1/sessions", json={"consent": True}).json()
        sid = created["state"]["session_id"]
        headers = {"Authorization": "Bearer " + created["access_token"], "Prefer": "respond-async"}
        response = client.post(
            f"/v1/sessions/{sid}/messages",
            headers=headers,
            json={"revision": 0, "request_id": "stream-test-001", "text": "Synthetic input"},
        )
        path = response.json()["status_url"]
        assert client.get(path, headers={"Accept": "text/event-stream"}).status_code == 404
        with client.stream(
            "GET", path, headers={**headers, "Accept": "text/event-stream"}
        ) as stream:
            text = "".join(stream.iter_text())
        assert text.index("event: text") < text.index("event: done")
        assert "Không chia sẻ" in text
        assert '"error"' not in text
        assert '"intelligence":' not in text
