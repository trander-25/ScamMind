"""Exercise config, dependency injection and structured output without a network call."""

import argparse
import asyncio
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel
from scammind_contracts import ConversationMessage, ModelConfiguration, ModelRequest
from scammind_llm_providers import FakeLLMProvider, LLMProvider

ROOT = Path(__file__).resolve().parents[1]


class FixtureOutput(BaseModel):
    source: Literal["synthetic_fixture"]
    text: str


async def run(provider: LLMProvider, configuration: ModelConfiguration) -> FixtureOutput:
    request = ModelRequest(
        request_id="offline-smoke",
        messages=(ConversationMessage(message_id="m1", role="user", content="Xin chào"),),
        configuration=configuration,
    )
    return await provider.generate_structured(request, FixtureOutput)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/models/fake.yaml")
    args = parser.parse_args()
    configuration = ModelConfiguration.model_validate(
        yaml.safe_load(args.config.read_text(encoding="utf-8"))
    )
    provider = FakeLLMProvider(['{"source":"synthetic_fixture","text":"offline OK"}'])
    print(asyncio.run(run(provider, configuration)).model_dump_json())


if __name__ == "__main__":
    main()
