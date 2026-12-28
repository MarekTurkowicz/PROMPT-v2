import os
import subprocess
import sys
from pathlib import Path


def test_settings_import_when_no_smtp_variables_are_set() -> None:
    env = {key: value for key, value in os.environ.items() if not key.startswith("EMAIL_")}
    # empty values win over .env, the same as an unset variable passed through docker compose
    env |= dict.fromkeys(("EMAIL_BACKEND", "EMAIL_PORT", "EMAIL_USE_TLS", "FRONTEND_URL"), "")
    code = (
        "from core import settings as s;"
        "print(s.EMAIL_ENABLED, s.MAILERS['default']['BACKEND'], s.FRONTEND_URL)"
    )

    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parents[2],
        env=env | {"EMAIL_ENABLED": ""},
        capture_output=True,
        text=True,
        check=True,
    )

    assert result.stdout.startswith("False django.core.mail.backends.console.EmailBackend http://localhost:")
