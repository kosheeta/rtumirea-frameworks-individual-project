"""Маршруты пользователей"""
import pytest
from django.urls import reverse


@pytest.mark.parametrize(
    "name",
    [
        "users:list", "users:login", "users:register",
        "users:register_done", "users:password_reset",
        "users:password_reset_done", "users:password_reset_complete",
    ],
)
def test_public_pages(client, db, name):
    assert client.get(reverse(name)).status_code == 200


@pytest.mark.parametrize(
    "name", ["users:profile", "users:profile_edit", "users:password_change"]
)
def test_private_pages_redirect_anonymous(client, db, name):
    url = reverse(name)
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('users:login')}?next={url}"


def test_user_detail_and_404(client, user):
    assert client.get(user.get_absolute_url()).status_code == 200
    assert client.get("/users/999/").status_code == 404
