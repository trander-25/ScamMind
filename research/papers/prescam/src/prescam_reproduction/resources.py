"""Explicit bounded asset acquisition, separate from offline model/data workflows."""

import hashlib
import os
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from pydantic import Field

from .schemas import ResearchModel, Text


class ResourceDownload(ResearchModel):
    resource_id: Text
    source_url: Text
    local_path: Text
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    max_bytes: int = Field(gt=0)


def acquire_resource(spec: ResourceDownload, root: Path) -> dict[str, object]:
    root = root.resolve()
    target = (root / spec.local_path).resolve()
    allowed = [
        (root / p).resolve() for p in ["data/raw/prescam", "artifacts/prescam_source_review"]
    ]
    url = urlsplit(spec.source_url)
    if not any(target.is_relative_to(p) for p in allowed) or url.scheme != "https" or url.username:
        raise ValueError("download requires public HTTPS and a private PreScam asset directory")
    if target.exists():
        if (
            target.stat().st_size > spec.max_bytes
            or hashlib.sha256(target.read_bytes()).hexdigest() != spec.sha256
        ):
            raise ValueError("existing asset mismatch; refusing overwrite")
        return {"resource_id": spec.resource_id, "status": "verified_existing"}
    staging = root / "artifacts/prescam_source_review/downloads"
    staging.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=staging, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        subprocess.run(
            [
                "curl.exe" if os.name == "nt" else "curl",
                "--fail",
                "--location",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "--max-time",
                "60",
                "--max-filesize",
                str(spec.max_bytes),
                "--silent",
                "--show-error",
                "--output",
                str(temporary),
                spec.source_url,
            ],
            check=True,
            timeout=65,
            capture_output=True,
        )
        if (
            temporary.stat().st_size > spec.max_bytes
            or hashlib.sha256(temporary.read_bytes()).hexdigest() != spec.sha256
        ):
            raise ValueError("download size/checksum mismatch")
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise ValueError("target appeared during download; refusing overwrite")
        temporary.rename(target)
    finally:
        if temporary.exists():
            temporary.unlink()
    return {"resource_id": spec.resource_id, "status": "downloaded_verified"}
