"""Optional one-time admin bootstrap. Never create an account with default credentials."""
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email


class Command(BaseCommand):
    help = "Create an administrator only when all DJANGO_SUPERUSER_* values are set"

    def add_arguments(self, parser):
        parser.add_argument("--skip-if-exists", action="store_true")

    def handle(self, *args, **options):
        User = get_user_model()
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if not any((username, email, password)):
            self.stdout.write("No administrator bootstrap requested.")
            return
        if options["skip_if_exists"] and User.objects.filter(is_superuser=True).exists():
            return
        if not all((username, email, password)):
            raise CommandError("Set all three DJANGO_SUPERUSER_* variables or remove them all.")
        if User.objects.filter(username=username).exists():
            raise CommandError("Account already exists. No permissions have been changed.")
        try:
            validate_email(email)
            validate_password(password, user=User(username=username, email=email))
        except ValidationError:
            raise CommandError("Check the admin email and password policy.") from None
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write("Administrator created. Remove the three bootstrap variables.")
