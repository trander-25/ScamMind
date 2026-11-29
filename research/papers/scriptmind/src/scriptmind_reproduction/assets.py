"""Bounded public asset downloads; refuses sign-in HTML and never bypasses access control."""

import hashlib
import urllib.request
from pathlib import Path

from pydantic import Field

from .schemas import ResearchModel, Text


class DownloadSpec(ResearchModel):
    asset_id: Text
    source_url: Text
    local_path: Text
    expected_sha256: str | None = None
    max_bytes: int = Field(gt=0)


def download_public_asset(spec: DownloadSpec, root: Path) -> dict[str, object]:
    root = root.resolve()
    target = (root / spec.local_path).resolve()
    if not target.is_relative_to(root) or not spec.source_url.startswith("https://"):
        raise ValueError("asset must use HTTPS and stay within the supplied root")
    if target.exists():
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if spec.expected_sha256 and digest != spec.expected_sha256:
            raise ValueError("existing asset checksum mismatch; refusing overwrite")
        return {
            "asset_id": spec.asset_id,
            "status": "verified" if spec.expected_sha256 else "downloaded",
            "sha256": digest,
            "bytes": target.stat().st_size,
        }
    request = urllib.request.Request(spec.source_url, headers={"User-Agent": "ScamMind-Research"})
    with urllib.request.urlopen(request, timeout=30) as response:
        content_type = response.headers.get("Content-Type", "")
        if "text/html" in content_type or "accounts.google.com" in response.url:
            return {
                "asset_id": spec.asset_id,
                "status": "restricted",
                "reason": "sign-in/HTML response; no access controls bypassed",
            }
        payload = response.read(spec.max_bytes + 1)
    if len(payload) > spec.max_bytes:
        raise ValueError("asset exceeds configured size limit")
    digest = hashlib.sha256(payload).hexdigest()
    if spec.expected_sha256 and digest != spec.expected_sha256:
        raise ValueError("download checksum mismatch")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as destination:
        destination.write(payload)
    return {
        "asset_id": spec.asset_id,
        "status": "verified" if spec.expected_sha256 else "downloaded",
        "sha256": digest,
        "bytes": len(payload),
    }
