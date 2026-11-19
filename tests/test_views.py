from django.test import Client


def test_the_home_page_says_the_project_is_set_up(client: Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert b"wardrobe-teller is set up" in response.content
