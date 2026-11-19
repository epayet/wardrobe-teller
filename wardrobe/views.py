from django.http import HttpRequest, HttpResponse


def home(request: HttpRequest) -> HttpResponse:
    """A placeholder until the first milestone builds the real page."""
    return HttpResponse(
        "<!doctype html><title>wardrobe-teller</title><p>wardrobe-teller is set up</p>"
    )
