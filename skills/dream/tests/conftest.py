import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pytest


@pytest.fixture(autouse=True)
def _private_config(tmp_path, monkeypatch):
    """No test reads or writes the owner's real ~/.foreman/config.json."""
    monkeypatch.setenv("FOREMAN_CONFIG", str(tmp_path / "foreman-config.json"))
