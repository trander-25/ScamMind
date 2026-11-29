"""Export contracts as JSON Schema; generated output is not a second source of truth."""

import argparse
import json
from pathlib import Path

from pydantic import BaseModel
from scammind_contracts import (
    Conversation,
    ConversationMessage,
    EvidenceReference,
    ModelConfiguration,
    ModelRequest,
    ModelResponse,
)

CONTRACTS: tuple[type[BaseModel], ...] = (
    ConversationMessage,
    Conversation,
    EvidenceReference,
    ModelConfiguration,
    ModelRequest,
    ModelResponse,
)


def export_schemas(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for contract in CONTRACTS:
        target = output / f"{contract.__name__}.schema.json"
        target.write_text(
            json.dumps(contract.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts/schemas"))
    export_schemas(parser.parse_args().output)
