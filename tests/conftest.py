from pathlib import Path

import pytest

SAVED_FORECAST = Path(__file__).parent / "fixtures" / "open_meteo_london.json"


@pytest.fixture(autouse=True)
def saved_forecast(monkeypatch: pytest.MonkeyPatch) -> Path:
    """Every test reads the saved Open-Meteo answer, so none can reach the web (M1 Decision 2)."""
    monkeypatch.setenv("WARDROBE_WEATHER_FILE", str(SAVED_FORECAST))
    return SAVED_FORECAST
