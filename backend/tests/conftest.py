import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    """Fresh database and no real AI calls in tests."""
    monkeypatch.setenv("SKILLFORGE_DB", str(tmp_path / "test.db"))
    monkeypatch.setenv("GEMINI_API_KEY", "")
