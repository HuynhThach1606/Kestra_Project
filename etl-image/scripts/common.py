import json
import shutil
from pathlib import Path
from typing import Any, Iterable


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def write_json(path: str, data: Any) -> None:
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")


def publish_files(files: Iterable[str], publish_dir: str, stage: str) -> None:
    if not publish_dir:
        return

    target_dir = Path(publish_dir) / stage
    target_dir.mkdir(parents=True, exist_ok=True)

    for file_path in files:
        src = Path(file_path)
        if src.exists():
            shutil.copy2(src, target_dir / src.name)
