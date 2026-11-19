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
    day_index = 0
    show_tomorrow = False
    if request.GET.get("day") == "tomorrow":
        if len(forecast) > 1:
            day_index = 1
            show_tomorrow = True
        else:
            return TemplateResponse(
                request,
                "wardrobe/today.html",
                {"forecast": None},
            )
    day: DayWeather = forecast[day_index]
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
            "rain_likely": day.rain_chance >= 50 or day.rain_mm >= 1.0,
            "wind": round(day.wind_max),
            "coat": outfit.coat,
            "top": outfit.top,
            "bottom": outfit.bottom,
            "shoes": outfit.shoes,
            "bring": outfit.bring,
            "why": outfit.why,
            "active_tab": "tomorrow" if show_tomorrow else "today",
        },
    )
