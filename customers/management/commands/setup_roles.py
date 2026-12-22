from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "ساخت گروه‌های manager و seller"

    def handle(self, *args, **options):
        for name in ("manager", "seller"):
            _, created = Group.objects.get_or_create(name=name)
            self.stdout.write(("ساخته شد: " if created else "از قبل بود: ") + name)
