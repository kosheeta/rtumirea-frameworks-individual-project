from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError

from users.models import User

PERMISSIONS = [
    ("sources", "moderate_source"),
    ("sources", "change_source"),
    ("sources", "view_source"),
    ("researches", "change_research"),
    ("researches", "view_research"),
]


class Command(BaseCommand):
    help = "Создать группу «Модераторы» и добавить в неё пользователей"

    def add_arguments(self, parser):
        parser.add_argument("usernames", nargs="*")

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name="Модераторы")
        for app_label, codename in PERMISSIONS:
            permission = Permission.objects.get(
                content_type__app_label=app_label, codename=codename
            )
            group.permissions.add(permission)
        status = "создана" if created else "обновлена"
        self.stdout.write(f"Группа «{group.name}» {status}")

        for username in options["usernames"]:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist as error:
                raise CommandError(
                    f"Нет пользователя {username}"
                ) from error
            user.groups.add(group)
            self.stdout.write(f"{username} добавлен в группу")
