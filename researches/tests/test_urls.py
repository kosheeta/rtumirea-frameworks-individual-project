"""Маршруты исследований"""
import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    "name, args, url",
    [
        ("researches:list", [], "/researches/"),
        ("researches:create", [], "/researches/create/"),
        ("researches:detail", ["analiz"], "/researches/analiz/"),
        ("researches:edit", ["analiz"], "/researches/analiz/edit/"),
    ],
)
def test_reverse(name, args, url):
    assert reverse(name, args=args) == url


def test_detail_and_404(client, research):
    assert client.get(research.get_absolute_url()).status_code == 200
    assert client.get("/researches/net-takogo/").status_code == 404
