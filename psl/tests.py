from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Post


class SimpleTest(TestCase):
    def test_basic_addition(self):
        """
        Tests that 1 + 1 always equals 2.
        """
        self.assertEqual(1 + 1, 2)


@override_settings(
    WHITENOISE_AUTOREFRESH=True,
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    },
)
class PostTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_superuser(username="editor")
        cls.published = Post.objects.create(
            author=cls.author,
            title="Published white paper",
            content="First paragraph.\n\n<script>not markup</script>",
        )
        cls.draft = Post.objects.create(
            author=cls.author,
            title="Draft white paper",
            content="Unpublished content.",
            published=False,
        )

    def test_home_links_to_white_papers(self):
        response = self.client.get("/", secure=True)
        self.assertContains(response, 'href="/whitepaper/"')
        self.assertTemplateUsed(response, "index.html")

    def test_list_links_published_papers_and_excludes_drafts(self):
        response = self.client.get("/whitepaper/", secure=True)
        self.assertContains(response, self.published.title)
        self.assertContains(response, f'href="{self.published.get_absolute_url()}"')
        self.assertNotContains(response, self.draft.title)
        self.assertNotContains(response, self.draft.get_absolute_url())

    def test_empty_state_when_no_papers_are_published(self):
        Post.objects.update(published=False)
        response = self.client.get("/whitepaper/", secure=True)
        self.assertContains(response, "No white papers have been published yet.")

    def test_detail_displays_plain_text_content(self):
        response = self.client.get(self.published.get_absolute_url(), secure=True)
        self.assertContains(response, self.published.title)
        self.assertContains(response, "<p>First paragraph.</p>")
        self.assertContains(response, "&lt;script&gt;not markup&lt;/script&gt;")
        self.assertNotContains(response, "<script>not markup</script>")

    def test_draft_is_not_public(self):
        response = self.client.get(self.draft.get_absolute_url(), secure=True)
        self.assertEqual(response.status_code, 404)

    def test_unknown_slug_returns_404(self):
        response = self.client.get("/whitepaper/does-not-exist/", secure=True)
        self.assertEqual(response.status_code, 404)

    def test_get_absolute_url_uses_the_generated_slug(self):
        self.assertEqual(self.published.slug, "published-white-paper")
        self.assertEqual(self.published.get_absolute_url(), "/whitepaper/published-white-paper/")

    def test_slug_is_unique_even_if_a_draft_uses_it(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Post.objects.create(
                author=self.author,
                title="Different title",
                slug=self.draft.slug,
                content="Duplicate slug.",
            )

    def test_admin_requires_login(self):
        response = self.client.get("/admin/", secure=True)
        self.assertRedirects(response, "/admin/login/?next=/admin/", fetch_redirect_response=False)

    def test_admin_can_author_a_draft(self):
        self.client.force_login(self.author)
        self.assertContains(self.client.get("/admin/", secure=True), "Posts")
        response = self.client.post(
            reverse("admin:psl_post_add"),
            {"title": "Editorial draft", "content": "Text", "author": self.author.pk},
            secure=True,
        )
        self.assertRedirects(
            response, reverse("admin:psl_post_changelist"), fetch_redirect_response=False
        )
        draft = Post.objects.get(title="Editorial draft")
        self.assertEqual(draft.slug, "editorial-draft")
        self.assertFalse(draft.published)

    def test_admin_rejects_duplicate_generated_slug(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("admin:psl_post_add"),
            {"title": self.draft.title, "content": "New text", "author": self.author.pk},
            secure=True,
        )
        self.assertFormError(response.context["adminform"].form, "slug", "Post with this Slug already exists.")
