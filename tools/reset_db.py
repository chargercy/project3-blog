import os, sys
sys.path.insert(0, os.getcwd())
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Blog.settings")
import django; django.setup()
from blogs.models import BlogPost
print("deleted", BlogPost.objects.filter(pk__gt=2).delete())
print([(p.pk, p.title) for p in BlogPost.objects.order_by("pk")])
