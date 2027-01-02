"""Create the Librarian group and one test employee.

The password comes from the LIBRARIAN_PASSWORD variable, never from the code.
Run with: DB_ROLE=owner python manage.py setup_librarian
"""

from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError

from config.settings import env

# Add and change loans only. "view" on copies and members is needed so the
# librarian can search for them inside the loan form.
PERMISSIONS = [
    ("circulation", "add_loan"),
    ("circulation", "change_loan"),
    ("circulation", "view_loan"),
    ("circulation", "view_copy"),
    ("circulation", "view_member"),
]


class Command(BaseCommand):
    help = "Create the Librarian group and a test librarian."

    def handle(self, *args, **options):
        password = env("LIBRARIAN_PASSWORD", default="")
        if not password:
            raise CommandError("Set LIBRARIAN_PASSWORD in .env first.")
        group, _ = Group.objects.get_or_create(name="Librarian")
        group.permissions.set(
            Permission.objects.get(content_type__app_label=app, codename=code)
            for app, code in PERMISSIONS
        )
        user, _ = User.objects.get_or_create(username="librarian")
        user.is_staff = True
        user.set_password(password)
        user.save()
        user.groups.set([group])
        self.stdout.write(self.style.SUCCESS("Librarian is ready."))
