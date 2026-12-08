"""
Unit tests for the Fernet key cache in fields.py (issue #40).

Deriving the encryption key runs PBKDF2 with 100,000 iterations. Its inputs
are constant, so the key must be derived once per SECRET_KEY instead of on
every encrypt/decrypt call.
"""

import base64
import hashlib
import os
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

# ---------------------------------------------------------------------------
# Minimal Django bootstrap — stub out netbox modules so the plugin package can
# be imported without a full NetBox installation (same pattern as the other
# standalone tests).
# ---------------------------------------------------------------------------
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests._minimal_settings")

if "tests._minimal_settings" not in sys.modules:
    settings_mod = ModuleType("tests._minimal_settings")
    settings_mod.DEBUG = True  # type: ignore[attr-defined]
    settings_mod.USE_I18N = False  # type: ignore[attr-defined]
    settings_mod.INSTALLED_APPS = [  # type: ignore[attr-defined]
        "django.contrib.contenttypes",
        "django.contrib.auth",
    ]
    settings_mod.DATABASES = {  # type: ignore[attr-defined]
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
    settings_mod.DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"  # type: ignore[attr-defined]
    sys.modules["tests._minimal_settings"] = settings_mod

for mod_name in ("netbox", "netbox.plugins"):
    if mod_name not in sys.modules:
        sys.modules[mod_name] = ModuleType(mod_name)

if not hasattr(sys.modules["netbox.plugins"], "PluginConfig"):
    sys.modules["netbox.plugins"].PluginConfig = type("PluginConfig", (), {})  # type: ignore[attr-defined]

import django  # noqa: E402

django.setup()

import pytest  # noqa: E402
from cryptography.fernet import Fernet  # noqa: E402

from netbox_zabbix_sync_plugin import fields  # noqa: E402


@pytest.fixture(autouse=True)
def _clear_fernet_cache():
    """Start every test with an empty cache so call counts are predictable."""
    fields._fernet_for.cache_clear()
    yield
    fields._fernet_for.cache_clear()


def _secret_key(value: str):
    """Make fields.py see ``value`` as Django's SECRET_KEY."""
    return patch.object(fields, "settings", SimpleNamespace(SECRET_KEY=value))


def test_pbkdf2_runs_once_per_secret_key():
    with (
        _secret_key("test-secret-a"),
        patch.object(fields.hashlib, "pbkdf2_hmac", wraps=hashlib.pbkdf2_hmac) as pbkdf2,
    ):
        for i in range(5):
            token = fields.encrypt_value(f"value-{i}")
            assert fields.decrypt_value(token) == f"value-{i}"

    assert pbkdf2.call_count == 1


def test_changing_secret_key_derives_a_new_key():
    with patch.object(fields.hashlib, "pbkdf2_hmac", wraps=hashlib.pbkdf2_hmac) as pbkdf2:
        with _secret_key("test-secret-a"):
            token_a = fields.encrypt_value("hello")
        with _secret_key("test-secret-b"):
            # A different key must not reuse the cached Fernet of the first one.
            assert fields.decrypt_value(token_a) == ""

    assert pbkdf2.call_count == 2


def test_existing_ciphertext_still_decrypts():
    """Values encrypted before the cache existed must still be readable."""
    secret = "test-secret-a"
    dk = hashlib.pbkdf2_hmac("sha256", secret.encode(), b"netbox-zabbix-sync-plugin", 100_000)
    legacy_token = Fernet(base64.urlsafe_b64encode(dk)).encrypt(b"stored-before-cache").decode()

    with _secret_key(secret):
        assert fields.decrypt_value(legacy_token) == "stored-before-cache"
