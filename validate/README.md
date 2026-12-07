# validate

validate_extension.py recomputes every reported number from results/extension/output.json using only the Python standard library, checks the seal, receipt and dataset hash, and runs 5 corruption tests. `python3 -B validate/validate_extension.py` prints the record; `--write` saves it to results/extension-validation.json.
