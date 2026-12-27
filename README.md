# Project 3 — Personal Blog (Django)

A small personal blog built with Django 5.2 for the Python Programming course,
following the textbook exercises "Blog" and "Protected Blog".

## What it does

| Rule | Where it lives |
|---|---|
| A guest can read the homepage and every post | `blogs/views.py` (`home`, `post_detail`) |
| Adding or editing needs sign-in | `@login_required` on `new_post`, `edit_post` |
| An author publishes, then edits the same record | `NewPostForm` (empty) / `BlogPostEditForm(instance=post)` |
| Another account cannot edit a post | `edit_post` compares `post.owner` with `request.user` before the form |

## Data model

One post is one `BlogPost` row:

- `title`, `text`, `date_added` — the article itself;
- `owner` — the signed-in user who saved it;
- `Meta.ordering = ["-date_added"]` — newest first on every list.

## Local setup

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # admin / mina / kai + two short posts
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

Demo accounts (created by `seed_demo`):

| User | Password | Role |
|---|---|---|
| admin | admin12345 | superuser |
| mina | mina12345 | ordinary author |
| kai | kai12345 | ordinary author |

## URLs

| URL | View | Access |
|---|---|---|
| `/` | `home` | public — author card + all posts, newest first |
| `/post/<pk>/` | `post_detail` | public — full text |
| `/post/new/` | `new_post` | signed in — empty form, saves one post owned by the current user |
| `/post/<pk>/edit/` | `edit_post` | signed in **and** owner, else 403 |
| `/accounts/login/` | Django `LoginView` | sign in / out |
| `/admin/` | Django admin | superuser — `BlogPost` is registered |

## Tests

```bash
python manage.py test blogs
```

Four tests cover the four rules above (guest read; guest redirected to login;
author creates then edits the same record; another user gets 403 and the row is
unchanged).

## Report and evidence

The Overleaf report is `report/main.tex` (compile with **XeLaTeX**).  Its
screenshots in `report/figs/` are rendered from the HTML returned by the views:

```bash
python tools/run_evidence.py     # replays the four rules with Django's test client
python tools/render_pages.py     # renders the captured HTML to PNG (MuPDF)
python tools/reset_db.py         # drops the demo post, back to the two seed posts
```

`report/figs/evidence_log.json` records every HTTP status shown in the report.
`tools/make_evidence.py` holds the capture steps.

The report follows the SZU template
<https://github.com/ChaoFan996/Experiment-Report-Template-SZU>
(cover page and grading page kept as in the template).
