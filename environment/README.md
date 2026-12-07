# Environment

Fresh machine setup, CPU only, no GPU or Docker.

1. Install uv (https://docs.astral.sh/uv/).
2. Put the LIBSVM mushrooms file at `../../cache/datasets/libsvm/mushrooms` relative to the package root (download from https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/mushrooms and check sha256 f39a4eb628dc61a7d43760815b061c9e497aa728ce1ad8bde57a09ef6043b538).
3. From this folder: `uv sync`, then `uv run --project . pytest -q ../tests`.
4. Development baseline: `.venv/bin/python ../scripts/baseline_dev.py inf <new-output-name>.json`.
5. Sealed evaluation (only after the seal in results/freeze.json): `.venv/bin/python ../scripts/run_extension.py`. It stops if any sealed file changed or if results already exist.

Pins: pyproject.toml and uv.lock. Python 3.13.14 was used.
