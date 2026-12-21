"""Run via python manage.py test so these checks never operate on live accounts."""
import os
import secrets
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase


class BootstrapTests(TestCase):
    def test_no_credentials_creates_no_users(self):
        with patch.dict(os.environ, {}, clear=True):
            call_command("create_superuser_from_env", skip_if_exists=True)
        self.assertFalse(get_user_model().objects.exists())

    def test_partial_credentials_rejected(self):
        with patch.dict(os.environ, {"DJANGO_SUPERUSER_USERNAME": "example"}, clear=True):
            with self.assertRaises(CommandError):
                call_command("create_superuser_from_env")
        self.assertFalse(get_user_model().objects.exists())

    def test_repeated_bootstrap_preserves_existing_admin(self):
        credentials = {
            "DJANGO_SUPERUSER_USERNAME": "testowner",
            "DJANGO_SUPERUSER_EMAIL": "owner@example.org",
            "DJANGO_SUPERUSER_PASSWORD": secrets.token_urlsafe(32),
        }
        with patch.dict(os.environ, credentials):
            call_command("create_superuser_from_env", skip_if_exists=True)
            account = get_user_model().objects.get(is_superuser=True)
            call_command("create_superuser_from_env", skip_if_exists=True)
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertTrue(account.check_password(credentials["DJANGO_SUPERUSER_PASSWORD"]))
