from pathlib import Path

import pytest
from case_reproduction.composition import OfflineFixture, OfflineRuntime, build_offline

PAPER_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def paper_root() -> Path:
    return PAPER_ROOT


@pytest.fixture
def fixture() -> OfflineFixture:
    return OfflineFixture.model_validate_json(
        (PAPER_ROOT / "examples/demo_fixture.json").read_text(encoding="utf-8")
    )


@pytest.fixture
def runtime(fixture: OfflineFixture) -> OfflineRuntime:
    return build_offline(PAPER_ROOT / "configs/offline.yaml", fixture)
