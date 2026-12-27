"""Create the demo accounts and posts used in the report.

Run once after `migrate`:

    python manage.py seed_demo

It creates:
  * admin  — the Django superuser (admin / admin12345)
  * mina   — an ordinary author (mina / mina12345)
  * kai    — a second ordinary author (kai / kai12345)
  * two posts owned by mina, created through the admin site in the report
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from blogs.models import BlogPost


class Command(BaseCommand):
    help = "Create demo users and two seed posts for the personal blog."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password("admin12345")
            admin.save()

        mina, created = User.objects.get_or_create(username="mina")
        if created:
            mina.set_password("mina12345")
            mina.save()

        kai, created = User.objects.get_or_create(username="kai")
        if created:
            kai.set_password("kai12345")
            kai.save()

        if not BlogPost.objects.exists():
            BlogPost.objects.create(
                title="Hello, this is my blog",
                text=("Welcome! This is the first post on the blog. "
                      "I use this page to keep notes about what I learn each week."),
                owner=mina,
            )
            BlogPost.objects.create(
                title="What I learned in week 7",
                text=("This week we moved from functions to a web framework. "
                      "The idea that a URL can map to a Python function, "
                      "and that the function returns HTML, finally clicked."),
                owner=mina,
            )

        self.stdout.write(self.style.SUCCESS("Demo users and posts are ready."))
