"""Small JSON-backed stores for resumable jobs."""

from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Dict, Iterable, Mapping, Set, Union


PathLike = Union[str, Path]


def _atomic_write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=path.name + ".",
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
        temporary_path = Path(handle.name)
    os.replace(temporary_path, path)


class ProgressStore:
    def __init__(self, path: PathLike):
        self.path = Path(path)

    def load(self) -> Set[str]:
        if not self.path.is_file():
            return set()
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
            return {str(item) for item in value.get("completed_ids", [])}
        except (OSError, ValueError, TypeError):
            return set()

    def save(self, completed_ids: Iterable[str]) -> None:
        _atomic_write_json(
            self.path,
            {"completed_ids": sorted({str(item) for item in completed_ids})},
        )


class ResultStore:
    def __init__(self, path: PathLike):
        self.path = Path(path)

    def load(self) -> Dict[str, Any]:
        if not self.path.is_file():
            return {}
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def save(self, results: Mapping[str, Any]) -> None:
        _atomic_write_json(self.path, dict(sorted(results.items())))
