# Benchmarks

The benchmark harness generates deterministic synthetic MCPD-style CSV data and measures the disk-backed streaming validator.

```bash
python benchmarks/run_stream_benchmark.py --rows 100000
python benchmarks/run_stream_benchmark.py --rows 1000000 --output benchmark-1m.json
```

Reported metrics include elapsed time, rows per second, Python-tracked peak memory, total issues, and duplicate issues.

The generator intentionally introduces occasional repeated accession and PUID keys so the SQLite-backed duplicate index is exercised.

Results depend on CPU, filesystem, Python version, and storage. Do not compare results from different machines as if they were directly equivalent.

## Recorded 0.4.0 baseline

Single local runs on 24 December 2026 (Python 3.12, synthetic MCPD-like data):

| Rows | Validation seconds | Rows/sec | Python-tracked peak MiB | Duplicate findings |
|---:|---:|---:|---:|---:|
| 10,000 | 0.8480 | 11,792.55 | 0.77 | 6 |
| 100,000 | 11.1397 | 8,976.87 | 0.78 | 72 |

Timings exclude data generation. Peak memory is measured by tracemalloc and
does not include SQLite, OS caches or total process RSS. These are single-run
observations, not a performance guarantee. A million-row run remains pending.
