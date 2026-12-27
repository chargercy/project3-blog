"""Capture evidence for the report with Django's test client.

The browser in this environment cannot start (sandbox blocks Edge's IPC), so
the screenshots are rendered from the real HTML return values of the views.
Login is a real POST to the login view, so sessions and CSRF behave exactly
as in a browser.

Run:  python manage.py shell < tools/make_evidence.py
"""

import json
import os
import re
import sys

from django.test import Client

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".pdfdeps"))
import pymupdf  # noqa: E402

from blogs.models import BlogPost  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "report", "figs")
OUT = os.path.abspath(OUT)
os.makedirs(OUT, exist_ok=True)
HTML_DIR = os.path.join(OUT, "_html")
os.makedirs(HTML_DIR, exist_ok=True)

log = {}


def save_html(name, resp):
    """Store the full page HTML of a response."""
    html = resp.content.decode("utf-8", "replace")
    path = os.path.join(HTML_DIR, name + ".html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return html


def html_to_png(html, name, width=900, height=560):
    """Render the HTML with MuPDF's Story (CSS subset) and save page 1."""
    page_rect = pymupdf.Rect(0, 0, width, height)
    st = pymupdf.Story(html)
    pdf = os.path.join(OUT, name + ".pdf")
    doc = pymupdf.DocumentWriter(pdf)
    more = True
    while more:
        dev = doc.begin_page(page_rect)
        more, _ = st.place(page_rect)
        st.draw(dev)
        doc.end_page()
    doc.close()
    d = pymupdf.open(pdf)
    pix = d[0].get_pixmap(dpi=130)
    pix.save(os.path.join(OUT, name + ".png"))
    d.close()
    for _ in range(10):
        try:
            os.remove(pdf)
            break
        except PermissionError:
            import time
            time.sleep(0.2)
    print("png", name)


def text_of(resp):
    return resp.content.decode("utf-8", "replace")


# ---------------------------------------------------------------- guest
c = Client()
r = c.get("/")
log["agree_home_status"] = r.status_code
log["guest_home_title"] = re.search(r"<h1>(.*?)</h1>", text_of(r), re.S).group(1)
log["guest_home_posts"] = text_of(r).count('class="post"')
save_html("01_guest_home", r)
html_to_png(text_of(r), "01_guest_home")

first_url = re.search(r'<h3><a href="(/post/\d+/)">', text_of(r)).group(1)
r = c.get(first_url)
log["guest_post_status"] = r.status_code
log["guest_post_title"] = re.search(r"<h1>(.*?)</h1>", text_of(r), re.S).group(1)
save_html("02_guest_post", r)
html_to_png(text_of(r), "02_guest_post")

# guest tries to add  (follow the redirect so the login page is captured)
r = c.get("/post/new/")
log["guest_new_status"] = r.status_code
log["guest_new_location"] = r.headers.get("Location", "")
save_html("03_guest_new_redirect", r)          # raw 302, no body
r2 = c.get("/post/new/", follow=True)
log["guest_new_final_url"] = r2.redirect_chain[-1][0] if r2.redirect_chain else ""
save_html("03_guest_new", r2)
html_to_png(text_of(r2), "03_guest_new_redirect_login")

# guest tries to edit
r = c.get(first_url + "edit/")
log["guest_edit_status"] = r.status_code
log["guest_edit_location"] = r.headers.get("Location", "")
save_html("04_guest_edit_redirect", r)
r2 = c.get(first_url + "edit/", follow=True)
log["guest_edit_final_url"] = r2.redirect_chain[-1][0] if r2.redirect_chain else ""
save_html("04_guest_edit", r2)
html_to_png(text_of(r2), "04_guest_edit_redirect_login")

# ---------------------------------------------------------------- mina
mina = Client()
r = mina.post("/accounts/login/", {"username": "mina", "password": "mina12345"})
log["mina_login_status"] = r.status_code
log["mina_login_location"] = r.headers.get("Location", "")
r = mina.get("/")
log["mina_home_user"] = re.search(r'class="who">(.*?)<', text_of(r)).group(1)
save_html("05_mina_home", r)
html_to_png(text_of(r), "05_mina_home_signed_in")

# new post form (empty)
r = mina.get("/post/new/")
log["min_new_form_title_empty"] = 'value=""' in text_of(r) or '<input type="text" name="title" required id="id_title"' in text_of(r)
save_html("06_mina_new_form", r)
html_to_png(text_of(r), "06_mina_new_post_form")

r = mina.post("/post/new/", {
    "title": "My first post about Django",
    "text": "Django maps a URL to a Python function.  This post was written "
            "through the new-post form, saved with the signed-in user as owner.",
})
log["mina_create_status"] = r.status_code
log["mina_create_location"] = r.headers.get("Location", "")
log["mina_posts_after_create"] = BlogPost.objects.count()
r = mina.get(r.headers.get("Location", "/"))
log["mina_created_detail_status"] = r.status_code
save_html("07_mina_created", r)
html_to_png(text_of(r), "07_mina_post_published")

new_post = BlogPost.objects.get(title="My first post about Django")
log["mina_new_owner"] = new_post.owner.username
edit_url = "/post/%d/edit/" % new_post.pk

# edit form shows old values
r = mina.get(edit_url)
h = text_of(r)
log["min_edit_prefill_title"] = "My first post about Django" in h
save_html("08_mina_edit_form", r)
html_to_png(h, "08_mina_edit_form_prefilled")

r = mina.post(edit_url, {
    "title": "My first post about Django (edited)",
    "text": new_post.text,
})
log["mina_edit_status"] = r.status_code
log["mina_edit_location"] = r.headers.get("Location", "")
log["mina_after_edit_title"] = BlogPost.objects.get(pk=new_post.pk).title
log["mina_posts_after_edit"] = BlogPost.objects.count()
r = mina.get(r.headers.get("Location", "/"))
save_html("09_mina_edit_saved", r)
html_to_png(text_of(r), "09_mina_edit_saved")

r = mina.get("/")
log["mina_home_titles"] = re.findall(r'<h3><a[^>]+>(.*?)</a>', text_of(r), re.S)
save_html("10_mina_home_after_edit", r)
html_to_png(text_of(r), "10_mina_home_after_edit")

# ---------------------------------------------------------------- kai
kai = Client()
kai_post = kai.post("/accounts/login/", {"username": "kai", "password": "kai12345"})
r = kai.get("/")
h = text_of(r)
log["kai_home_edit_links"] = h.count('href="' + edit_url + '"')
save_html("11_kai_home", r)
html_to_png(h, "11_kai_home_no_edit_buttons")

r = kai.get(edit_url)
log["kai_edit_get_status"] = r.status_code
log["kai_edit_get_body"] = text_of(r)[:200]
save_html("12_kai_edit_get", r)
html_to_png(text_of(r), "12_kai_edit_forbidden")

r = kai.post(edit_url, {"title": "hacked", "text": "hacked"})
log["kai_edit_post_status"] = r.status_code
log["kai_edit_post_body"] = text_of(r)[:200]
log["kai_final_title"] = BlogPost.objects.get(pk=new_post.pk).title

# record a small table view: all rows, owner, date
log["db_rows"] = [
    {"id": p.pk, "title": p.title, "owner": p.owner.username if p.owner else None,
     "date": p.date_added.isoformat(timespec="seconds")}
    for p in BlogPost.objects.order_by("pk")
]

with open(os.path.join(OUT, "evidence_log.json"), "w", encoding="utf-8") as f:
    json.dump(log, f, indent=2, ensure_ascii=False)

print(json.dumps(log, indent=2, ensure_ascii=False))

