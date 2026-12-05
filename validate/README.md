# validate

- `validate_ext.py <run_name> <out.json>`: recomputes D, both intervals and every count from the raw scores and the parquet without importing the producer code, checks the seal and membership, and confirms that planted corruptions are rejected. About 3.5 minutes on CPU.
- `compare_rerun.py <original_run> <rerun_name> "<command>"`: compares a clean rerun with the original under the PROTOCOL.md tolerance and writes `results/rerun.json` once.
