import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Blog.settings")
import django; django.setup()
import sys
sys.argv = ["manage.py", "shell"]
script = os.path.join("tools", "make_evidence.py")
with open(script, encoding="utf-8") as f:
    code = f.read()
exec(compile(code, script, "exec"), {"__name__": "__main__", "__file__": script})
