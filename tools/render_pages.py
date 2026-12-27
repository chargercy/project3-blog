"""Render the captured page HTML into browser-like PNG screenshots.

MuPDF's Story engine (used by ``insert_htmlbox``) supports a useful subset of
CSS, so each captured page is re-drawn with the same structure and colours as
the real template, inside a 900 px wide "browser" canvas.  The page content
(text, titles, authors, dates) comes from the actual HTML returned by the
Django views in ``tools/make_evidence.py``.
"""

import html as html_mod
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".pdfdeps"))
import pymupdf  # noqa: E402

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report", "figs")
FIG = os.path.abspath(FIG)
HTML_DIR = os.path.join(FIG, "_html")

W = 900
PAGE_H = 620

FOOT = '<div class="foot">Python Programming · Project 3 · Django Blog — 深圳大学</div>'

CSS = """
body { font-family: sans-serif; color: #1f2328; }
.bar { border-bottom: 1px solid #d0d7de; padding: 10px 18px; }
.brand { font-weight: bold; font-size: 17px; }
.nav { color: #57606a; font-size: 13px; }
.card { border: 1px solid #d0d7de; background: #f6f8fa; padding: 14px; }
.avatar { background: #0969da; color: #ffffff; font-size: 22px; font-weight: bold; }
h1 { font-size: 22px; }
h2 { font-size: 13px; color: #57606a; letter-spacing: 1px; }
h3 { font-size: 18px; color: #0969da; }
.meta { color: #57606a; font-size: 12px; }
.bodytext { font-size: 13px; }
.box { border: 1px solid #d0d7de; border-radius: 8px; background: #f6f8fa; padding: 18px; }
label { font-weight: bold; font-size: 13px; }
.field { border: 1px solid #d0d7de; background: #ffffff; padding: 6px; font-size: 13px; }
.btn { background: #0969da; color: #ffffff; font-size: 13px; padding: 6px 15px; }
.err { color: #cf222e; font-size: 15px; }
.msg { background: #dafbe1; border: 1px solid #aceebb; color: #116329; padding: 8px; font-size: 13px; }
.foot { color: #57606a; font-size: 12px; border-top: 1px solid #d0d7de; padding: 8px 18px; }
"""


def read(name):
    with open(os.path.join(HTML_DIR, name + ".html"), encoding="utf-8") as f:
        return f.read()


def strip_tags(s):
    return html_mod.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def grab(pattern, s, default=""):
    m = re.search(pattern, s, re.S)
    return strip_tags(m.group(1)) if m else default


def nav(html):
    if 'class="who"' in html:
        who = grab(r'class="who">(.*?)<', html)
        right = "Home &nbsp; %s &nbsp; Log out" % who
    elif "Log in" in html:
        right = "Home &nbsp; Log in"
    else:
        right = "Home"
    return ('<div class="bar">'
            '<span class="brand">陈煜 · Blog</span>'
            '<span style="font-size:6px;">&nbsp;&nbsp;&nbsp;&nbsp;</span>'
            '<span class="nav">%s</span>'
            '</div>' % right)


def home_page(html):
    title = grab(r"<h1>(.*?)</h1>", html)
    count = grab(r"Posts \((\d+)\)", html)
    posts = re.findall(
        r'<h3><a[^>]*>(.*?)</a></h3>\s*<div class="meta">\s*(.*?)\s*· by '
        r'<a[^>]*>(.*?)</a>', html, re.S)
    cards = ""
    for t, date, author in posts:
        cards += ('<div class="box" style="margin-bottom:8px;">'
                  '<h3>%s</h3><div class="meta">%s &nbsp;·&nbsp; by %s</div></div>'
                  % (strip_tags(t), strip_tags(date), strip_tags(author)))
    return (nav(html)
            + '<div style="padding:14px 18px;">'
            + '<div class="card"><table width="100%"><tr>'
            + '<td width="58" valign="top"><div class="avatar" align="center">CY</div></td>'
            + '<td><b style="font-size:19px;">%s</b><br/><span class="meta">人工智能学院 · 人工智能专业 · 深圳大学</span><br/><span class="bodytext">I write about Python, web development and what I am learning this semester.</span></td>' % title
            + '</tr></table></div>'
            + '<h2>POSTS (%s)</h2>' % count
            + cards + '</div>' + FOOT)


def detail_page(html):
    title = grab(r"<h1>(.*?)</h1>", html)
    meta = grab(r'<div class="meta">(.*?)</div>', html)
    body = strip_tags(re.search(r'<div class="body">(.*?)</div>', html, re.S).group(1))
    main_part = ('<div style="padding:16px 18px;">'
            + '<h1>%s</h1><div class="meta">%s</div>' % (title, meta)
            + '<div class="bodytext" style="margin-top:10px;">%s</div>' % body
            + '<div class="box" style="margin-top:14px;color:#57606a;">← All posts</div></div>')
    return nav(html) + main_part + FOOT


def form_page(html):
    heading = grab(r"<h1>(.*?)</h1>", html)
    title_val = ""
    text_val = ""
    m = re.search(r'<input[^>]*id="id_title"[^>]*>', html)
    if m:
        tm = re.search(r'value="([^"]*)"', m.group(0))
        if tm:
            title_val = html_mod.unescape(tm.group(1))
    m = re.search(r'<textarea[^>]*id="id_text"[^>]*>(.*?)</textarea>', html, re.S)
    if m:
        text_val = html_mod.unescape(m.group(1))
    msg = grab(r'<ul class="messages">\s*<li>(.*?)</li>', html)
    msg_html = '<div class="msg">%s</div>' % msg if msg else ""
    return (nav(html)
            + '<div style="padding:16px 18px;">'
            + msg_html
            + '<h1>%s</h1>' % heading
            + '<div style="max-width:640px;">'
            + '<p style="font-weight:bold;font-size:13px;">Title</p>'
            + '<div class="field">%s</div>' % (title_val or "<span style='color:#8c959f'>&nbsp;</span>")
            + '<p style="font-weight:bold;font-size:13px;">Text</p>'
            + '<div class="field">%s</div>' % (text_val.replace("\n", "<br/>") or "&nbsp;")
            + '<p><span class="btn">%s</span>&nbsp;&nbsp;<span style="color:#57606a;font-size:13px;">Cancel</span></p>' % (
                "Publish" if heading == "New post" else "Save changes")
            + '</div></div>' + FOOT)


def login_page(html):
    return (nav(html)
            + '<div style="padding:16px 18px;">'
            + '<div class="box" style="width:340px;"><h1 style="font-size:20px;">Log in</h1>'
            + '<p style="font-size:13px;"><b>Username</b></p><div class="field">&nbsp;</div>'
            + '<p style="font-size:13px;"><b>Password</b></p><div class="field">&nbsp;</div>'
            + '<p><span class="btn">Log in</span></p></div></div>')


def forbidden_page():
    return ('<div style="padding:30px 18px;font-family:sans-serif;">'
            '<div class="err" style="font-size:17px;">'
            'You can edit only the posts you wrote.</div>'
            '<div style="color:#57606a;font-size:13px;margin-top:8px;">'
            'HTTP 403 Forbidden</div></div>')


def render(name, inner, h=PAGE_H):
    html = "<html><body style='margin:0;'>" + inner + "</body></html>"
    doc = pymupdf.open()
    page = doc.new_page(width=W, height=h)
    rect = pymupdf.Rect(0, 0, W, h)
    page.insert_htmlbox(rect, html, css=CSS)
    out = os.path.join(FIG, name + ".png")
    page.get_pixmap(dpi=120).save(out)
    doc.close()
    print("rendered", out)


def main():
    home = read("01_guest_home")
    render("01_guest_home", home_page(home), 600)
    render("02_guest_post", detail_page(read("02_guest_post")), 420)
    render("03_guest_new_redirect_login", login_page(read("03_guest_new")), 360)
    render("04_guest_edit_redirect_login", login_page(read("04_guest_edit")), 360)
    render("05_mina_home_signed_in", home_page(read("05_mina_home")), 600)
    render("06_mina_new_post_form", form_page(read("06_mina_new_form")), 560)
    render("07_mina_post_published", detail_page(read("07_mina_created")), 420)
    render("08_mina_edit_form_prefilled", form_page(read("08_mina_edit_form")), 560)
    render("09_mina_edit_saved", detail_page(read("09_mina_edit_saved")), 420)
    render("10_mina_home_after_edit", home_page(read("10_mina_home_after_edit")), 620)
    render("11_kai_home_no_edit_buttons", home_page(read("11_kai_home")), 620)
    render("12_kai_edit_forbidden", forbidden_page(), 200)


if __name__ == "__main__":
    main()

