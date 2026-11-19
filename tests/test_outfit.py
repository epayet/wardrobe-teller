"""Tests for the outfit rules (M1 Decision 3).

Each band is tested at its edge boundaries; rain, wind, swing, bring order,
and the ``why`` description are all verified.
"""

from datetime import date

import pytest

from wardrobe.outfit import is_rain_likely, suggest
from wardrobe.weather import DayWeather


def _day(
    feels_min: float = 10.0,
    feels_max: float = 15.0,
    rain_chance: int = 0,
    rain_mm: float = 0.0,
    wind_max: float = 0.0,
) -> DayWeather:
    return DayWeather(
        day=date(2026, 11, 19),
        code=0,
        temp_min=feels_min,
        temp_max=feels_max,
        feels_min=feels_min,
        feels_max=feels_max,
        rain_mm=rain_mm,
        rain_chance=rain_chance,
        wind_max=wind_max,
    )


# ---------------------------------------------------------------------------
# Band edges
# ---------------------------------------------------------------------------


class TestBandEdges:
    """Each band at its exact boundary value."""

    def test_hot_dressing_24(self) -> None:
        w = _day(feels_min=24.0, feels_max=24.0)
        o = suggest(w)
        assert o.coat is None
        assert o.top == "Light top or vest"
        assert o.bottom == "Summer dress, or linen trousers"
        assert o.shoes == "Sandals"
        assert o.bring == []

    def test_warm_dressing_23_9(self) -> None:
        w = _day(feels_min=23.8, feels_max=24.0)
        o = suggest(w)
        assert o.coat is None
        assert o.top == "T-shirt or blouse"
        assert o.bottom == "Skirt, or light trousers"
        assert o.shoes == "Trainers or flats"
        assert o.bring == []

    def test_warm_dressing_19(self) -> None:
        w = _day(feels_min=19.0, feels_max=19.0)
        o = suggest(w)
        assert o.coat is None
        assert o.top == "T-shirt or blouse"
        assert o.bottom == "Skirt, or light trousers"
        assert o.shoes == "Trainers or flats"
        assert o.bring == []

    def test_mild_dressing_14(self) -> None:
        w = _day(feels_min=14.0, feels_max=14.0)
        o = suggest(w)
        assert o.coat == "Light jacket"
        assert o.top == "Long-sleeve top"
        assert o.bottom == "Jeans or trousers"
        assert o.shoes == "Trainers or loafers"
        assert o.bring == []

    def test_cool_dressing_9(self) -> None:
        w = _day(feels_min=9.0, feels_max=9.0)
        o = suggest(w)
        assert o.coat == "Trench coat"
        assert o.top == "Knit jumper"
        assert o.bottom == "Jeans or trousers"
        assert o.shoes == "Ankle boots"
        assert o.bring == []

    def test_cold_dressing_4(self) -> None:
        w = _day(feels_min=4.0, feels_max=4.0)
        o = suggest(w)
        assert o.coat == "Wool coat"
        assert o.top == "Warm jumper over a long-sleeve top"
        assert o.bottom == "Trousers, or a wool skirt with thick tights"
        assert o.shoes == "Ankle boots"
        assert o.bring == ["Scarf"]

    def test_freezing_dressing_minus_5(self) -> None:
        w = _day(feels_min=-7.0, feels_max=5.0)
        o = suggest(w)
        assert o.coat == "Padded coat"
        assert o.top == "Thermal layer and a thick jumper"
        assert o.bottom == "Lined trousers, or a wool skirt with thick tights"
        assert o.shoes == "Warm boots"
        assert o.bring == ["Scarf", "Gloves", "Hat", "A layer you can take off"]


@pytest.mark.parametrize(
    ("dressing", "coat"),
    [
        (18.9, "Light jacket"),
        (13.9, "Trench coat"),
        (8.9, "Wool coat"),
        (3.9, "Padded coat"),
    ],
)
def test_just_under_a_band_edge_is_the_band_below(dressing: float, coat: str) -> None:
    assert suggest(_day(feels_min=dressing, feels_max=dressing)).coat == coat


@pytest.mark.parametrize(
    ("rain_chance", "rain_mm", "bring"),
    [
        (50, 0.0, ["Umbrella"]),
        (49, 0.0, ["A small umbrella, just in case"]),
        (49, 0.9, ["A small umbrella, just in case"]),
        (25, 0.0, ["A small umbrella, just in case"]),
        (24, 0.0, []),
        (0, 1.0, ["Umbrella"]),
    ],
)
def test_rain_at_its_thresholds(rain_chance: int, rain_mm: float, bring: list[str]) -> None:
    day = _day(feels_min=11.0, feels_max=11.0, rain_chance=rain_chance, rain_mm=rain_mm)
    assert suggest(day).bring == bring


@pytest.mark.parametrize(
    ("rain_chance", "rain_mm", "likely"),
    [(50, 0.0, True), (49, 0.9, False), (0, 1.0, True), (100, 7.4, True), (27, 0.1, False)],
)
def test_is_rain_likely_at_its_thresholds(rain_chance: int, rain_mm: float, likely: bool) -> None:
    day = _day(feels_min=11.0, feels_max=11.0, rain_chance=rain_chance, rain_mm=rain_mm)
    assert is_rain_likely(day) is likely


def test_wind_just_under_40_keeps_the_umbrella() -> None:
    day = _day(feels_min=11.0, feels_max=11.0, rain_chance=60, wind_max=39.9)
    outfit = suggest(day)
    assert outfit.bring == ["Umbrella"]
    assert not outfit.why.endswith(" Windy too.")


def test_why_with_one_temperature_says_it_once() -> None:
    assert suggest(_day(feels_min=10.8, feels_max=11.2)).why == "Feels like 11°C."


# ---------------------------------------------------------------------------
# Rain likely
# ---------------------------------------------------------------------------


class TestRainLikely:
    """rain_chance >= 50  or  rain_mm >= 1.0  →  umbrella / raincoat / boots."""

    def test_rain_likely_hot_coat_becomes_raincoat(self) -> None:
        w = _day(feels_min=24.0, feels_max=24.0, rain_chance=60)
        o = suggest(w)
        assert o.coat == "Light raincoat"
        assert o.bring == ["Umbrella"]

    def test_rain_likely_mild_coat_becomes_raincoat(self) -> None:
        w = _day(feels_min=16.0, feels_max=16.0, rain_chance=60)
        o = suggest(w)
        assert o.coat == "Light raincoat"
        assert o.shoes == "Waterproof boots"
        assert o.bring == ["Umbrella"]

    def test_rain_likely_cold_shoes_become_boots(self) -> None:
        w = _day(feels_min=6.0, feels_max=6.0, rain_chance=60)
        o = suggest(w)
        assert o.coat == "Wool coat"
        assert o.shoes == "Waterproof boots"
        assert o.bring == ["Umbrella", "Scarf"]

    def test_rain_mm_1_0_triggers_rain(self) -> None:
        w = _day(feels_min=16.0, feels_max=16.0, rain_chance=10, rain_mm=1.0)
        o = suggest(w)
        assert o.coat == "Light raincoat"
        assert o.shoes == "Waterproof boots"
        assert "Umbrella" in o.bring


# ---------------------------------------------------------------------------
# Rain possible
# ---------------------------------------------------------------------------


class TestRainPossible:
    """25 <= rain_chance < 50  and  rain_mm < 1.0  →  small umbrella only."""

    def test_rain_possible_bring_small_umbrella(self) -> None:
        w = _day(feels_min=11.0, feels_max=11.0, rain_chance=30)
        o = suggest(w)
        assert o.bring == ["A small umbrella, just in case"]
        assert o.coat == "Trench coat"
        assert o.shoes == "Ankle boots"


# ---------------------------------------------------------------------------
# Windy + rain likely
# ---------------------------------------------------------------------------


class TestWindyRain:
    """wind >= 40 km/h with rain likely → hooded raincoat instead of umbrella."""

    def test_windy_rain_likely_hooded_raincoat(self) -> None:
        w = _day(feels_min=16.0, feels_max=16.0, rain_chance=60, wind_max=40.0)
        o = suggest(w)
        assert "A hooded raincoat: too windy for an umbrella" in o.bring
        assert "Umbrella" not in o.bring
        assert o.coat == "Light raincoat"
        assert o.shoes == "Waterproof boots"

    def test_windy_dry_no_clothing_change(self) -> None:
        w = _day(feels_min=11.0, feels_max=11.0, rain_chance=0, wind_max=50.0)
        o = suggest(w)
        assert o.coat == "Trench coat"
        assert o.shoes == "Ankle boots"
        assert o.bring == []


# ---------------------------------------------------------------------------
# Big swing
# ---------------------------------------------------------------------------


class TestBigSwing:
    """feels_max - feels_min >= 8  →  layer."""

    def test_swing_8_celsius_bring_layer(self) -> None:
        w = _day(feels_min=7.0, feels_max=15.0, rain_chance=0)
        o = suggest(w)
        assert "A layer you can take off" in o.bring
        assert o.bring == ["A layer you can take off"]

    def test_swing_7_no_layer(self) -> None:
        w = _day(feels_min=7.5, feels_max=14.5, rain_chance=0)
        o = suggest(w)
        assert "A layer you can take off" not in o.bring


# ---------------------------------------------------------------------------
# Bring order
# ---------------------------------------------------------------------------


class TestBringOrder:
    """Umbrella / hood first, then band items, then layer."""

    def test_umbrella_first_then_band_then_layer(self) -> None:
        w = _day(feels_min=2.0, feels_max=10.0, rain_chance=60)
        o = suggest(w)
        assert o.bring[0] == "Umbrella"
        assert o.bring[1] == "Scarf"
        assert o.bring[2] == "A layer you can take off"

    def test_hooded_raincoat_first_then_band_then_layer(self) -> None:
        w = _day(feels_min=2.0, feels_max=10.0, rain_chance=60, wind_max=45.0)
        o = suggest(w)
        assert o.bring[0] == "A hooded raincoat: too windy for an umbrella"
        assert o.bring[1] == "Scarf"
        assert o.bring[2] == "A layer you can take off"


# ---------------------------------------------------------------------------
# Why description
# ---------------------------------------------------------------------------


class TestWhyDescription:
    """The ``why`` string format from the spec."""

    def test_why_rain_likely_100_percent(self) -> None:
        w = _day(feels_min=4.2, feels_max=8.7, rain_chance=100)
        o = suggest(w)
        assert o.why == "Feels like 4 to 9°C, and rain is likely."

    def test_why_rain_chance_27(self) -> None:
        w = _day(feels_min=3.7, feels_max=6.5, rain_chance=27)
        o = suggest(w)
        assert o.why == "Feels like 4 to 6°C, with a chance of rain."

    def test_why_dry_ends_dot(self) -> None:
        w = _day(feels_min=12.0, feels_max=15.0, rain_chance=0)
        o = suggest(w)
        assert o.why == "Feels like 12 to 15°C."

    def test_why_windy_appends(self) -> None:
        w = _day(feels_min=11.0, feels_max=11.0, rain_chance=60, wind_max=45.0)
        o = suggest(w)
        assert o.why.endswith(" Windy too.")
