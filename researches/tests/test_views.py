"""Страницы исследований"""
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from researches.models import Research

# минимальная картинка gif 1x1
GIF = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04"
    b"\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D"
    b"\x01\x00;"
)


def test_list_search_and_sort(client, research, another_research, source):
    url = reverse("researches:list")
    response = client.get(url, {"q": "АНАЛИЗ"})
    assert list(response.context["researches"]) == [research]
    response = client.get(url, {"sort": "count"})
    assert response.context["researches"][0] == research
    assert response.context["researches"][0].sources_count == 1


def test_detail_stats_without_excluded(client, research, source,
                                       outdated_source, excluded_source):
    response = client.get(research.get_absolute_url())
    stats = response.context["stats"]
    assert stats["count"] == 2
    assert stats["actual_count"] == 1
    assert stats["outdated_count"] == 1
    assert excluded_source not in response.context["sources"]


def test_create_with_cover(user_client, user, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    response = user_client.post(reverse("researches:create"), {
        "title": "Нейросети в медицине", "slug": "", "description": "",
        "cover": SimpleUploadedFile("c.gif", GIF, content_type="image/gif"),
    })
    research = Research.objects.get(title="Нейросети в медицине")
    assert response.url == research.get_absolute_url()
    assert research.user == user
    assert research.cover.name.startswith("researches/")
    page = user_client.get(research.get_absolute_url()).content.decode()
    assert research.cover.url in page


def test_edit(user_client, research):
    user_client.post(reverse("researches:edit", args=[research.slug]), {
        "title": "Анализ больших данных", "slug": research.slug,
        "description": "Новое описание",
    })
    research.refresh_from_db()
    assert research.title == "Анализ больших данных"
