"""Deterministic smoke benchmark for disk-backed CSV validation."""

from __future__ import annotations

import argparse
import csv
import json
import tempfile
import time
import tracemalloc
from pathlib import Path

from genebank_quality.streaming import validate_csv_stream


def generate_csv(path: Path, rows: int) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["INSTCODE", "ACCENUMB", "GENUS", "SPECIES", "PUID"])
        for index in range(rows):
            accession = "DUP-0001" if index and index % 2500 == 0 else f"SYN-{index:08d}"
            puid = "10.18730/DUP0001" if index and index % 3000 == 0 else f"10.18730/SYN{index:08d}"
            writer.writerow(["CIV999", accession, "Oryza", "glaberrima", puid])


def run(rows: int) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="genebank-quality-benchmark-") as directory:
        source = Path(directory) / "benchmark.csv"
        generate_csv(source, rows)
        tracemalloc.start()
        started = time.perf_counter()
        summary = validate_csv_stream(source, profile="mcpd")
        elapsed = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        return {
            "rows": rows,
            "elapsed_seconds": round(elapsed, 4),
            "rows_per_second": round(rows / elapsed, 2) if elapsed else None,
            "python_peak_memory_mb": round(peak / (1024 * 1024), 2),
            "issues": summary.issues,
            "duplicate_issues": summary.duplicate_issues,
            "profile": summary.profile,
            "note": "Peak memory is Python tracemalloc memory and excludes SQLite/OS cache."
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=100000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.rows < 1:
        parser.error("--rows must be positive")
    result = run(args.rows)
    payload = json.dumps(result, indent=2)
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
