# scripts

- baseline_dev.py: development baseline on seeds 1000 to 1002 (attempts 1 to 3 are in results/).
- dev_power.py: power check on the development seeds.
- run_extension.py: the sealed evaluation runner; stops if a sealed file changed or results exist.
- receipt_run.py: wraps run_extension.py and writes results/receipts/extension-eval.json.gz.
- rerun_clean.py: clean rerun into results/rerun/ and comparison with the first run; refuses to overwrite.

Run from the package folder with environment/.venv/bin/python (see environment/README.md).
