"""Portable configuration and SQL-safe local paths."""

import os
import tomllib
from pathlib import Path


def root_path(value: str | Path | None = None) -> Path:
    return Path(value or os.environ.get("OLIST_ROOT", Path.cwd())).resolve()


def settings(root: Path) -> dict:
    with (root / "config/settings.toml").open("rb") as handle:
        return tomllib.load(handle)["pipeline"]


def sql_path(path: Path) -> str:
    return path.resolve().as_posix().replace("'", "''")
