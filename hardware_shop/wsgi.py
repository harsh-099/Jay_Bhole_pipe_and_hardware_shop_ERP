"""
WSGI config for hardware_shop project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "hardware_shop.settings"
)

application = get_wsgi_application()


# =========================================================
# VERCEL DATABASE INITIALIZATION
# =========================================================

if os.environ.get("VERCEL") == "1":

    import fcntl

    from django.core.management import call_command
    from django.contrib.auth import get_user_model

    with open("/tmp/hardware_shop_init.lock", "w") as lock:

        fcntl.flock(lock, fcntl.LOCK_EX)

        try:

            # Create database tables
            call_command(
                "migrate",
                interactive=False,
                verbosity=0
            )

            # Owner account configuration
            username = os.environ.get(
                "DJANGO_SUPERUSER_USERNAME"
            )

            password_hash = os.environ.get(
                "DJANGO_SUPERUSER_PASSWORD_HASH"
            )

            email = os.environ.get(
                "DJANGO_SUPERUSER_EMAIL", ""
            )

            if not username or not password_hash:
                raise RuntimeError(
                    "Owner credentials are not configured."
                )

            User = get_user_model()

            owner, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": email,
                    "is_staff": True,
                    "is_superuser": True,
                    "is_active": True,
                    "password": password_hash,
                }
            )

            if owner.password != password_hash:
                owner.password = password_hash
                owner.save(update_fields=["password"])

            print("Owner account initialized successfully.")

        finally:

            fcntl.flock(lock, fcntl.LOCK_UN)