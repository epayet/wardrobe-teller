"""Outfit picker for today's London weather by plain rules (M1 Decision 3).

No AI, no web, no database: a pure function ``suggest(weather) -> Outfit``, and
``explain(weather) -> list[Step]`` (M2 Decision 2), which shows the same rules
as four questions. Both read ``BANDS`` and the constants below, so they can't drift.

The values (bands, thresholds, items, sentences) live in ``static/rules.json``, which the
static edition's ``rules.js`` reads too (ADR 01 item 3); this module keeps the logic.
"""

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from .weather import DayWeather

_RULES: dict[str, Any] = json.loads(
    (Path(__file__).parent / "static" / "rules.json").read_text(encoding="utf-8")
)

_THRESHOLDS: dict[str, Any] = _RULES["thresholds"]
RAIN_LIKELY_CHANCE: int = _THRESHOLDS["rain_likely_chance"]  # %
RAIN_LIKELY_MM: float = _THRESHOLDS["rain_likely_mm"]
RAIN_POSSIBLE_CHANCE: int = _THRESHOLDS["rain_possible_chance"]  # %
WINDY_KMH: float = _THRESHOLDS["windy_kmh"]
BIG_SWING: float = _THRESHOLDS["big_swing"]  # ° between feels-like min and max

_ITEMS: dict[str, str] = _RULES["items"]
UMBRELLA = _ITEMS["umbrella"]
HOOD = _ITEMS["hood"]
SMALL_UMBRELLA = _ITEMS["small_umbrella"]
LAYER = _ITEMS["layer"]
RAINCOAT = _ITEMS["raincoat"]
RAIN_SHOES = _ITEMS["rain_shoes"]

_GIVES: dict[str, str] = _RULES["gives"]


@dataclass(frozen=True)
class Band:
    name: str
    test: str
    lowest: float  # the dressing temperature it starts at
    coat: str | None  # None means no coat needed
    top: str
    bottom: str
    shoes: str
    bring: tuple[str, ...]

    @property
    def gives(self) -> str:
        items = [self.coat] if self.coat else []
        return " · ".join([*items, self.top, self.bottom, self.shoes, *self.bring])


BANDS: tuple[Band, ...] = tuple(
    Band(
        name=band["name"],
        test=band["test"],
        # The last band has no lowest: everything colder falls in it.
        lowest=float("-inf") if band["lowest"] is None else band["lowest"],
        coat=band["coat"],
        top=band["top"],
        bottom=band["bottom"],
        shoes=band["shoes"],
        bring=tuple(band["bring"]),
    )
    for band in _RULES["bands"]
)

# Dressing temperature (°C, halfway between the day's feels-like min and max)
# at or above which each band starts, warmest first.
HOT, WARM, MILD, COOL, COLD = [band.lowest for band in BANDS[:-1]]


@dataclass(frozen=True)
class Outfit:
    coat: str | None  # None means no coat needed
    top: str
    bottom: str
    shoes: str
    bring: list[str]  # umbrella or hood first, then band items, then layer
    why: str


@dataclass(frozen=True)
class Branch:
    name: str  # a band's name, or an answer: "Rain likely", "Calm", "Steady"
    test: str  # a band's test, or from the thresholds: "50% or more, or 1 mm or more"
    gives: str  # what this answer gives, in words
    taken: bool


@dataclass(frozen=True)
class Step:
    question: str  # "How warm does it feel?", "Will it rain?", ...
    reading: str  # the day's value
    branches: list[Branch]  # in the order drawn; exactly one taken
    changes: list[str]  # what the taken answer changed that day


def is_rain_likely(weather: DayWeather) -> bool:
    """Rain is likely at a 50% chance or 1 mm (Decision 3)."""
    return weather.rain_chance >= RAIN_LIKELY_CHANCE or weather.rain_mm >= RAIN_LIKELY_MM


def _is_rain_possible(weather: DayWeather) -> bool:
    return weather.rain_chance >= RAIN_POSSIBLE_CHANCE and not is_rain_likely(weather)


def _is_windy(weather: DayWeather) -> bool:
    return weather.wind_max >= WINDY_KMH


def _is_big_swing(weather: DayWeather) -> bool:
    return weather.feels_max - weather.feels_min >= BIG_SWING


def _dressing(weather: DayWeather) -> float:
    return (weather.feels_min + weather.feels_max) / 2


def _band(dressing: float) -> Band:
    return next(band for band in BANDS if dressing >= band.lowest)


def _in_rain(band: Band, dressing: float) -> tuple[str | None, str]:
    """The coat and shoes when rain is likely: a raincoat from Mild, boots under Warm."""
    coat = RAINCOAT if dressing >= MILD else band.coat
    shoes = RAIN_SHOES if dressing < WARM else band.shoes
    return coat, shoes


def suggest(weather: DayWeather) -> Outfit:
    """Pick a womenswear outfit for *weather* by plain rules."""
    dressing = _dressing(weather)
    band = _band(dressing)
    coat, shoes = band.coat, band.shoes
    rain_likely = is_rain_likely(weather)
    rain_possible = _is_rain_possible(weather)
    windy = _is_windy(weather)

    bring: list[str] = []
    if rain_likely:
        bring.append(HOOD if windy else UMBRELLA)
        coat, shoes = _in_rain(band, dressing)
    elif rain_possible:
        bring.append(SMALL_UMBRELLA)
    bring.extend(band.bring)
    if _is_big_swing(weather):
        bring.append(LAYER)

    f_min = round(weather.feels_min)
    f_max = round(weather.feels_max)
    parts = [f"Feels like {f_min}°C"] if f_min == f_max else [f"Feels like {f_min} to {f_max}°C"]

    if rain_likely:
        parts.append(", and rain is likely.")
    elif rain_possible:
        parts.append(", with a chance of rain.")
    else:
        parts.append(".")

    if windy:
        parts.append(" Windy too.")

    return Outfit(
        coat=coat,
        top=band.top,
        bottom=band.bottom,
        shoes=shoes,
        bring=bring,
        why="".join(parts),
    )


def _one_decimal(value: Decimal) -> str:
    """Half up, so 6.45 reads 6.5 (``round()`` would give 6.4)."""
    return str(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _feels(weather: DayWeather) -> str:
    f_min = round(weather.feels_min)
    f_max = round(weather.feels_max)
    return f"{f_min}°C" if f_min == f_max else f"{f_min} to {f_max}°C"


def _band_step(weather: DayWeather, band: Band) -> Step:
    # Decimal from the forecast's own digits, so 4.2 and 8.7 give 6.45 exactly.
    feels_min, feels_max = Decimal(str(weather.feels_min)), Decimal(str(weather.feels_max))
    f_min, f_max = round(weather.feels_min), round(weather.feels_max)
    between = f"{f_min}°C" if f_min == f_max else f"{f_min} and {f_max}°C"
    dressing = _one_decimal((feels_min + feels_max) / 2)
    return Step(
        question="How warm does it feel?",
        reading=f"{dressing}°C, halfway between feels like {between}",
        branches=[Branch(b.name, b.test, b.gives, b is band) for b in BANDS],
        changes=[],
    )


def _rain_step(weather: DayWeather, band: Band, dressing: float) -> Step:
    likely = is_rain_likely(weather)
    possible = _is_rain_possible(weather)
    dry = not (likely or possible)
    changes: list[str] = []
    if likely:
        coat, shoes = _in_rain(band, dressing)
        if coat != band.coat:
            changes.append(f"Coat: {band.coat or 'none'} → {coat}")
        if shoes != band.shoes:
            changes.append(f"Shoes: {band.shoes} → {shoes}")
        changes.append(f"Bring: + {UMBRELLA}")
    elif possible:
        changes.append(f"Bring: + {SMALL_UMBRELLA}")
    return Step(
        question="Will it rain?",
        reading=f"{weather.rain_chance}% chance, {weather.rain_mm:.1f} mm",
        branches=[
            Branch(
                "Rain likely",
                f"{RAIN_LIKELY_CHANCE}% or more, or {RAIN_LIKELY_MM:g} mm or more",
                _GIVES["rain_likely"].format(warm=WARM, mild=MILD),
                likely,
            ),
            Branch(
                "Rain possible",
                f"{RAIN_POSSIBLE_CHANCE}% or more",
                _GIVES["rain_possible"],
                possible,
            ),
            Branch("Dry", f"under {RAIN_POSSIBLE_CHANCE}%", _GIVES["nothing"], dry),
        ],
        changes=changes,
    )


def _wind_step(weather: DayWeather) -> Step:
    windy = _is_windy(weather)
    return Step(
        question="Is it windy?",
        reading=f"{round(weather.wind_max)} km/h",
        branches=[
            Branch("Windy", f"{WINDY_KMH} km/h or more", _GIVES["windy"], windy),
            Branch("Calm", f"under {WINDY_KMH} km/h", _GIVES["nothing"], not windy),
        ],
        changes=[f"Bring: {UMBRELLA} → {HOOD}"] if windy and is_rain_likely(weather) else [],
    )


def _swing_step(weather: DayWeather) -> Step:
    big = _is_big_swing(weather)
    apart = Decimal(str(weather.feels_max)) - Decimal(str(weather.feels_min))
    return Step(
        question="Will it warm up much?",
        reading=f"Feels like {_feels(weather)}: {_one_decimal(apart)}° apart",
        branches=[
            Branch("Big swing", f"{BIG_SWING}° or more", _GIVES["big_swing"], big),
            Branch("Steady", f"under {BIG_SWING}°", _GIVES["nothing"], not big),
        ],
        changes=[f"Bring: + {LAYER}"] if big else [],
    )


def explain(weather: DayWeather) -> list[Step]:
    """The four questions the rules ask, every answer, and the one *weather* took."""
    dressing = _dressing(weather)
    band = _band(dressing)
    return [
        _band_step(weather, band),
        _rain_step(weather, band, dressing),
        _wind_step(weather),
        _swing_step(weather),
    ]
