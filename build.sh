#!/usr/bin/env bash
set -o errexit

python -m pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
if [ -n "${DJANGO_ADMIN_USERNAME:-}" ] && [ -n "${DJANGO_ADMIN_PASSWORD:-}" ]; then
  python manage.py shell -c '
import os
from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ["DJANGO_ADMIN_USERNAME"]
user, _ = User.objects.get_or_create(
    username=username,
    defaults={"email": os.environ.get("DJANGO_ADMIN_EMAIL", "")},
)
user.email = os.environ.get("DJANGO_ADMIN_EMAIL", "") or user.email
user.role = "ADMIN"
user.is_staff = True
user.is_superuser = True
user.set_password(os.environ["DJANGO_ADMIN_PASSWORD"])
user.save()
print("Admin account is ready.")
'
fi
