"""Acceptance tests for Project 3 (the four rules from the assignment).

Run with:  python manage.py test blogs
"""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogRuleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mina = User.objects.create_user("mina", password="pw")
        cls.kai = User.objects.create_user("kai", password="pw")
        cls.post = BlogPost.objects.create(
            title="Mina's first post", text="Original text.", owner=cls.mina)

    # Rule 1: a guest can read the homepage and every post
    def test_guest_can_read_homepage_and_post(self):
        r = self.client.get(reverse("blogs:home"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Mina&#x27;s first post", html=False)
        r = self.client.get(reverse("blogs:post_detail", args=[self.post.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Original text.")

    # Rule 2: a guest is asked to log in before adding or editing
    def test_guest_cannot_add_or_edit(self):
        r = self.client.post(reverse("blogs:new_post"),
                             {"title": "x", "text": "y"})
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("login"), r.url)
        r = self.client.get(reverse("blogs:edit_post", args=[self.post.pk]))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("login"), r.url)

    # Rule 3: the author publishes, then edits the same record
    def test_author_creates_then_edits_same_post(self):
        self.client.force_login(self.mina)
        r = self.client.post(reverse("blogs:new_post"),
                             {"title": "New post", "text": "First draft"})
        new_pk = BlogPost.objects.get(title="New post").pk
        self.assertRedirects(r, reverse("blogs:post_detail", args=[new_pk]))
        created = BlogPost.objects.get(pk=new_pk)
        self.assertEqual(created.owner, self.mina)
        count = BlogPost.objects.count()

        r = self.client.post(reverse("blogs:edit_post", args=[new_pk]),
                             {"title": "New post (edited)", "text": "Second draft"})
        self.assertRedirects(r, reverse("blogs:post_detail", args=[new_pk]))
        edited = BlogPost.objects.get(pk=new_pk)
        self.assertEqual(edited.title, "New post (edited)")
        self.assertEqual(BlogPost.objects.count(), count)  # still one record

    # Rule 4: another signed-in author cannot edit somebody else's post
    def test_other_user_cannot_edit(self):
        self.client.force_login(self.kai)
        r = self.client.get(reverse("blogs:edit_post", args=[self.post.pk]))
        self.assertEqual(r.status_code, 403)
        r = self.client.post(reverse("blogs:edit_post", args=[self.post.pk]),
                             {"title": "hacked", "text": "hacked"})
        self.assertEqual(r.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Mina's first post")
