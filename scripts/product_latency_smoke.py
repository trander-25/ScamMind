"""Bounded, explicit live smoke on synthetic inputs; never runs during startup or pytest."""

import argparse
import asyncio
import json
import time
from functools import partial
from pathlib import Path
from typing import Any

from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.gateway import DeepSeekGateway
from pipelines.scammind.schemas import SessionInput, State, TurnInput
from pipelines.scammind.storage import Store


def record_arrival(arrivals: list[float], started: float, text: str) -> None:
    arrivals.append(round(time.monotonic() - started, 3))


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", nargs="*")
    parser.add_argument("--compare-sequential", action="store_true")
    parser.add_argument("--mode", choices=["joint", "sequential"], default="joint")
    parser.add_argument("--output", default="local/product_latency_smoke.json")
    args = parser.parse_args()
    settings = Settings(live_test_enabled=True, llm_max_retries=0)
    store = Store.connect(settings.database_url.get_secret_value())
    gateway = DeepSeekGateway(settings, store)
    cases = json.loads(
        await asyncio.to_thread(
            Path("evaluation/fixtures/product_latency_cases.json").read_text, encoding="utf-8"
        )
    )["cases"]
    results: list[dict[str, Any]] = []
    try:
        for case in cases:
            if args.cases and case["id"] not in args.cases:
                continue
            modes = (
                ["joint", "sequential"]
                if args.compare_sequential and case["id"] == "loan_fee"
                else [args.mode]
            )
            for mode in modes:
                run_settings = settings.model_copy(update={"orchestration_mode": mode})
                state = State(
                    input=SessionInput(consent=True, mode="sandbox", partner_consent=True)
                )
                started = time.monotonic()
                arrivals: list[float] = []
                await asyncio.to_thread(store.create, state)
                text = case["text"]
                if case.get("long_context"):
                    text = (
                        "\n".join(
                            f"Lần trao đổi {i}: Tôi tìm việc qua mạng "
                            "và được giới thiệu công việc nhập liệu. "
                            "Người liên hệ nói sẽ hướng dẫn từng bước sau buổi trao đổi. "
                            "Tôi ghi lại quá trình để hỏi ý kiến, "
                            "chưa xác minh được tư cách của người tuyển dụng "
                            "và chưa cung cấp giấy tờ hay chuyển tiền."
                            for i in range(1, 36)
                        )
                        + "\n"
                        + text
                    )
                try:
                    result = await Engine(store, gateway, run_settings).turn(
                        state,
                        TurnInput(revision=0, request_id="bounded-latency-smoke", text=text),
                        on_text=partial(record_arrival, arrivals, started),
                    )
                    await gateway.flush_accounting()
                    action = state.decision.action if state.decision else None
                    record = {
                        "case": case["id"],
                        "mode": mode,
                        "source": "project_synthetic_benchmark_informed",
                        "input_characters": len(text),
                        "first_text_seconds": arrivals[0] if arrivals else None,
                        "total_seconds": round(time.monotonic() - started, 3),
                        "text_updates": len(arrivals),
                        "action": action,
                        "expected_action": case["expected_action"],
                        "passed": not result.get("error")
                        and action == case["expected_action"]
                        and bool(arrivals),
                        "error_code": result.get("error_code"),
                        "timeline": state.timeline,
                        "answer": state.response.message if state.response else None,
                    }
                    results.append(record)
                    print(json.dumps(record, ensure_ascii=True), flush=True)
                finally:
                    await asyncio.to_thread(store.remove, state.session_id)
    finally:
        await gateway.close()
        store.engine.dispose()
        target = Path(args.output)
        await asyncio.to_thread(target.parent.mkdir, exist_ok=True)
        await asyncio.to_thread(
            target.write_text,
            json.dumps(
                {"results": results, "scientific_benchmark": False}, ensure_ascii=False, indent=2
            ),
            encoding="utf-8",
        )
    if not results or not all(item["passed"] for item in results):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
