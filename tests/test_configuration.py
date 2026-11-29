from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from scammind_contracts import ModelConfiguration

ROOT = Path(__file__).resolve().parents[1]


def test_shipped_yaml_loads_as_offline_configuration() -> None:
    raw = yaml.safe_load((ROOT / "configs/models/fake.yaml").read_text(encoding="utf-8"))
    config = ModelConfiguration.model_validate(raw)
    assert config.provider_id == "fake"
    with pytest.raises(ValidationError, match="Extra inputs"):
        ModelConfiguration.model_validate({**raw, "unsupported_option": True})
