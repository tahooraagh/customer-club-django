import shutil
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "گرفتن نسخه‌ی پشتیبان از دیتابیس SQLite"

    def handle(self, *args, **options):
        db_path = Path(settings.DATABASES["default"]["NAME"])
        backup_dir = Path(settings.BASE_DIR) / "backups"
        backup_dir.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        target = backup_dir / f"db_{stamp}.sqlite3"
        shutil.copy2(db_path, target)
        self.stdout.write(f"بکاپ ساخته شد: {target}")
