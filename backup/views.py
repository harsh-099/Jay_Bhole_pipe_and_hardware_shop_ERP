
import json
import tempfile
import os

from django.core.management import call_command
from django.http import FileResponse
from django.shortcuts import render, redirect
from django.contrib import messages

from accounts.decorators import allowed_roles


# =========================================================
# DATABASE BACKUP
# =========================================================

@allowed_roles(["Admin"])
def backup_database(request):

    temp_file = None

    try:
        temp_file = tempfile.TemporaryFile(
            mode="w+b"
        )

        import io

        output = io.TextIOWrapper(
            temp_file,
            encoding="utf-8"
        )

        try:
            call_command(
                "dumpdata",
                exclude=[
                    "contenttypes",
                    "auth.permission",
                    "sessions",
                ],
                indent=2,
                stdout=output,
            )

            output.flush()

        finally:
            output.detach()

        temp_file.seek(0)

        response = FileResponse(
            temp_file,
            as_attachment=True,
            filename="hardware_shop_backup.json",
            content_type="application/json",
        )

        return response

    except Exception as e:

        if temp_file is not None:
            temp_file.close()

        messages.error(
            request,
            f"Backup failed: {str(e)}"
        )

        return redirect("/")


# =========================================================
# DATABASE RESTORE
# =========================================================

@allowed_roles(["Admin"])
def restore_database(request):

    if request.method == "POST":

        uploaded_file = request.FILES.get("backup_file")

        if not uploaded_file:
            messages.error(
                request,
                "Please select a backup file."
            )
            return redirect("restore_database")

        if not uploaded_file.name.lower().endswith(".json"):
            messages.error(
                request,
                "Please upload a valid JSON backup file."
            )
            return redirect("restore_database")

        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".json",
                delete=False
            ) as temp_file:

                temp_path = temp_file.name

                for chunk in uploaded_file.chunks():
                    temp_file.write(chunk)

            # Validate JSON backup.
            with open(
                temp_path,
                "r",
                encoding="utf-8"
            ) as source:

                backup_data = json.load(source)

                if not isinstance(backup_data, list):
                    raise ValueError(
                        "Invalid Django JSON backup format."
                    )

            # Restore into the configured SQLite database.
            call_command(
                "loaddata",
                temp_path
            )

            messages.success(
                request,
                "Database backup restored successfully."
            )

        except Exception as e:

            messages.error(
                request,
                f"Restore failed: {str(e)}"
            )

        finally:

            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

        return redirect("restore_database")

    return render(
        request,
        "backup/restore.html"
    )
