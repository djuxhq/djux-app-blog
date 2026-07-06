import shutil
import sys
import tempfile
from pathlib import Path

import django
from django.conf import settings


ROOT = Path(tempfile.mkdtemp(prefix="djux_blog_tests_"))
PACKAGE_ROOT = ROOT / "blog"
shutil.copytree(Path(__file__).resolve().parents[1] / "app", PACKAGE_ROOT)
sys.path.insert(0, str(ROOT))

if not settings.configured:
    settings.configure(
        SECRET_KEY="tests",
        ROOT_URLCONF="tests.urls",
        USE_TZ=True,
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        INSTALLED_APPS=[
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "rest_framework",
            "blog",
        ],
        MIDDLEWARE=[],
        PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        DJUX_BLOG_COMMENTS_REQUIRE_APPROVAL=True,
    )

django.setup()
