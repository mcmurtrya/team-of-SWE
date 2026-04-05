import os

import pytest

from team_cursor.settings import clear_settings_cache

os.environ.setdefault("API_KEY", "test-api-key")


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    clear_settings_cache()
    yield
    clear_settings_cache()
