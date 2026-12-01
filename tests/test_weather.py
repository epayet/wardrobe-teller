import json
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from datetime import date
from email.message import Message
from pathlib import Path
from types import TracebackType
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from django.core.cache import cache
from py_mini_racer import JSEvalException, MiniRacer

from wardrobe import weather
from wardrobe.weather import DayWeather, describe, get_forecast

SAVED = Path(__file__).parent / "fixtures" / "open_meteo_london.json"

TODAY = DayWeather(
    day=date(2026, 11, 19),
    code=63,
    temp_min=6.3,
    temp_max=10.3,
    feels_min=4.2,
    feels_max=8.7,
    rain_mm=7.4,
    rain_chance=100,
    wind_max=11.9,
)
TOMORROW = DayWeather(
    day=date(2026, 11, 20),
    code=51,
    temp_min=5.1,
    temp_max=9.4,
    feels_min=3.7,
    feels_max=6.5,
    rain_mm=0.1,
    rain_chance=27,
    wind_max=14.8,
)


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.body = body
        self.status = status

    def read(self, amount: int = -1) -> bytes:
        return self.body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        return None


class FakeWeb:
    """Stands in for the network: records each request and answers with the next reply."""

    def __init__(self) -> None:
        self.requests: list[tuple[str, float]] = []
        self.reply: FakeResponse | BaseException = FakeResponse(SAVED.read_bytes())

    def open(self, url: str, timeout: float) -> FakeResponse:
        self.requests.append((url, timeout))
        if isinstance(self.reply, BaseException):
            raise self.reply
        return self.reply


@pytest.fixture(autouse=True)
def fresh_cache() -> Iterator[None]:
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch) -> FakeWeb:
    """The web path: no saved file, and the network faked."""
    monkeypatch.delenv("WARDROBE_WEATHER_FILE")
    fake = FakeWeb()
    monkeypatch.setattr(weather, "_open", fake.open)
    return fake


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """A clock the cache reads: move it on by changing now[0]."""
    now = [time.time()]
    monkeypatch.setattr(time, "time", lambda: now[0])
    return now


def saved_answer() -> dict[str, Any]:
    answer: dict[str, Any] = json.loads(SAVED.read_text(encoding="utf-8"))
    return answer


# The saved answer


def test_the_saved_answer_gives_today_then_tomorrow() -> None:
    assert get_forecast() == [TODAY, TOMORROW]


def test_the_saved_answer_is_read_without_the_web(monkeypatch: pytest.MonkeyPatch) -> None:
    def no_web(url: str, timeout: float) -> FakeResponse:
        raise AssertionError("the web was called")

    monkeypatch.setattr(weather, "_open", no_web)
    assert get_forecast() == [TODAY, TOMORROW]


def test_every_test_reads_the_saved_answer() -> None:
    import os

    assert os.environ["WARDROBE_WEATHER_FILE"] == str(SAVED)


def test_a_saved_answer_is_not_kept(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    saved = tmp_path / "answer.json"
    saved.write_bytes(SAVED.read_bytes())
    monkeypatch.setenv("WARDROBE_WEATHER_FILE", str(saved))
    assert get_forecast() == [TODAY, TOMORROW]
    saved.write_text("not json", encoding="utf-8")
    assert get_forecast() == []


def test_a_missing_saved_file_gives_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("WARDROBE_WEATHER_FILE", str(tmp_path / "nowhere.json"))
    assert get_forecast() == []


def test_a_null_in_a_day_gives_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    answer = saved_answer()
    answer["daily"]["precipitation_probability_max"][1] = None
    saved = tmp_path / "answer.json"
    saved.write_text(json.dumps(answer), encoding="utf-8")
    monkeypatch.setenv("WARDROBE_WEATHER_FILE", str(saved))
    assert get_forecast() == []


# From the web


def test_one_request_with_the_decided_url_and_fields(web: FakeWeb) -> None:
    assert get_forecast() == [TODAY, TOMORROW]
    assert len(web.requests) == 1
    url, timeout = web.requests[0]
    parts = urlsplit(url)
    assert (parts.scheme, parts.netloc, parts.path) == (
        "https",
        "api.open-meteo.com",
        "/v1/forecast",
    )
    query = {name: values[0] for name, values in parse_qs(parts.query).items()}
    assert query == {
        "latitude": "51.5072",
        "longitude": "-0.1276",
        "timezone": "Europe/London",
        "forecast_days": "2",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
        "apparent_temperature_max,apparent_temperature_min,precipitation_sum,"
        "precipitation_probability_max,wind_speed_10m_max",
    }
    assert timeout == 5


def test_a_second_call_within_the_hour_makes_no_request(web: FakeWeb, clock: list[float]) -> None:
    get_forecast()
    clock[0] += 59 * 60
    assert get_forecast() == [TODAY, TOMORROW]
    assert len(web.requests) == 1


def test_after_an_hour_it_asks_again(web: FakeWeb, clock: list[float]) -> None:
    get_forecast()
    clock[0] += 60 * 60 + 1
    assert get_forecast() == [TODAY, TOMORROW]
    assert len(web.requests) == 2


@pytest.mark.parametrize(
    "reply",
    [
        urllib.error.URLError("no network"),
        TimeoutError("timed out"),
        TimeoutError("timed out"),
        ConnectionResetError("reset"),
        urllib.error.HTTPError("https://api.open-meteo.com", 500, "Server Error", Message(), None),
        FakeResponse(b"{}", status=204),
        FakeResponse(b"not json"),
        FakeResponse(b"[1, 2]"),
        FakeResponse(b'{"daily": {"time": ["2026-11-19"]}}'),
    ],
    ids=[
        "network",
        "timeout",
        "socket-timeout",
        "reset",
        "http-500",
        "not-200",
        "bad-json",
        "not-an-object",
        "missing-fields",
    ],
)
def test_a_failure_gives_nothing_and_is_not_kept(
    web: FakeWeb, reply: FakeResponse | BaseException
) -> None:
    web.reply = reply
    assert get_forecast() == []
    web.reply = FakeResponse(SAVED.read_bytes())
    assert get_forecast() == [TODAY, TOMORROW]
    assert len(web.requests) == 2


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("weather_code", None),
        ("temperature_2m_min", None),
        ("wind_speed_10m_max", None),
        ("temperature_2m_max", "warm"),
        ("weather_code", True),
    ],
)
def test_a_bad_value_gives_nothing(web: FakeWeb, field: str, value: object) -> None:
    answer = saved_answer()
    answer["daily"][field][0] = value
    web.reply = FakeResponse(json.dumps(answer).encode())
    assert get_forecast() == []


def test_days_of_different_lengths_give_nothing(web: FakeWeb) -> None:
    answer = saved_answer()
    answer["daily"]["wind_speed_10m_max"].pop()
    web.reply = FakeResponse(json.dumps(answer).encode())
    assert get_forecast() == []


def test_a_bad_date_gives_nothing(web: FakeWeb) -> None:
    answer = saved_answer()
    answer["daily"]["time"][0] = "yesterday"
    web.reply = FakeResponse(json.dumps(answer).encode())
    assert get_forecast() == []


# Only api.open-meteo.com: no redirect is followed elsewhere (security)


def test_a_redirect_is_never_followed() -> None:
    request = urllib.request.Request("https://api.open-meteo.com/v1/forecast")
    handler = weather._NoRedirect()
    for status in (301, 302, 303, 307, 308):
        assert (
            handler.redirect_request(
                request, None, status, "Moved", Message(), "https://elsewhere.example/"
            )
            is None
        )


# The weather in a word


@pytest.mark.parametrize(
    ("code", "word"),
    [
        (0, "Clear"),
        (1, "Mostly clear"),
        (2, "Cloudy"),
        (3, "Cloudy"),
        (45, "Fog"),
        (48, "Fog"),
        (51, "Drizzle"),
        (57, "Drizzle"),
        (61, "Rain"),
        (63, "Rain"),
        (67, "Rain"),
        (71, "Snow"),
        (77, "Snow"),
        (80, "Showers"),
        (82, "Showers"),
        (85, "Snow showers"),
        (86, "Snow showers"),
        (95, "Thunder"),
        (99, "Thunder"),
        (4, "Mixed"),
        (50, "Mixed"),
        (100, "Mixed"),
        (-1, "Mixed"),
    ],
)
def test_describe(code: int, word: str) -> None:
    assert describe(code) == word


# The edition's copy, in JavaScript (ADR 01 items 4 and 7)

EDITION = Path(weather.__file__).parent / "static" / "edition"


def test_the_editions_saved_forecast_is_the_tests_own() -> None:
    assert (EDITION / "saved-forecast.json").read_bytes() == SAVED.read_bytes()


def _parse_in_js(js: MiniRacer, answer: object) -> Any:
    result = js.eval(f"JSON.stringify(Wardrobe.parse({json.dumps(answer)}))")
    assert isinstance(result, str)
    return json.loads(result)


def test_parse_in_javascript_gives_the_same_days(js: MiniRacer) -> None:
    days = _parse_in_js(js, saved_answer())
    assert days == [
        {
            "day": d.day.isoformat(),
            "code": d.code,
            "tempMin": d.temp_min,
            "tempMax": d.temp_max,
            "feelsMin": d.feels_min,
            "feelsMax": d.feels_max,
            "rainMm": d.rain_mm,
            "rainChance": d.rain_chance,
            "windMax": d.wind_max,
        }
        for d in weather._parse(SAVED.read_bytes())
    ]


def _spoilt(field: str, value: object) -> dict[str, Any]:
    answer = saved_answer()
    answer["daily"][field][0] = value
    return answer


def _without(field: str) -> dict[str, Any]:
    answer = saved_answer()
    del answer["daily"][field]
    return answer


def _shorter(field: str) -> dict[str, Any]:
    answer = saved_answer()
    answer["daily"][field].pop()
    return answer


@pytest.mark.parametrize(
    "answer",
    [
        _without("wind_speed_10m_max"),
        _without("time"),
        _spoilt("weather_code", None),
        _spoilt("temperature_2m_min", None),
        _spoilt("weather_code", True),
        _spoilt("wind_speed_10m_max", False),
        _spoilt("weather_code", 63.5),
        _spoilt("precipitation_probability_max", 27.5),
        _spoilt("temperature_2m_max", "warm"),
        _spoilt("time", "yesterday"),
        _spoilt("time", "2026-02-30"),
        _spoilt("time", 20261119),
        _shorter("wind_speed_10m_max"),
        {},
        [1, 2],
        None,
        {"daily": []},
        {"daily": {"time": ["2026-11-19"]}},
    ],
    ids=[
        "missing-field",
        "missing-time",
        "null-code",
        "null-number",
        "boolean-code",
        "boolean-number",
        "non-whole-code",
        "non-whole-chance",
        "text",
        "bad-date",
        "no-such-date",
        "date-not-text",
        "different-lengths",
        "no-daily",
        "not-an-object",
        "null",
        "daily-not-an-object",
        "missing-fields",
    ],
)
def test_parse_in_javascript_throws_where_python_refuses(js: MiniRacer, answer: object) -> None:
    with pytest.raises(ValueError):
        weather._parse(json.dumps(answer).encode())
    with pytest.raises(JSEvalException):
        _parse_in_js(js, answer)


def test_describe_in_javascript_agrees_for_every_code(js: MiniRacer) -> None:
    words = js.eval(
        "JSON.stringify(Array.from({length: 100}, (_, code) => Wardrobe.describe(code)))"
    )
    assert isinstance(words, str)
    assert json.loads(words) == [describe(code) for code in range(100)]
