from django.urls import path

from wardrobe import views

urlpatterns = [
    path("", views.home, name="home"),
    path("why", views.why, name="why"),
]
