import hashlib
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from scriptmind_reproduction.assets import DownloadSpec, download_public_asset


def test_existing_checksum_mismatch_never_overwrites(tmp_path: Path) -> None:
    target = tmp_path / "asset.json"
    target.write_bytes(b"neutral")
    spec = DownloadSpec(
        asset_id="fixture",
        source_url="https://example.invalid/data",
        local_path="asset.json",
        expected_sha256="0" * 64,
        max_bytes=100,
    )
    with pytest.raises(ValueError):
        download_public_asset(spec, tmp_path)
    assert target.read_bytes() == b"neutral"
    spec = spec.model_copy(update={"expected_sha256": hashlib.sha256(b"neutral").hexdigest()})
    assert download_public_asset(spec, tmp_path)["status"] == "verified"


def test_signin_html_is_restricted_and_not_saved(tmp_path: Path) -> None:
    spec = DownloadSpec(
        asset_id="fixture",
        source_url="https://example.invalid/data",
        local_path="data.json",
        max_bytes=100,
    )
    response = MagicMock()
    response.__enter__.return_value = response
    response.headers = {"Content-Type": "text/html"}
    response.url = "https://accounts.google.com/login"
    with patch("urllib.request.urlopen", return_value=response):
        assert download_public_asset(spec, tmp_path)["status"] == "restricted"
    assert not (tmp_path / "data.json").exists()


def test_asset_path_cannot_escape_root(tmp_path: Path) -> None:
    spec = DownloadSpec(
        asset_id="fixture",
        source_url="https://example.invalid/data",
        local_path="../outside.json",
        max_bytes=100,
    )
    with pytest.raises(ValueError):
        download_public_asset(spec, tmp_path)
