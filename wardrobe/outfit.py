"""Outfit picker for today's London weather by plain rules (M1 Decision 3).

No AI, no web, no database: a pure function ``suggest(weather) -> Outfit``, and
``explain(weather) -> list[Step]`` (M2 Decision 2), which shows the same rules
as four questions. Both read ``BANDS`` and the constants below, so they can't drift.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .weather import DayWeather

# Dressing temperature (°C, halfway between the day's feels-like min and max)
# at or above which each band starts.
HOT = 24
WARM = 19
MILD = 14
COOL = 9
COLD = 4

RAIN_LIKELY_CHANCE = 50  # %
RAIN_LIKELY_MM = 1.0
RAIN_POSSIBLE_CHANCE = 25  # %
WINDY_KMH = 40
BIG_SWING = 8  # ° between feels-like min and max

UMBRELLA = "Umbrella"
HOOD = "A hooded raincoat: too windy for an umbrella"
SMALL_UMBRELLA = "A small umbrella, just in case"
LAYER = "A layer you can take off"
RAINCOAT = "Light raincoat"
RAIN_SHOES = "Waterproof boots"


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


BANDS: tuple[Band, ...] = (
    Band(
        "Hot",
        "24°C and above",
        HOT,
        None,
        "Light top or vest",
        "Summer dress, or linen trousers",
        "Sandals",
        (),
    ),
    Band(
        "Warm",
        "19 to 24°C",
        WARM,
        None,
        "T-shirt or blouse",
        "Skirt, or light trousers",
        "Trainers or flats",
        (),
    ),
    Band(
        "Mild",
        "14 to 19°C",
        MILD,
        "Light jacket",
        "Long-sleeve top",
        "Jeans or trousers",
        "Trainers or loafers",
        (),
    ),
    Band(
        "Cool",
        "9 to 14°C",
        COOL,
        "Trench coat",
        "Knit jumper",
        "Jeans or trousers",
        "Ankle boots",
        (),
    ),
    Band(
        "Cold",
        "4 to 9°C",
        COLD,
        "Wool coat",
        "Warm jumper over a long-sleeve top",
        "Trousers, or a wool skirt with thick tights",
        "Ankle boots",
        ("Scarf",),
    ),
    Band(
        "Freezing",
        "under 4°C",
        float("-inf"),
        "Padded coat",
        "Thermal layer and a thick jumper",
        "Lined trousers, or a wool skirt with thick tights",
        "Warm boots",
        ("Scarf", "Gloves", "Hat"),
    ),
)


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
    name: str  # "Cold", "Rain likely", "Calm", "Steady"
    test: str  # "4 to 9°C", "50% or more, or 1 mm or more", "under 40 km/h", "under 8°"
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
                f"Bring an umbrella. Under {WARM}°C, waterproof boots;"
                f" from {MILD}°C, a light raincoat.",
                likely,
            ),
            Branch(
                "Rain possible",
                f"{RAIN_POSSIBLE_CHANCE}% or more",
                "Bring a small umbrella, just in case.",
                possible,
            ),
            Branch("Dry", f"under {RAIN_POSSIBLE_CHANCE}%", "Nothing changes.", dry),
        ],
        changes=changes,
    )


def _wind_step(weather: DayWeather) -> Step:
    windy = _is_windy(weather)
    return Step(
        question="Is it windy?",
        reading=f"{round(weather.wind_max)} km/h",
        branches=[
            Branch(
                "Windy",
                f"{WINDY_KMH} km/h or more",
                "With rain likely, a hooded raincoat instead of an umbrella. Dry, nothing changes.",
                windy,
            ),
            Branch("Calm", f"under {WINDY_KMH} km/h", "Nothing changes.", not windy),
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
            Branch("Big swing", f"{BIG_SWING}° or more", "Bring a layer you can take off.", big),
            Branch("Steady", f"under {BIG_SWING}°", "Nothing changes.", not big),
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
