import json
import re
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from django.test import Client
from py_mini_racer import MiniRacer

from wardrobe import weather

EDITION = Path(__file__).parent.parent / "wardrobe" / "static" / "edition"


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


# ---------------------------------------------------------------------------
# The static edition's today page (ADR 01 items 5 to 7, M3 Decisions 5 and 6)
# ---------------------------------------------------------------------------


def _today_view(js: MiniRacer, days: str, day: str, saved: bool = False) -> dict[str, Any]:
    """``Views.todayView(RULES, <days>, day, saved)`` as plain data; ``days`` is JavaScript."""
    answer = js.eval(
        f"JSON.stringify(Views.todayView(RULES, {days}, {json.dumps(day)}, {json.dumps(saved)}))"
    )
    assert isinstance(answer, str)
    view: dict[str, Any] = json.loads(answer)
    return view


def test_the_edition_today_for_the_saved_forecast(js: MiniRacer) -> None:
    view = _today_view(js, "Wardrobe.parse(SAVED)", "today")
    assert view == {
        "forecast": True,
        "missing": False,
        "todayLink": "index.html",
        "tomorrowLink": "index.html?day=tomorrow",
        "todayTab": "on",
        "tomorrowTab": None,
        "date": "Thursday 19 November",
        "description": "Rain",
        "tempMin": "6",
        "tempMax": "10",
        "feelsMin": "4",
        "feelsMax": "9",
        "rainChance": "100",
        "rainMm": "7.4",
        "rainClass": "wet",
        "wind": "12",
        "coat": "Wool coat",
        "top": "Warm jumper over a long-sleeve top",
        "bottom": "Trousers, or a wool skirt with thick tights",
        "shoes": "Waterproof boots",
        "bring": "Umbrella · Scarf",
        "why": "Feels like 4 to 9°C, and rain is likely.",
        "whyLink": "why.html",
        "chips": [{"name": "Cold"}, {"name": "Rain likely"}, {"name": "Calm"}, {"name": "Steady"}],
    }


def test_the_edition_tomorrow_for_the_saved_forecast(js: MiniRacer) -> None:
    view = _today_view(js, "Wardrobe.parse(SAVED)", "tomorrow")
    assert view["date"] == "Friday 20 November"
    assert (view["todayTab"], view["tomorrowTab"]) == (None, "on")
    assert view["whyLink"] == "why.html?day=tomorrow"
    assert view["rainClass"] is None
    assert view["rainMm"] == "0.1"


def test_the_edition_links_keep_saved(js: MiniRacer) -> None:
    today = _today_view(js, "Wardrobe.parse(SAVED)", "today", saved=True)
    tomorrow = _today_view(js, "Wardrobe.parse(SAVED)", "tomorrow", saved=True)
    for view in (today, tomorrow):
        assert view["todayLink"] == "index.html?saved=1"
        assert view["tomorrowLink"] == "index.html?saved=1&day=tomorrow"
    assert today["whyLink"] == "why.html?saved=1"
    assert tomorrow["whyLink"] == "why.html?saved=1&day=tomorrow"


@pytest.mark.parametrize("day", ["today", "anything-else"])
def test_the_edition_anything_but_tomorrow_is_today(js: MiniRacer, day: str) -> None:
    assert _today_view(js, "Wardrobe.parse(SAVED)", day)["date"] == "Thursday 19 November"


@pytest.mark.parametrize(
    ("days", "day"),
    [("[]", "today"), ("[]", "tomorrow"), ("Wardrobe.parse(SAVED).slice(0, 1)", "tomorrow")],
)
def test_the_edition_with_no_forecast(js: MiniRacer, days: str, day: str) -> None:
    view = _today_view(js, days, day, saved=True)
    assert view == {
        "forecast": False,
        "missing": True,
        "todayLink": "index.html?saved=1",
        "tomorrowLink": "index.html?saved=1&day=tomorrow",
        "todayTab": None,
        "tomorrowTab": None,
    }


@pytest.mark.parametrize("day", ["today", "tomorrow"])
def test_the_edition_shows_what_the_django_page_shows(
    client: Client, js: MiniRacer, day: str
) -> None:
    context = client.get(f"/?day={day}").context
    view = _today_view(js, "Wardrobe.parse(SAVED)", day)
    when = context["day"]
    assert view["date"] == f"{when:%A} {when.day} {when:%B}"
    for name, key in [
        ("description", "description"),
        ("tempMin", "temp_min"),
        ("tempMax", "temp_max"),
        ("feelsMin", "feels_min"),
        ("feelsMax", "feels_max"),
        ("rainChance", "rain_chance"),
        ("rainMm", "rain_mm"),
        ("wind", "wind"),
        ("top", "top"),
        ("bottom", "bottom"),
        ("shoes", "shoes"),
        ("why", "why"),
    ]:
        assert view[name] == str(context[key]), name
    assert view["coat"] == context["coat"]
    assert view["bring"] == " · ".join(context["bring"])
    assert view["rainClass"] == ("wet" if context["rain_likely"] else None)
    assert [chip["name"] for chip in view["chips"]] == context["why_path"]


def test_the_edition_writes_numbers_as_python_does(js: MiniRacer) -> None:
    day = {
        "day": "2026-12-05",
        "code": 0,
        "tempMin": -0.4,
        "tempMax": 5.5,
        "feelsMin": 24.5,
        "feelsMax": 25.5,
        "rainMm": 0,
        "rainChance": 0,
        "windMax": 12.5,
    }
    view = _today_view(js, json.dumps([day]), "today")
    assert view["date"] == "Saturday 5 December"
    assert (view["tempMin"], view["tempMax"]) == ("0", "6")
    assert (view["feelsMin"], view["feelsMax"]) == ("24", "26")
    assert view["rainMm"] == "0.0"
    assert view["wind"] == "12"
    assert view["rainClass"] is None
    assert (view["coat"], view["bring"]) == (None, None)


def _why_view(js: MiniRacer, days: str, day: str, saved: bool = False) -> dict[str, Any]:
    """``Views.whyView(RULES, <days>, day, saved)`` as plain data; ``days`` is JavaScript."""
    answer = js.eval(
        f"JSON.stringify(Views.whyView(RULES, {days}, {json.dumps(day)}, {json.dumps(saved)}))"
    )
    assert isinstance(answer, str)
    view: dict[str, Any] = json.loads(answer)
    return view


def test_the_edition_why_for_the_saved_forecast(js: MiniRacer) -> None:
    view = _why_view(js, "Wardrobe.parse(SAVED)", "today")
    assert view["forecast"] is True
    assert view["missing"] is False
    assert view["date"] == "Thursday 19 November"
    assert view["todayTab"] == "on"
    assert view["tomorrowTab"] is None
    assert view["backLink"] == "index.html"
    assert view["path"] == [
        {"text": "Cold", "sep": False},
        {"text": "Rain likely", "sep": True},
        {"text": "Calm", "sep": True},
        {"text": "Steady", "sep": True},
    ]
    assert [step["question"] for step in view["steps"]] == [
        "How warm does it feel?",
        "Will it rain?",
        "Is it windy?",
        "Will it warm up much?",
    ]
    assert [step["dot"] for step in view["steps"]] == ["1", "2", "3", "4"]
    assert [len(step["branches"]) for step in view["steps"]] == [6, 3, 2, 2]
    assert view["steps"][1]["branches"][0]["says"] == [
        {"text": "Shoes: Ankle boots \u2192 Waterproof boots", "sep": False},
        {"text": "Bring: + Umbrella", "sep": True},
    ]
    assert view["coat"] == "Wool coat"
    assert view["top"] == "Warm jumper over a long-sleeve top"
    assert view["bottom"] == "Trousers, or a wool skirt with thick tights"
    assert view["shoes"] == "Waterproof boots"
    assert view["bring"] == "Umbrella \u00b7 Scarf"


def test_the_edition_why_untaken_answers(js: MiniRacer) -> None:
    view = _why_view(js, "Wardrobe.parse(SAVED)", "today")
    step0 = view["steps"][0]
    mild = [b for b in step0["branches"] if b["name"] == "Mild"][0]
    assert (
        mild["gives"]
        == "Light jacket \u00b7 Long-sleeve top \u00b7 Jeans or trousers \u00b7 Trainers or loafers"
    )
    assert (mild["taken"], mild["untaken"], mild["says"]) == (None, True, [])
    assert mild["test"] == "14 to 19\u00b0C"
    step1 = view["steps"][1]
    possible = [b for b in step1["branches"] if b["name"] == "Rain possible"][0]
    assert possible["gives"] == "Bring a small umbrella, just in case."
    assert possible["taken"] is None
    assert view["coat"] == "Wool coat"
    assert view["bring"] == "Umbrella \u00b7 Scarf"


def test_the_edition_why_tomorrow(js: MiniRacer) -> None:
    view = _why_view(js, "Wardrobe.parse(SAVED)", "tomorrow")
    assert view["date"] == "Friday 20 November"
    assert (view["todayTab"], view["tomorrowTab"]) == (None, "on")
    assert view["backLink"] == "index.html?day=tomorrow"
    assert view["tomorrowLink"] == "why.html?day=tomorrow"
    step1 = view["steps"][1]
    possible = [b for b in step1["branches"] if b["name"] == "Rain possible"][0]
    assert (possible["taken"], possible["untaken"]) == ("taken", False)


def test_the_edition_why_taken_answer_with_no_change_says_what_django_says(js: MiniRacer) -> None:
    """Tomorrow: Cold, Rain possible, Calm, Steady. With no change, the first step's answer
    gives the band's clothes and the others "Nothing changes.", as the Django template does."""
    steps = _why_view(js, "Wardrobe.parse(SAVED)", "tomorrow")["steps"]
    says = [[b["says"] for b in step["branches"] if b["taken"]] for step in steps]
    assert says == [
        [
            [
                {
                    "text": "Wool coat · Warm jumper over a long-sleeve top"
                    " · Trousers, or a wool skirt with thick tights"
                    " · Ankle boots · Scarf",
                    "sep": False,
                }
            ]
        ],
        [[{"text": "Bring: + A small umbrella, just in case", "sep": False}]],
        [[{"text": "Nothing changes.", "sep": False}]],
        [[{"text": "Nothing changes.", "sep": False}]],
    ]


@pytest.mark.parametrize("day", ["today", "tomorrow"])
def test_the_edition_why_shows_what_the_django_page_shows(
    client: Client, js: MiniRacer, day: str
) -> None:
    context = client.get(f"/why?day={day}").context
    view = _why_view(js, "Wardrobe.parse(SAVED)", day)
    for step, js_step in zip(context["steps"], view["steps"], strict=True):
        assert (js_step["question"], js_step["reading"]) == (step.question, step.reading)
        for branch, js_branch in zip(step.branches, js_step["branches"], strict=True):
            assert (js_branch["name"], js_branch["test"], js_branch["gives"]) == (
                branch.name,
                branch.test,
                branch.gives,
            )
            assert js_branch["taken"] == ("taken" if branch.taken else None)
    for name in ["coat", "top", "bottom", "shoes"]:
        assert view[name] == context[name], name
    assert view["bring"] == " · ".join(context["bring"])


def test_the_edition_why_links_keep_saved(js: MiniRacer) -> None:
    today = _why_view(js, "Wardrobe.parse(SAVED)", "today", saved=True)
    tomorrow = _why_view(js, "Wardrobe.parse(SAVED)", "tomorrow", saved=True)
    assert today["todayLink"] == "why.html?saved=1"
    assert today["tomorrowLink"] == "why.html?saved=1&day=tomorrow"
    assert tomorrow["todayLink"] == "why.html?saved=1"
    assert tomorrow["tomorrowLink"] == "why.html?saved=1&day=tomorrow"
    assert today["backLink"] == "index.html?saved=1"
    assert tomorrow["backLink"] == "index.html?saved=1&day=tomorrow"


@pytest.mark.parametrize("day", ["today", "anything-else"])
def test_the_edition_why_anything_but_tomorrow_is_today(js: MiniRacer, day: str) -> None:
    assert _why_view(js, "Wardrobe.parse(SAVED)", day)["date"] == "Thursday 19 November"


@pytest.mark.parametrize(
    ("days", "day"),
    [("[]", "today"), ("[]", "tomorrow"), ("Wardrobe.parse(SAVED).slice(0, 1)", "tomorrow")],
)
def test_the_edition_why_with_no_forecast(js: MiniRacer, days: str, day: str) -> None:
    view = _why_view(js, days, day, saved=True)
    assert view == {
        "forecast": False,
        "missing": True,
        "todayLink": "why.html?saved=1",
        "tomorrowLink": "why.html?saved=1&day=tomorrow",
        "todayTab": None,
        "tomorrowTab": None,
    }


def _served(client: Client, path: str) -> str:
    response = client.get(path)
    assert response.status_code == 200
    body = b"".join(response.streaming_content)  # type: ignore[attr-defined]
    response.close()
    return body.decode()


def test_the_edition_today_page_is_served_with_no_inline_script(client: Client) -> None:
    html = _served(client, "/static/edition/index.html")
    assert re.findall(r"<script[^>]*>", html) == [
        '<script src="rules.js">',
        '<script src="views.js">',
        '<script src="main.js">',
    ]
    assert not re.search(r"<script[^>]*>[^<]", html)
    assert not re.search(r"\son\w+=", html)
    assert (
        '<meta http-equiv="Content-Security-Policy" content="default-src \'self\';'
        " connect-src 'self' https://api.open-meteo.com\">"
    ) in html
    assert 'href="../wardrobe/today.css"' in html
    assert 'href="../wardrobe/why.css"' in html


def test_the_edition_today_page_has_the_django_pages_slots(client: Client) -> None:
    html = _served(client, "/static/edition/index.html")
    assert '<body data-view="todayView">' in html
    for name in ["date", "description", "coat", "top", "bottom", "shoes", "bring", "why"]:
        assert f'data-text="{name}"' in html, name
    for name in ["todayLink", "tomorrowLink", "whyLink"]:
        assert f'data-href="{name}"' in html, name
    assert '<template data-list="chips">' in html
    assert "No forecast right now" in html
    assert "Weather data by Open-Meteo.com" in html


def test_the_edition_script_fills_in_text_only(client: Client) -> None:
    main = _served(client, "/static/edition/main.js")
    assert "innerHTML" not in main
    assert "outerHTML" not in main
    assert "insertAdjacentHTML" not in main
    assert "textContent" in main
    # Each page's own view, by its <body data-view> (bug: why.html drew todayView).
    assert 'dataset.view === "whyView" ? Views.whyView : Views.todayView' in main


def test_the_edition_why_page_is_served_with_no_inline_script(client: Client) -> None:
    html = _served(client, "/static/edition/why.html")
    assert re.findall(r"<script[^>]*>", html) == [
        '<script src="rules.js">',
        '<script src="views.js">',
        '<script src="main.js">',
    ]
    assert not re.search(r"<script[^>]*>[^<]", html)
    assert not re.search(r"\son\w+=", html)
    assert (
        '<meta http-equiv="Content-Security-Policy" content="default-src \'self\';'
        " connect-src 'self' https://api.open-meteo.com\">"
    ) in html
    assert 'href="../wardrobe/today.css"' in html
    assert 'href="../wardrobe/why.css"' in html


def test_the_edition_why_page_has_the_django_pages_slots(client: Client) -> None:
    html = _served(client, "/static/edition/why.html")
    assert '<body data-view="whyView">' in html
    for name in ["date", "coat", "top", "bottom", "shoes", "bring", "question", "reading", "gives"]:
        assert f'data-text="{name}"' in html, name
    for name in ["todayLink", "tomorrowLink", "backLink"]:
        assert f'data-href="{name}"' in html, name
    for name in ["path", "steps", "branches", "says"]:
        assert f'<template data-list="{name}">' in html, name
    # Every data-show names a key the view gives (bug: "!taken" never showed an answer).
    shows = set(re.findall(r'data-show="([^"]*)"', html))
    assert shows == {"forecast", "missing", "sep", "taken", "untaken", "coat", "bring"}
    assert "No forecast right now" in html
    assert "Weather data by Open-Meteo.com" in html
    assert "How it was chosen" in html


# ---------------------------------------------------------------------------
# GitHub Pages (ADR 01 items 2, 6 and 8)
# ---------------------------------------------------------------------------

STATIC = EDITION.parent
PAGES = Path(__file__).parent.parent / ".github" / "workflows" / "pages.yml"


def test_the_site_address_opens_the_edition() -> None:
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    assert '<meta http-equiv="refresh" content="0; url=edition/index.html">' in html
    assert "<script" not in html


def test_pages_publishes_the_static_folder_only_with_no_secret() -> None:
    workflow = PAGES.read_text(encoding="utf-8")
    assert re.findall(r"^\s+branches: \[(.*)\]$", workflow, re.M) == ["main"]
    assert "workflow_dispatch:" in workflow
    assert re.findall(r"uses: (\S+)", workflow) == [
        "actions/checkout@v5",
        "actions/configure-pages@v5",
        "actions/upload-pages-artifact@v4",
        "actions/deploy-pages@v4",
    ]
    assert re.findall(r"^\s+path: (.*)$", workflow, re.M) == ["wardrobe/static"]
    permissions = re.search(r"^permissions:\n((?:  .*\n)+)", workflow, re.M)
    assert permissions is not None
    assert permissions.group(1).split() == [
        "contents:",
        "read",
        "pages:",
        "write",
        "id-token:",
        "write",
    ]
    assert "secrets." not in workflow
    assert "run:" not in workflow


def test_the_edition_asks_open_meteo_as_the_django_app_does() -> None:
    main = (EDITION / "main.js").read_text(encoding="utf-8")
    assert json.dumps(weather.URL) in main
    assert 'redirect: "error"' in main
    assert '"saved-forecast.json"' in main
    assert '"../rules.json"' in main
