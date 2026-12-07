import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(PKG, "scripts", "run_extension.py")


def test_runner_checks_seal_and_refuses_overwrite():
    src = open(RUNNER).read()
    assert "integrity.check_seal(PKG)" in src
    assert "refusing to overwrite" in src
    assert "integrity.open_new(OUT)" in src and "integrity.open_new(RUN)" in src
    assert src.index("check_seal") < src.index("extension.evaluate")


def test_runner_uses_only_evaluation_seeds():
    src = open(RUNNER).read()
    assert "SEEDS = [0, 1, 2]" in src
    for dev in ("1000", "1001", "1002"):
        assert dev not in src


def test_runner_refuses_without_seal(tmp_path):
    if os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        return
    proc = subprocess.run([sys.executable, RUNNER], capture_output=True, text=True)
    assert proc.returncode != 0
