"""Outfit picker for today's London weather by plain rules (M1 Decision 3).

No AI, no web, no database: a pure function ``suggest(weather) -> Outfit``.
"""

from dataclasses import dataclass

from .weather import DayWeather


@dataclass(frozen=True)
class Outfit:
    coat: str | None  # None means no coat needed
    top: str
    bottom: str
    shoes: str
    bring: list[str]  # umbrella or hood first, then band items, then layer
    why: str


def is_rain_likely(weather: DayWeather) -> bool:
    """Rain is likely at a 50% chance or 1 mm (Decision 3)."""
    return weather.rain_chance >= 50 or weather.rain_mm >= 1.0


def suggest(weather: DayWeather) -> Outfit:
    """Pick a womenswear outfit for *weather* by plain rules."""
    dressing = (weather.feels_min + weather.feels_max) / 2

    # --- pick the band ---------------------------------------------------
    band_bring: list[str] = []
    if dressing >= 24:
        coat, top, bottom, shoes, band_bring = (
            None,
            "Light top or vest",
            "Summer dress, or linen trousers",
            "Sandals",
            [],
        )
    elif dressing >= 19:
        coat, top, bottom, shoes, band_bring = (
            None,
            "T-shirt or blouse",
            "Skirt, or light trousers",
            "Trainers or flats",
            [],
        )
    elif dressing >= 14:
        coat, top, bottom, shoes, band_bring = (
            "Light jacket",
            "Long-sleeve top",
            "Jeans or trousers",
            "Trainers or loafers",
            [],
        )
    elif dressing >= 9:
        coat, top, bottom, shoes, band_bring = (
            "Trench coat",
            "Knit jumper",
            "Jeans or trousers",
            "Ankle boots",
            [],
        )
    elif dressing >= 4:
        coat, top, bottom, shoes, band_bring = (
            "Wool coat",
            "Warm jumper over a long-sleeve top",
            "Trousers, or a wool skirt with thick tights",
            "Ankle boots",
            ["Scarf"],
        )
    else:
        coat, top, bottom, shoes, band_bring = (
            "Padded coat",
            "Thermal layer and a thick jumper",
            "Lined trousers, or a wool skirt with thick tights",
            "Warm boots",
            ["Scarf", "Gloves", "Hat"],
        )

    # --- rain rules ------------------------------------------------------
    rain_likely = is_rain_likely(weather)
    rain_possible = weather.rain_chance >= 25 and not rain_likely
    windy = weather.wind_max >= 40

    bring: list[str] = []
    if rain_likely:
        if windy:
            bring.append("A hooded raincoat: too windy for an umbrella")
        else:
            bring.append("Umbrella")
        if dressing < 19:
            shoes = "Waterproof boots"
        if dressing >= 14:
            coat = "Light raincoat"
    elif rain_possible:
        bring.append("A small umbrella, just in case")

    # --- wind rule (dry only, no extra clothing) -------------------------

    # --- big swing -------------------------------------------------------
    layer: str | None = None
    if weather.feels_max - weather.feels_min >= 8:
        layer = "A layer you can take off"

    # --- assemble bring list ---------------------------------------------
    bring.extend(band_bring)
    if layer is not None:
        bring.append(layer)

    # --- why -------------------------------------------------------------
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

    return Outfit(coat=coat, top=top, bottom=bottom, shoes=shoes, bring=bring, why="".join(parts))
