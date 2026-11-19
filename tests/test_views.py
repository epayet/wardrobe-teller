from unittest.mock import patch

from django.test import Client


def test_the_home_page_shows_weather_and_outfit(client: Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert b"Thursday 19 November" in response.content
    assert b"Rain" in response.content
    assert b"6&ndash;10&deg;C" in response.content
    assert b"feels like 4&ndash;9&deg;C" in response.content
    assert b'class="wet">rain 100% &middot; 7.4 mm</li>' in response.content
    assert b"wind 12 km/h" in response.content
    assert b"Wear" in response.content
    assert b"Wool coat" in response.content
    assert b"Warm jumper over a long-sleeve top" in response.content
    assert b"Trousers, or a wool skirt with thick tights" in response.content
    assert b"Waterproof boots" in response.content
    assert b"Umbrella &middot; Scarf" in response.content
    assert "Feels like 4 to 9\u00b0C, and rain is likely.".encode() in response.content
    assert b"Weather data by Open-Meteo.com" in response.content
    assert b"wardrobe-teller is set up" not in response.content


def test_the_home_page_when_no_forecast(client: Client) -> None:
    with patch("wardrobe.views.get_forecast", return_value=[]):
        response = client.get("/")
    assert response.status_code == 200
    assert b"No forecast right now" in response.content
    assert (
        b"Couldn't get today's weather for London. Try again in a few minutes." in response.content
    )
    assert b"Wear" not in response.content
    assert b"Weather data by Open-Meteo.com" in response.content


def test_the_home_page_with_day_param_else_shows_today(client: Client) -> None:
    response = client.get("/?day=anything-else")
    assert response.status_code == 200
    assert b"Thursday 19 November" in response.content
    assert b"Today" in response.content
    assert b'href="/"' in response.content


def test_the_home_page_with_tomorrow_tab(client: Client) -> None:
    response = client.get("/?day=tomorrow")
    assert response.status_code == 200
    assert b"Friday 20 November" in response.content
    assert b"Drizzle" in response.content
    assert b"5&ndash;9&deg;C" in response.content
    assert b"feels like 4&ndash;6&deg;C" in response.content
    assert b"rain 27% &middot; 0.1 mm</li>" in response.content
    assert b'<li class="wet">' not in response.content
    assert b"Ankle boots" in response.content
    assert b"Scarf" in response.content
    assert b"umbrella" in response.content.lower()
    assert b"Tomorrow" in response.content
    assert b"Today" in response.content


def test_the_home_page_tomorrow_with_single_day_forecast(client: Client) -> None:
    from datetime import date

    from wardrobe.weather import DayWeather

    one_day = [
        DayWeather(
            day=date(2026, 11, 19),
            code=0,
            temp_min=5.0,
            temp_max=10.0,
            feels_min=3.0,
            feels_max=8.0,
            rain_mm=0.0,
            rain_chance=0,
            wind_max=5.0,
        )
    ]
    with patch("wardrobe.views.get_forecast", return_value=one_day):
        response = client.get("/?day=tomorrow")
    assert response.status_code == 200
    assert b"No forecast right now" in response.content
