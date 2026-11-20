import re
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


def test_the_why_page_shows_how_outfit_was_chosen(client: Client) -> None:
    response = client.get("/why")
    assert response.status_code == 200
    assert b"How it was chosen" in response.content
    assert b"Thursday 19 November" in response.content
    assert b"Cold" in response.content
    assert b"Rain likely" in response.content
    assert b"Calm" in response.content
    assert b"Steady" in response.content
    assert b"How warm does it feel?" in response.content
    assert b"Will it rain?" in response.content
    assert b"Is it windy?" in response.content
    assert b"Will it warm up much?" in response.content
    assert b"Hot" in response.content
    assert b"Warm" in response.content
    assert b"Mild" in response.content
    assert b"Cool" in response.content
    assert b"Freezing" in response.content
    assert b"Shoes: Ankle boots \xe2\x86\x92 Waterproof boots" in response.content
    assert b"Wool coat" in response.content
    assert b"Umbrella &middot; Scarf" in response.content


def test_the_why_page_untaken_answers_open(client: Client) -> None:
    response = client.get("/why")
    assert response.status_code == 200
    assert b"Mild" in response.content
    assert b"14 to 19" in response.content
    assert b"Light jacket" in response.content
    assert b"Wool coat" in response.content
    assert b"Umbrella &middot; Scarf" in response.content


def test_the_why_page_tomorrow(client: Client) -> None:
    response = client.get("/why?day=tomorrow")
    assert response.status_code == 200
    assert b"Friday 20 November" in response.content
    assert b"Rain possible" in response.content


def test_why_page_tabs_and_back_link(client: Client) -> None:
    response = client.get("/why?day=tomorrow")
    assert response.status_code == 200
    assert b'href="/why"' in response.content
    assert b'href="/why?day=tomorrow"' in response.content
    assert b'href="/?day=tomorrow"' in response.content


def test_home_page_has_why_link(client: Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert b'href="/why"' in response.content
    assert b"Cold" in response.content
    assert b"Rain likely" in response.content
    assert b"Calm" in response.content
    assert b"Steady" in response.content


def test_home_page_tomorrow_why_link(client: Client) -> None:
    response = client.get("/?day=tomorrow")
    assert response.status_code == 200
    assert b'href="/why?day=tomorrow"' in response.content


def _taken(html: str) -> list[str]:
    """Each taken answer's label and what it says, as the page shows them."""
    found = re.findall(
        r'<li class="taken">\s*<div class="lab">(.*?) <small>.*?<p class="chg">(.*?)</p>',
        html,
        re.S,
    )
    return [f"{name}: {' '.join(said.split())}" for name, said in found]


def test_the_why_page_marks_todays_path_and_what_each_answer_did(client: Client) -> None:
    html = client.get("/why").content.decode()
    path = re.search(r'<div class="path">(.*?)</div>', html, re.S)
    assert path is not None
    assert re.findall(r'<span class="chip">(.*?)</span>', path.group(1)) == [
        "Cold",
        "Rain likely",
        "Calm",
        "Steady",
    ]
    assert _taken(html) == [
        "Cold: Wool coat · Warm jumper over a long-sleeve top"
        " · Trousers, or a wool skirt with thick tights · Ankle boots · Scarf",
        "Rain likely: Shoes: Ankle boots → Waterproof boots<br>Bring: + Umbrella",
        "Calm: Nothing changes.",
        "Steady: Nothing changes.",
    ]


def test_the_why_page_opens_every_other_answer_without_javascript(client: Client) -> None:
    html = client.get("/why").content.decode()
    assert html.count("<details>") == 13 - 4
    assert "<script" not in html
    assert (
        "<summary><span>Mild <small>14 to 19°C</small></span></summary>"
        '<div class="eff">Light jacket · Long-sleeve top · Jeans or trousers'
        " · Trainers or loafers</div>"
    ) in html


def test_the_home_page_link_is_styled(client: Client) -> None:
    html = client.get("/").content.decode()
    assert "wardrobe/why.css" in html
    assert '<span class="chip">Cold</span><span class="chip">Rain likely</span>' in html


def test_why_page_no_forecast(client: Client) -> None:
    with patch("wardrobe.views.get_forecast", return_value=[]):
        response = client.get("/why")
    assert response.status_code == 200
    assert b"No forecast right now" in response.content
    assert b"Cold" not in response.content
