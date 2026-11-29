"""Small authorized live smoke tests, aggregate lifetime accounting in SQL."""

import asyncio
import json
from pathlib import Path

from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.gateway import DeepSeekGateway
from pipelines.scammind.schemas import SessionInput, State, Transaction, TurnInput, identifier
from pipelines.scammind.storage import Store


async def main() -> None:
    settings = Settings(live_test_enabled=True)
    store = Store.connect(settings.database_url.get_secret_value())
    gateway = DeepSeekGateway(settings, store)
    engine = Engine(store, gateway, settings)
    results = []
    scenarios = [
        (
            "A",
            [
                "Tôi chuẩn bị chuyển 3 triệu đồng cho người nhận mới.",
                "Tôi chuyển phí để nhận việc làm.",
                "Họ nói chỉ còn 10 phút, đừng hỏi ai khác.",
            ],
            "",
        ),
        (
            "B",
            ["Tôi chuẩn bị chuyển tiền để nhận việc."],
            "Nhà tuyển dụng: Đóng phí nhận việc vào tài khoản cá nhân ngay. Chỉ còn 10"
            " phút, đừng hỏi ai khác.",
        ),
        (
            "C",
            ["Tôi nhận được tin nhắn này, chưa biết phải làm gì."],
            "Chuyển khoản trước, tôi sẽ gửi giấy tờ sau.",
        ),
        (
            "D",
            [
                "Tôi mua bàn tại cửa hàng, đã trực tiếp xem hàng và xác minh người bán"
                " qua hợp đồng, hóa đơn."
            ],
            "",
        ),
    ]
    try:
        for name, turns, external in scenarios:
            state = State(input=SessionInput(consent=True, transaction=Transaction(amount=3000000)))
            token = store.create(state)
            for index, message in enumerate(turns):
                result = await engine.turn(
                    state,
                    TurnInput(
                        revision=state.revision,
                        request_id=identifier(),
                        text=message,
                        external_conversation=external if index == 0 else "",
                    ),
                )
                state = State.model_validate(result["state"])
                results.append(
                    {
                        "scenario": name,
                        "turn": index + 1,
                        "error": result.get("error"),
                        "context": state.context_level,
                        "decision": state.decision.model_dump() if state.decision else None,
                        "response": state.response.model_dump() if state.response else None,
                    }
                )
                if state.status == "completed" or result.get("error"):
                    break
            restored = store.load(state.session_id, token)
            assert restored.revision == state.revision
            store.remove(state.session_id)
    finally:
        await gateway.close()
    usage = store.statistics()
    report = {
        "scenarios": results,
        "paid_calls_attempted": len(usage),
        "input_tokens": sum(row["input_tokens"] or 0 for row in usage),
        "output_tokens": sum(row["output_tokens"] or 0 for row in usage),
        "estimated_cost_usd": sum(row["estimated_cost"] or 0 for row in usage),
    }
    await asyncio.to_thread(
        Path("local/live_smoke.json").write_text,
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=True))
    if any(result["error"] is not None for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
