# Benchmarks

The benchmark harness generates deterministic synthetic MCPD-style CSV data and measures the disk-backed streaming validator.

```bash
python benchmarks/run_stream_benchmark.py --rows 100000
python benchmarks/run_stream_benchmark.py --rows 1000000 --output benchmark-1m.json
```

Reported metrics include elapsed time, rows per second, Python-tracked peak memory, total issues, and duplicate issues.

The generator intentionally introduces occasional repeated accession and PUID keys so the SQLite-backed duplicate index is exercised.

Results depend on CPU, filesystem, Python version, and storage. Do not compare results from different machines as if they were directly equivalent.
