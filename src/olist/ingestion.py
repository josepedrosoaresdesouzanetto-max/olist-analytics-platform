"""Official download with immutable raw files and SHA-256 source contract."""

import hashlib
import io
import json
import logging
import zipfile
from datetime import datetime, timezone
from pathlib import Path
import requests

SOURCE = "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def download(root: Path) -> None:
    contracts = json.loads((root / "config/schemas.json").read_text(encoding="utf-8"))
    expected = {s["file"] for s in contracts.values()}
    raw = root / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "data/source_manifest.json"
    if all((raw / name).exists() for name in expected) and manifest_path.exists():
        verify_manifest(root)
        logging.info("All raw files already present and verified; download skipped")
        return
    response = requests.get(SOURCE, timeout=(15, 180))
    if response.status_code in (401, 403):
        raise RuntimeError(
            "Kaggle authentication required. Use authorized kaggle datasets download -d olistbr/brazilian-ecommerce, extract to data/raw and run olist register-source --source <official source URL>."
        )
    response.raise_for_status()
    if not response.content.startswith(b"PK"):
        raise ValueError("Kaggle returned a non-ZIP response; no raw data written")
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        entries = {Path(n).name: n for n in archive.namelist() if n.endswith(".csv")}
        if set(entries) != expected:
            raise ValueError("Downloaded archive schema/file set changed")
        # Validate every existing file before writing anything.
        for name, entry in entries.items():
            if (raw / name).exists() and (raw / name).read_bytes() != archive.read(entry):
                raise ValueError(f"Immutable raw conflict: {name}")
        for name, entry in entries.items():
            if not (raw / name).exists():
                with (raw / name).open("xb") as handle:
                    handle.write(archive.read(entry))
    register_source(root, SOURCE)


def register_source(root: Path, source: str) -> None:
    target = root / "data/source_manifest.json"
    if target.exists():
        verify_manifest(root)
        return
    contracts = json.loads((root / "config/schemas.json").read_text(encoding="utf-8"))
    files = {
        s["file"]: {
            "sha256": sha256(root / "data/raw" / s["file"]),
            "bytes": (root / "data/raw" / s["file"]).stat().st_size,
        }
        for s in contracts.values()
    }
    target.write_text(
        json.dumps(
            {"source": source, "retrieved_at": datetime.now(timezone.utc).isoformat(), "files": files},
            indent=2,
        ),
        encoding="utf-8",
    )


def verify_manifest(root: Path) -> None:
    manifest = json.loads((root / "data/source_manifest.json").read_text(encoding="utf-8"))
    expected = {
        s["file"] for s in json.loads((root / "config/schemas.json").read_text(encoding="utf-8")).values()
    }
    if set(manifest["files"]) != expected:
        raise ValueError("Source manifest file set does not match schema contracts")
    for name, meta in manifest["files"].items():
        path = root / "data/raw" / name
        if not path.is_file() or sha256(path) != meta["sha256"]:
            raise ValueError(f"Missing or modified immutable raw file: {name}")
