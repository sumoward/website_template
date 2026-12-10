from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Post


class SimpleTest(TestCase):
    def test_basic_addition(self):
        """
        Tests that 1 + 1 always equals 2.
        """
        self.assertEqual(1 + 1, 2)


class SmokeTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user("author", password="unused")
        cls.live = Post.objects.create(
            title="Best Practice Guide", content="Hello", author=cls.author
        )
        cls.draft = Post.objects.create(
            title="Draft Paper", content="Hidden", published=False, author=cls.author
        )

    def test_slug_is_generated_from_title(self):
        self.assertEqual(self.live.slug, "best-practice-guide")
        self.assertEqual(self.live.get_absolute_url(), "/whitepaper/best-practice-guide/")

    def test_homepage(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Principal systems webpage")
        self.assertContains(response, 'href="/whitepaper/"')
        self.assertContains(response, "/static/css/bootstrap.min.css")

    def test_whitepaper_list_shows_only_published(self):
        response = self.client.get(reverse("whitepaper:list"))
        self.assertContains(response, "Best Practice Guide")
        self.assertNotContains(response, "Draft Paper")

    def test_whitepaper_detail(self):
        response = self.client.get(self.live.get_absolute_url())
        self.assertContains(response, "Best Practice Guide")
        draft = self.client.get(reverse("whitepaper:detail", kwargs={"slug": self.draft.slug}))
        self.assertEqual(draft.status_code, 404)

    def test_admin_login_page(self):
        response = self.client.get("/admin/", follow=True)
        self.assertContains(response, "Log in")
