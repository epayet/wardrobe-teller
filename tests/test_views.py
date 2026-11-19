from unittest.mock import patch

from django.test import Client


def test_the_home_page_shows_weather_and_outfit(client: Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert b"Thursday 19 November" in response.content
    assert b"Rain" in response.content
    assert b"6&ndash;10&deg;C" in response.content
    assert b"feels like 4&ndash;9&deg;C" in response.content
    assert b"rain 100% &middot; 7.4 mm" in response.content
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
