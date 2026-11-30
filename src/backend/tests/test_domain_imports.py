"""The domain must be pure Python: importing it must not load any framework."""

import subprocess
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]

# Runs in a fresh interpreter: other tests in this session do import FastAPI
CHECK = """
import sys
import app.domain.assignment, app.domain.errors, app.domain.game
import app.domain.participant, app.domain.recipient_chooser, app.domain.removal_risk
loaded = [m for m in ("fastapi", "sqlalchemy", "starlette") if m in sys.modules]
assert not loaded, loaded
"""


def test_domain_imports_no_framework_when_loaded_alone():
    result = subprocess.run(
        [sys.executable, "-c", CHECK], cwd=BACKEND_ROOT, capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
