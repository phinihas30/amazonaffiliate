import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Creates a superuser if explicit environment credentials are set."

    def add_arguments(self, parser):
        parser.add_argument("--skip-if-exists", action="store_true")

    def handle(self, *args, **options):
        user_model = get_user_model()
        if options["skip_if_exists"] and user_model.objects.filter(is_superuser=True).exists():
            return

        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        credentials = (username, email, password)
        if not any(credentials):
            self.stdout.write("Superuser setup skipped. No credentials were supplied.")
            return
        if not all(credentials):
            raise CommandError("Set all three DJANGO_SUPERUSER_* variables to create an administrator.")

        user = user_model.objects.filter(username=username).first()
        if user:
            if user.is_superuser:
                return
            raise CommandError("The requested admin username already belongs to a non-admin user.")

        user_model.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS("Superuser created."))
