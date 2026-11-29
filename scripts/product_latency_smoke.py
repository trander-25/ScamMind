"""Bounded, explicit live smoke on synthetic inputs; never runs during startup or pytest."""

import argparse
import asyncio
import hashlib
import json
import time
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel
from scammind_contracts import ModelRequest

from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.gateway import DeepSeekGateway, turn_calls
from pipelines.scammind.schemas import SessionInput, State, TurnInput
from pipelines.scammind.storage import Store

OutputT = TypeVar("OutputT", bound=BaseModel)


class EvaluationGateway(DeepSeekGateway):
    """Real gateway with opt-in, local diagnostics for synthetic evaluation only."""

    candidate: dict[str, Any] | None = None

    async def generate_structured_stream(
        self, request: ModelRequest, schema: type[OutputT], on_text: Callable[[str], None]
    ) -> OutputT:
        result = await super().generate_structured_stream(request, schema, on_text)
        self.candidate = result.model_dump(mode="json")
        return result


def record_arrival(arrivals: list[float], started: float, text: str) -> None:
    arrivals.append(round(time.monotonic() - started, 3))


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", nargs="*")
    parser.add_argument("--compare-sequential", action="store_true")
    parser.add_argument("--mode", choices=["joint", "sequential"], default="joint")
    parser.add_argument("--output", default="local/product_latency_smoke.json")
    parser.add_argument("--fixture", default="evaluation/fixtures/product_latency_cases.json")
    parser.add_argument("--quality", action="store_true")
    parser.add_argument("--record-candidates", action="store_true")
    args = parser.parse_args()
    settings = Settings(live_test_enabled=True, llm_max_retries=0)
    store = Store.connect(settings.database_url.get_secret_value())
    gateway = EvaluationGateway(settings, store)
    fixture = json.loads(await asyncio.to_thread(Path(args.fixture).read_text, encoding="utf-8"))
    cases = fixture["cases"]
    prompt_hash = hashlib.sha256(
        await asyncio.to_thread(Path("pipelines/scammind/prompts/joint.md").read_bytes)
    ).hexdigest()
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
                gateway.candidate = None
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
                        TurnInput(
                            revision=0,
                            request_id="bounded-latency-smoke",
                            text=text,
                            language=case.get("language"),
                        ),
                        on_text=partial(record_arrival, arrivals, started),
                    )
                    await gateway.flush_accounting()
                    action = state.decision.action if state.decision else None
                    suggestions = state.response.suggested_questions if state.response else []
                    answer = state.response.message if state.response else ""
                    checks = {
                        "valid_result": not bool(result.get("error")),
                        "expected_action": action == case["expected_action"],
                        "stream_received": bool(arrivals),
                        "concise": 0 < len(answer.split()) <= 140,
                        "readable_layout": len(answer.split()) < 60 or "\n" in answer,
                        "adaptive_suggestions_present": 2 <= len(suggestions) <= 3
                        and len({item.strip().casefold() for item in suggestions})
                        == len(suggestions),
                        "chat_stays_open": state.status == "active",
                    }
                    record = {
                        "case": case["id"],
                        "mode": mode,
                        "source": fixture.get("provenance", "project_synthetic_fixture"),
                        "input_characters": len(text),
                        "first_text_seconds": arrivals[0] if arrivals else None,
                        "total_seconds": round(time.monotonic() - started, 3),
                        "text_updates": len(arrivals),
                        "action": action,
                        "expected_action": case["expected_action"],
                        "passed": all(checks.values())
                        if args.quality
                        else checks["valid_result"]
                        and checks["expected_action"]
                        and checks["stream_received"],
                        "checks": checks,
                        "suggested_questions": suggestions,
                        "calls_this_turn": turn_calls.get(),
                        "error_code": result.get("error_code"),
                        "timeline": state.timeline,
                        "answer": state.response.message if state.response else None,
                    }
                    if args.record_candidates and result.get("error"):
                        record["synthetic_candidate_for_debug"] = gateway.candidate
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
                {
                    "results": results,
                    "scientific_benchmark": False,
                    "fixture": args.fixture,
                    "quality_gates": args.quality,
                    "prompt_sha256": prompt_hash,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    if not results or not all(item["passed"] for item in results):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
