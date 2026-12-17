"""Маршруты источников"""
import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    "name, args, url",
    [
        ("sources:list", [], "/sources/"),
        ("sources:search", [], "/sources/search/"),
        ("sources:create", [], "/sources/create/"),
        ("sources:detail", [5], "/sources/5/"),
        ("sources:edit", [5], "/sources/5/edit/"),
        ("sources:exclude", [5], "/sources/5/exclude/"),
        ("sources:delete", [5], "/sources/5/delete/"),
    ],
)
def test_reverse(name, args, url):
    assert reverse(name, args=args) == url


@pytest.mark.parametrize(
    "url", ["/sources/", "/sources/search/?q=анализ"]
)
def test_public_pages(client, source, url):
    assert client.get(url).status_code == 200


def test_detail_and_404(client, source):
    assert client.get(source.get_absolute_url()).status_code == 200
    assert client.get("/sources/999/").status_code == 404
