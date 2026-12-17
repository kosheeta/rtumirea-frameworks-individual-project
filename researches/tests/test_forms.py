"""Форма исследования"""
import pytest

from researches.forms import ResearchForm


@pytest.mark.parametrize(
    "data, field",
    [
        ({"title": "Анал", "slug": ""}, "title"),
        ({"title": "Анализ данных", "slug": "create"}, "slug"),
        ({"title": "Анализ данных", "slug": "не slug"}, "slug"),
    ],
)
def test_invalid(db, data, field):
    form = ResearchForm(data)
    assert not form.is_valid()
    assert field in form.errors


def test_duplicate_slug(research):
    form = ResearchForm({"title": "Другое название", "slug": research.slug})
    assert "slug" in form.errors


def test_valid_and_title_cleaned(db):
    form = ResearchForm({"title": "  Нейросети   в медицине ", "slug": ""})
    assert form.is_valid()
    assert form.cleaned_data["title"] == "Нейросети в медицине"


def test_big_cover_rejected(db):
    from django.core.files.uploadedfile import SimpleUploadedFile

    big = SimpleUploadedFile(
        "big.gif", b"GIF89a" + b"0" * (2 * 1024 * 1024),
        content_type="image/gif",
    )
    form = ResearchForm({"title": "Нейросети", "slug": ""}, {"cover": big})
    assert "cover" in form.errors
