"""Protect input files and publish reports only after successful generation."""
from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class OutputError(ValueError):
    """Unsafe or conflicting output destination."""


def ensure_distinct_output(output: Path, *inputs: Path | None) -> None:
    for source in inputs:
        if source is None:
            continue
        if output.resolve() == source.resolve() or (
            output.exists() and source.exists() and output.samefile(source)
        ):
            raise OutputError(f"Output must not overwrite an input: {source}")


@contextmanager
def atomic_output(output: Path) -> Iterator[Path]:
    """Stage in the destination directory and replace only on success."""
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".genebank-quality-", dir=output.parent)
    os.close(fd)
    staged = Path(name)
    try:
        yield staged
        staged.replace(output)
    finally:
        staged.unlink(missing_ok=True)
