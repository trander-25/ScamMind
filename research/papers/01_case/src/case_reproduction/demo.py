"""Run a synthetic CASE interview and a separate async extraction batch, fully offline."""

import argparse
import asyncio
import json
from pathlib import Path

from .composition import OfflineFixture, OfflineRuntime, build_offline
from .schemas import TurnDecision
from .storage import export_intelligence


async def run_demo(runtime: OfflineRuntime, fixture: OfflineFixture) -> dict[str, object]:
    await runtime.agent.start(fixture.session_id, data_origin=fixture.data_origin)
    decisions: list[TurnDecision] = []
    for text in fixture.user_inputs:
        decision = await runtime.agent.submit(fixture.session_id, text)
        decisions.append(decision)
        if decision.ended:
            break
    session = await runtime.store.get_session(fixture.session_id)
    if session.ended_at is None:
        raise RuntimeError("fixture did not close the interview; no transcript is ready")
    if runtime.extractor_provider.requests:
        raise RuntimeError("extractor ran inside interview path")
    outcomes = await runtime.pipeline.process_pending()
    if not outcomes or any(item.status != "processed" for item in outcomes):
        raise RuntimeError("offline batch failed; inspect sanitized store failures")
    record = await runtime.store.get_intelligence(fixture.session_id)
    return {
        "artifact_kind": "synthetic_orchestration_demo",
        "scientific_evaluation": False,
        "decisions": [item.model_dump(mode="json") for item in decisions],
        "transcript": (await runtime.store.get_transcript(fixture.session_id)).model_dump(
            mode="json"
        ),
        "export": json.loads(export_intelligence(record)),
        "processing": [item.model_dump(mode="json") for item in outcomes],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, default=Path("research/papers/01_case/configs/offline.yaml")
    )
    parser.add_argument("--fixture", type=Path)
    args = parser.parse_args()
    fixture_path = (
        args.fixture or args.config.resolve().parent.parent / "examples/demo_fixture.json"
    )
    fixture = OfflineFixture.model_validate_json(fixture_path.read_text(encoding="utf-8"))
    runtime = build_offline(args.config, fixture)
    print(json.dumps(asyncio.run(run_demo(runtime, fixture)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
