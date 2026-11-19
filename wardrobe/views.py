from django.http import HttpRequest, HttpResponse
from django.template.response import TemplateResponse

from wardrobe.outfit import suggest
from wardrobe.weather import DayWeather, describe, get_forecast


def home(request: HttpRequest) -> HttpResponse:
    """Today's London weather and the outfit for it."""
    forecast = get_forecast()
    if not forecast:
        return TemplateResponse(
            request,
            "wardrobe/today.html",
            {"forecast": None},
        )
    day: DayWeather = forecast[0]
    outfit = suggest(day)
    return TemplateResponse(
        request,
        "wardrobe/today.html",
        {
            "forecast": day,
            "day": day.day,
            "description": describe(day.code),
            "temp_min": round(day.temp_min),
            "temp_max": round(day.temp_max),
            "feels_min": round(day.feels_min),
            "feels_max": round(day.feels_max),
            "rain_chance": day.rain_chance,
            "rain_mm": day.rain_mm,
            "wind": round(day.wind_max),
            "coat": outfit.coat,
            "top": outfit.top,
            "bottom": outfit.bottom,
            "shoes": outfit.shoes,
            "bring": outfit.bring,
            "why": outfit.why,
        },
    )
