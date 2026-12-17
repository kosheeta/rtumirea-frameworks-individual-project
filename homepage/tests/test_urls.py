"""Маршруты главного приложения и обработка 404"""
import pytest
from django.urls import resolve, reverse

from homepage import views


@pytest.mark.parametrize(
    "name, url, view",
    [
        ("homepage:index", "/", views.HomePageView),
        ("homepage:about", "/about/", views.AboutView),
        ("homepage:statistics", "/statistics/", views.StatisticsView),
    ],
)
def test_url_names(name, url, view):
    assert reverse(name) == url
    assert resolve(url).func.view_class is view  # type: ignore[attr-defined]


@pytest.mark.parametrize("url", ["/", "/about/", "/statistics/"])
def test_pages_open_for_anonymous(client, db, url):
    assert client.get(url).status_code == 200


def test_unknown_url_uses_own_404(client, db, settings):
    settings.DEBUG = False
    response = client.get("/net-takoy-stranicy/")
    assert response.status_code == 404
    assert "страница не найдена" in response.content.decode()
