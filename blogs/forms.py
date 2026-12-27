"""Two separate forms for writing and editing an article.

NewPostForm is always empty when opened; BlogPostEditForm starts from an
existing instance.  Both only expose title and text: the owner and the
date are filled in by the view, never by the client.
"""

from django import forms
from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Post title",
                                            "class": "form-control"}),
            "text": forms.Textarea(attrs={"rows": 10,
                                          "placeholder": "Write your article here...",
                                          "class": "form-control"}),
        }
        labels = {"title": "Title", "text": "Text"}


class NewPostForm(BlogPostForm):
    """Add form: one record is created; owner is set by the view."""


class BlogPostEditForm(BlogPostForm):
    """Edit form: pre-filled with the saved title and text."""
