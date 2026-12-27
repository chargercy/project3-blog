from blogs.models import BlogPost
from django.contrib.auth.models import User

for u in User.objects.all():
    role = "super" if u.is_superuser else ("staff" if u.is_staff else "")
    print("user", u.pk, u.username, role)

for p in BlogPost.objects.order_by("pk"):
    owner = p.owner.username if p.owner else None
    print("post", p.pk, repr(p.title), "owner=", owner,
          p.date_added.isoformat(timespec="seconds"))
