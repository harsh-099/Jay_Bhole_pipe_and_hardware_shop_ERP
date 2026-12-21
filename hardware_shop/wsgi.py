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

            password = os.environ.get(
                "DJANGO_SUPERUSER_PASSWORD"
            )

            email = os.environ.get(
                "DJANGO_SUPERUSER_EMAIL", ""
            )

            if not username or not password:
                raise RuntimeError(
                    "Owner credentials are not configured."
                )

            User = get_user_model()

            if not User.objects.filter(
                username=username
            ).exists():

                User.objects.create_superuser(
                    username=username,
                    email=email,
                    password=password
                )

                print("Owner account created successfully.")

        finally:

            fcntl.flock(lock, fcntl.LOCK_UN)