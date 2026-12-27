"""Data model for the personal blog.

A BlogPost is one article record.  The fields follow the Django tutorial
("Blog" and "Protected Blog"): title / text / date_added describe the
article, and owner links it to the user who wrote it so that only that
user may change it.
"""

from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    """One article.  Two posts with the same title are still two records."""

    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        null=True,
        blank=True,
        help_text="Author of the post (the signed-in user who saved it).",
    )

    class Meta:
        ordering = ["-date_added"]  # newest first
        verbose_name = "blog post"
        verbose_name_plural = "blog posts"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blogs:post_detail", args=[self.pk])
