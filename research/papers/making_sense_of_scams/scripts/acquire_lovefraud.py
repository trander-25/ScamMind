"""Acquire CC BY4.0 LoveFraud02 v1 without printing conversation contents.

Run from repository root. Network is used only by this explicit acquisition command.
"""

import argparse
import hashlib
import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

BASE = "https://data.mendeley.com"
DATASET = "kmhvb4x5d8"


def fetch(url: str, target: Path) -> None:
    subprocess.run(
        [
            "curl.exe" if __import__("os").name == "nt" else "curl",
            "--fail",
            "--location",
            "--silent",
            "--show-error",
            "--connect-timeout",
            "20",
            "--max-time",
            "60",
            "--retry",
            "2",
            "--max-filesize",
            "10000000",
            "--proto",
            "=https",
            url,
            "--output",
            str(target),
        ],
        check=True,
    )


def acquire(destination: Path) -> dict[str, Any]:
    destination.mkdir(parents=True, exist_ok=True)
    metadata_path = destination / "page_metadata.json"
    if not metadata_path.exists():
        page = destination / "metadata.received.html"
        fetch(f"{BASE}/datasets/{DATASET}/1", page)
        match = re.search(
            r"window.INITIAL_STATE = (\{.*?\})\s*window.initialTime",
            page.read_text(encoding="utf-8"),
            re.DOTALL,
        )
        if not match:
            raise ValueError("metadata format changed; review source page manually")
        metadata_path.write_text(
            json.dumps(json.loads(match.group(1))["dataset"], indent=2), encoding="utf-8"
        )
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))["snapshot"]
    if metadata["licence"]["short_name"] != "CC BY 4.0":
        raise ValueError("source license differs from reviewed CC BY4.0")
    inventory = destination / "inventory.received.json"
    url = f"{BASE}/public-api/datasets/{DATASET}/files?folder_id=root&version=1&$limit=1000"
    fetch(url, inventory)
    files: list[dict[str, Any]] = json.loads(inventory.read_text(encoding="utf-8"))
    if len(files) != 83 or sum(item["size"] for item in files) != 5_556_226:
        raise ValueError("upstream v1 inventory changed: review before acquiring")
    folder = destination / "files"
    folder.mkdir(exist_ok=True)
    records = []
    for item in files:
        name = item["filename"]
        if Path(name).name != name or "/" in name or "\\" in name or not name.endswith(".txt"):
            raise ValueError("unsafe upstream filename")
        details = item["content_details"]
        source = details["download_url"]
        if not source.startswith(f"{BASE}/public-files/datasets/{DATASET}/files/"):
            raise ValueError("unexpected download origin")
        target = folder / name
        candidate = target if target.exists() else target.with_suffix(".txt.part")
        if not target.exists():
            fetch(source, candidate)
        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if digest != details["sha256_hash"] or candidate.stat().st_size != item["size"]:
            raise ValueError("checksum/size mismatch; raw file retained for review")
        if candidate != target:
            candidate.replace(target)
        records.append(
            {
                "path": f"files/{name}",
                "sha256": digest,
                "bytes": item["size"],
                "file_id": item["id"],
                "source_url": source,
            }
        )
    result = {
        "dataset_id": DATASET,
        "version": 1,
        "doi": "10.17632/kmhvb4x5d8.1",
        "source_url": f"{BASE}/datasets/{DATASET}/1",
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "creator": "Pamela Faber",
        "published": "2024-07-15",
        "acquired_at": datetime.now(UTC).isoformat(),
        "files": records,
        "transformations": [],
        "text_logged": False,
    }
    (destination / "acquisition.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--destination", type=Path, default=Path("data/raw/multi_level_alignment/lovefraud02/v1")
    )
    args = parser.parse_args()
    manifest = acquire(args.destination)
    print(
        json.dumps(
            {
                "status": "hash_verified",
                "files": len(manifest["files"]),
                "total_bytes": sum(item["bytes"] for item in manifest["files"]),
            }
        )
    )
