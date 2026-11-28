import os
import subprocess
import sys
from pathlib import Path

import pytest
from jose import jwt

from config import get_jwt_secret

BACKEND = Path(__file__).resolve().parents[1]
LEGACY_DEFAULT = "caw-ops-intelligence-secret-key-2024"


def test_missing_secret_fails_with_clear_message():
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY não está definida"):
        get_jwt_secret({})


@pytest.mark.parametrize("value", ["", "   ", None])
def test_empty_secret_fails(value):
    env = {} if value is None else {"JWT_SECRET_KEY": value}
    with pytest.raises(RuntimeError, match="não está definida"):
        get_jwt_secret(env)


def test_legacy_default_is_rejected():
    with pytest.raises(RuntimeError, match="valor antigo"):
        get_jwt_secret({"JWT_SECRET_KEY": LEGACY_DEFAULT})


def test_short_secret_is_rejected():
    with pytest.raises(RuntimeError, match="curta demais"):
        get_jwt_secret({"JWT_SECRET_KEY": "curta"})


def test_good_secret_is_returned_stripped():
    secret = "a" * 40
    assert get_jwt_secret({"JWT_SECRET_KEY": f"  {secret}\n"}) == secret


def _import_auth(extra_env):
    env = {k: v for k, v in os.environ.items() if k != "JWT_SECRET_KEY"}
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-c", "import routes.auth"],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
    )


def test_app_does_not_start_without_secret():
    result = _import_auth({})
    assert result.returncode != 0
    assert "JWT_SECRET_KEY não está definida" in result.stderr


def test_app_does_not_start_with_legacy_default():
    result = _import_auth({"JWT_SECRET_KEY": LEGACY_DEFAULT})
    assert result.returncode != 0
    assert "valor antigo" in result.stderr


def test_app_starts_with_good_secret():
    result = _import_auth({"JWT_SECRET_KEY": "b" * 48})
    assert result.returncode == 0, result.stderr


def test_token_roundtrip_and_forged_token_rejected():
    from routes import auth

    token = auth.create_access_token({"sub": "admin", "role": "admin"})
    assert auth.verify_token(token)["sub"] == "admin"

    forged = jwt.encode({"sub": "admin", "role": "admin"}, LEGACY_DEFAULT, algorithm="HS256")
    assert auth.verify_token(forged) is None
