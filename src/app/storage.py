from __future__ import annotations

import pathlib
import re
from typing import Optional

import structlog


log = structlog.get_logger(__name__)


_SAFE = re.compile(r"[^a-zA-Z0-9._-]+")


class StorageWriter:
    def __init__(self, save_dir: str):
        self.save_path = pathlib.Path(save_dir)
        self.save_path.mkdir(parents=True, exist_ok=True)
        log.info("storage.init", path=str(self.save_path))

    def _sanitize(self, name: str) -> str:
        name = name.strip().strip("/")
        name = name.split("?")[0]
        name = name.split("#")[0]
        name = name or "index"
        return _SAFE.sub("_", name)

    def save_html(self, content: str, filename: str, prefix: Optional[str] = None) -> str:
        stem = self._sanitize(filename)
        if not stem.endswith(".html"):
            stem = f"{stem}.html"
        if prefix:
            stem = f"{self._sanitize(prefix)}__{stem}"
        path = self.save_path / stem
        path.write_text(content, encoding="utf-8")
        log.info("storage.write", file=str(path), bytes=len(content.encode("utf-8")))
        return str(path)

