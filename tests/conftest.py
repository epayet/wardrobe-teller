from collections.abc import Iterator
from pathlib import Path

import pytest
from py_mini_racer import MiniRacer

SAVED_FORECAST = Path(__file__).parent / "fixtures" / "open_meteo_london.json"
STATIC = Path(__file__).parent.parent / "wardrobe" / "static"


@pytest.fixture(autouse=True)
def saved_forecast(monkeypatch: pytest.MonkeyPatch) -> Path:
    """Every test reads the saved Open-Meteo answer, so none can reach the web (M1 Decision 2)."""
    monkeypatch.setenv("WARDROBE_WEATHER_FILE", str(SAVED_FORECAST))
    return SAVED_FORECAST


@pytest.fixture(scope="session")
def js() -> Iterator[MiniRacer]:
    """The edition's scripts in V8, as the browser loads them, with ``RULES`` the parsed
    ``rules.json`` (ADR 01 item 4): ``Wardrobe`` is ``rules.js``."""
    with MiniRacer() as context:
        context.eval(f"globalThis.RULES = {(STATIC / 'rules.json').read_text(encoding='utf-8')};")
        context.eval((STATIC / "edition" / "rules.js").read_text(encoding="utf-8"))
        yield context
