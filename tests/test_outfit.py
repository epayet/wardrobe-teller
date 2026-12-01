"""Tests for the outfit rules (M1 Decision 3).

Each band is tested at its edge boundaries; rain, wind, swing, bring order,
and the ``why`` description are all verified.
"""

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from py_mini_racer import MiniRacer

from wardrobe import outfit
from wardrobe.outfit import Step, explain, is_rain_likely, suggest
from wardrobe.weather import DayWeather, get_forecast

RULES_JSON = Path(outfit.__file__).parent / "static" / "rules.json"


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


# ---------------------------------------------------------------------------
# explain() (M2 Decision 2)
# ---------------------------------------------------------------------------


def _taken(step: Step) -> str:
    (name,) = [b.name for b in step.branches if b.taken]
    return name


def _saved_day(index: int) -> DayWeather:
    """19 Nov (0) or 20 Nov (1) from the saved forecast, as the page will read it."""
    return get_forecast()[index]


def test_explain_19_nov_from_the_saved_forecast() -> None:
    steps = explain(_saved_day(0))
    assert [_taken(s) for s in steps] == ["Cold", "Rain likely", "Calm", "Steady"]
    assert [s.reading for s in steps] == [
        "6.5°C, halfway between feels like 4 and 9°C",
        "100% chance, 7.4 mm",
        "12 km/h",
        "Feels like 4 to 9°C: 4.5° apart",
    ]
    assert [s.changes for s in steps] == [
        [],
        ["Shoes: Ankle boots → Waterproof boots", "Bring: + Umbrella"],
        [],
        [],
    ]


def test_explain_20_nov_from_the_saved_forecast() -> None:
    steps = explain(_saved_day(1))
    assert [_taken(s) for s in steps] == ["Cold", "Rain possible", "Calm", "Steady"]
    assert [s.changes for s in steps] == [
        [],
        ["Bring: + A small umbrella, just in case"],
        [],
        [],
    ]


def test_explain_asks_four_questions_with_every_answer_in_order() -> None:
    steps = explain(_day())
    assert [(s.question, [b.name for b in s.branches]) for s in steps] == [
        ("How warm does it feel?", ["Hot", "Warm", "Mild", "Cool", "Cold", "Freezing"]),
        ("Will it rain?", ["Rain likely", "Rain possible", "Dry"]),
        ("Is it windy?", ["Windy", "Calm"]),
        ("Will it warm up much?", ["Big swing", "Steady"]),
    ]


def test_explain_branch_tests_and_gives_are_the_cards_words() -> None:
    steps = explain(_day())
    assert [b.test for s in steps for b in s.branches] == [
        "24°C and above",
        "19 to 24°C",
        "14 to 19°C",
        "9 to 14°C",
        "4 to 9°C",
        "under 4°C",
        "50% or more, or 1 mm or more",
        "25% or more",
        "under 25%",
        "40 km/h or more",
        "under 40 km/h",
        "8° or more",
        "under 8°",
    ]
    assert [b.gives for b in steps[0].branches] == [
        "Light top or vest · Summer dress, or linen trousers · Sandals",
        "T-shirt or blouse · Skirt, or light trousers · Trainers or flats",
        "Light jacket · Long-sleeve top · Jeans or trousers · Trainers or loafers",
        "Trench coat · Knit jumper · Jeans or trousers · Ankle boots",
        "Wool coat · Warm jumper over a long-sleeve top"
        " · Trousers, or a wool skirt with thick tights · Ankle boots · Scarf",
        "Padded coat · Thermal layer and a thick jumper"
        " · Lined trousers, or a wool skirt with thick tights · Warm boots · Scarf · Gloves · Hat",
    ]
    assert [b.gives for s in steps[1:] for b in s.branches] == [
        "Bring an umbrella. Under 19°C, waterproof boots; from 14°C, a light raincoat.",
        "Bring a small umbrella, just in case.",
        "Nothing changes.",
        "With rain likely, a hooded raincoat instead of an umbrella. Dry, nothing changes.",
        "Nothing changes.",
        "Bring a layer you can take off.",
        "Nothing changes.",
    ]


@pytest.mark.parametrize(
    ("day", "taken"),
    [
        (_day(feels_min=30.0, feels_max=30.0, rain_chance=24), ["Hot", "Dry", "Calm", "Steady"]),
        (
            _day(feels_min=2.0, feels_max=10.0, rain_chance=0, rain_mm=1.0, wind_max=40.0),
            ["Cold", "Rain likely", "Windy", "Big swing"],
        ),
        (
            _day(feels_min=-3.0, feels_max=1.0, rain_chance=25),
            ["Freezing", "Rain possible", "Calm", "Steady"],
        ),
    ],
)
def test_each_step_takes_exactly_one_answer(day: DayWeather, taken: list[str]) -> None:
    assert [_taken(s) for s in explain(day)] == taken


def test_explain_warm_with_rain_likely_brings_a_raincoat() -> None:
    steps = explain(_day(feels_min=22.0, feels_max=22.0, rain_chance=60))
    assert steps[1].changes == ["Coat: none → Light raincoat", "Bring: + Umbrella"]
    assert steps[2].changes == []


def test_explain_windy_with_rain_likely_swaps_the_umbrella_in_the_wind_step() -> None:
    steps = explain(_day(feels_min=16.0, feels_max=16.0, rain_chance=60, wind_max=45.0))
    assert steps[1].changes == [
        "Coat: Light jacket → Light raincoat",
        "Shoes: Trainers or loafers → Waterproof boots",
        "Bring: + Umbrella",
    ]
    assert steps[2].changes == ["Bring: Umbrella → A hooded raincoat: too windy for an umbrella"]


def test_explain_windy_and_dry_changes_nothing() -> None:
    steps = explain(_day(feels_min=11.0, feels_max=11.0, rain_chance=0, wind_max=50.0))
    assert _taken(steps[2]) == "Windy"
    assert [s.changes for s in steps] == [[], [], [], []]


def test_explain_big_swing_adds_only_the_layer() -> None:
    steps = explain(_day(feels_min=2.0, feels_max=10.0, rain_chance=60))
    assert steps[3].changes == ["Bring: + A layer you can take off"]
    assert steps[1].changes == ["Shoes: Ankle boots → Waterproof boots", "Bring: + Umbrella"]


@pytest.mark.parametrize("dressing", [24.0, 23.9, 19.0, 18.9, 14.0, 13.9, 9.0, 8.9, 4.0, 3.9])
def test_explain_band_gives_what_suggest_picks_before_rain(dressing: float) -> None:
    dry = _day(feels_min=dressing, feels_max=dressing)
    wet = _day(feels_min=dressing, feels_max=dressing, rain_chance=100)
    outfit = suggest(dry)
    picked = [outfit.coat] if outfit.coat else []
    expected = " · ".join([*picked, outfit.top, outfit.bottom, outfit.shoes, *outfit.bring])
    for day in (dry, wet):
        (band,) = [b for b in explain(day)[0].branches if b.taken]
        assert band.gives == expected


# ---------------------------------------------------------------------------
# The rules' values in rules.json, and rules.js giving the same answers (ADR 01 items 3, 4)
# ---------------------------------------------------------------------------


def _words(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [word for item in value.values() for word in _words(item)]
    if isinstance(value, list):
        return [word for item in value for word in _words(item)]
    return []


def test_every_band_item_and_sentence_is_in_rules_json_and_not_in_the_code() -> None:
    rules = json.loads(RULES_JSON.read_text(encoding="utf-8"))
    assert set(rules) == {"bands", "thresholds", "items", "gives"}
    source = Path(outfit.__file__).read_text(encoding="utf-8")
    words = _words(rules)
    assert "Wool coat" in words and "Nothing changes." in words
    for word in words:
        assert f'"{word}"' not in source, word


def _camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(part.title() for part in rest)


def _js_day(day: DayWeather) -> dict[str, Any]:
    """A DayWeather as rules.js takes it (M3 Decision 3)."""
    return {_camel(k): v.isoformat() if k == "day" else v for k, v in asdict(day).items()}


def _in_js(js: MiniRacer, call: str, days: list[DayWeather]) -> list[Any]:
    """``Wardrobe.<call>(RULES, day)`` for each day, as plain data."""
    payload = json.dumps([_js_day(day) for day in days])
    answer = js.eval(f"JSON.stringify({payload}.map(day => Wardrobe.{call}(RULES, day)))")
    assert isinstance(answer, str)
    result: list[Any] = json.loads(answer)
    return result


# Every band, each band edge exactly and just under it.
DRESSINGS = [30.0, 24.0, 23.9, 19.0, 18.9, 14.0, 13.9, 9.0, 8.9, 4.0, 3.9, -5.0]
# (chance, mm): likely by chance, likely by mm, each threshold exactly and just under it, dry.
RAINS = [(50, 0.0), (49, 0.9), (0, 1.0), (25, 0.0), (24, 0.0), (0, 0.0), (100, 7.4)]
WINDS = [40.0, 39.9, 0.0]
# The swing between feels-like min and max: big at 8 exactly, steady just under and at none.
SWINGS = [8.0, 7.9, 0.0]

GRID = [
    _day(
        feels_min=dressing - swing / 2,
        feels_max=dressing + swing / 2,
        rain_chance=chance,
        rain_mm=mm,
        wind_max=wind,
    )
    for dressing in DRESSINGS
    for chance, mm in RAINS
    for wind in WINDS
    for swing in SWINGS
]

# Python's rounding, not JavaScript's (M3 Decision 4): round() halves to even, _one_decimal
# halves up from the forecast's own digits, and :.1f halves to even on exact halves.
HALVES = [
    _day(feels_min=4.5, feels_max=4.5),
    _day(feels_min=3.5, feels_max=5.5),
    _day(feels_min=-4.5, feels_max=-4.5),
    _day(feels_min=-3.5, feels_max=-2.5),
    _day(feels_min=4.2, feels_max=8.7),
    _day(feels_min=-8.7, feels_max=-4.2),
    _day(feels_min=-0.1, feels_max=0.02),
    _day(feels_min=0.05, feels_max=0.15),
    _day(rain_chance=30, rain_mm=0.25),
    _day(rain_chance=30, rain_mm=0.75),
    _day(rain_chance=30, rain_mm=0.35),
    _day(rain_chance=30, rain_mm=0.05),
    _day(wind_max=12.5),
    _day(wind_max=13.5),
    _day(wind_max=39.5),
]


def _cases() -> list[DayWeather]:
    return [*GRID, *HALVES, *get_forecast()]


def test_the_grid_reaches_every_answer() -> None:
    taken = {(s.question, b.name) for d in GRID for s in explain(d) for b in s.branches if b.taken}
    every = {(s.question, b.name) for s in explain(_day()) for b in s.branches}
    assert taken == every


def test_suggest_is_the_same_in_javascript(js: MiniRacer) -> None:
    days = _cases()
    for day, answer in zip(days, _in_js(js, "suggest", days), strict=True):
        assert answer == asdict(suggest(day)), day


def test_explain_is_the_same_in_javascript(js: MiniRacer) -> None:
    days = _cases()
    for day, answer in zip(days, _in_js(js, "explain", days), strict=True):
        assert answer == [asdict(step) for step in explain(day)], day


@pytest.mark.parametrize(
    ("day", "why", "readings"),
    [
        (
            _day(feels_min=4.5, feels_max=4.5),
            "Feels like 4°C.",
            ["4.5°C, halfway between feels like 4°C", "0% chance, 0.0 mm", "0 km/h"],
        ),
        (
            _day(feels_min=4.2, feels_max=8.7, rain_mm=0.25),
            "Feels like 4 to 9°C.",
            ["6.5°C, halfway between feels like 4 and 9°C", "0% chance, 0.2 mm", "0 km/h"],
        ),
    ],
)
def test_javascript_rounds_halves_as_python_does(
    js: MiniRacer, day: DayWeather, why: str, readings: list[str]
) -> None:
    (outfit_js,) = _in_js(js, "suggest", [day])
    (steps_js,) = _in_js(js, "explain", [day])
    assert outfit_js["why"] == why
    assert [step["reading"] for step in steps_js[:3]] == readings
