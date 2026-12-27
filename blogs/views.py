"""Views for the personal blog.

Reading is public.  Adding and editing require a signed-in user, and an
edit is only accepted when the signed-in user is the post's owner.  The
ownership check happens *before* the form is processed so that nobody
else can make a change by posting the form.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostEditForm, NewPostForm
from .models import BlogPost


def home(request):
    """Public homepage: author info + every post, newest first."""
    posts = BlogPost.objects.select_related("owner").all()
    return render(request, "blogs/home.html", {"posts": posts})


def post_detail(request, pk):
    """A single article.  Anyone, signed in or not, may read it."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    return render(request, "blogs/post_detail.html", {"post": post})


@login_required
def new_post(request):
    """Add form.  On a valid save, create one post owned by request.user."""
    if request.method == "POST":
        form = NewPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, f"Post “{post.title}” published.")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        form = NewPostForm()  # always empty
    return render(request, "blogs/post_form.html",
                  {"form": form, "heading": "New post",
                   "submit_label": "Publish"})


@login_required
def edit_post(request, pk):
    """Edit form.  Only the post's owner may open or submit it."""
    post = get_object_or_404(BlogPost, pk=pk)

    # Ownership is checked BEFORE the form is processed, for GET and POST.
    if post.owner != request.user:
        return HttpResponseForbidden(
            "You can edit only the posts you wrote.")

    if request.method == "POST":
        form = BlogPostEditForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, f"Post “{post.title}” updated.")
            return redirect("blogs:post_detail", pk=post.pk)
    else:
        form = BlogPostEditForm(instance=post)  # shows saved title and text
    return render(request, "blogs/post_form.html",
                  {"form": form, "heading": "Edit post",
                   "post": post, "submit_label": "Save changes"})
