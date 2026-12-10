from django.contrib.auth.models import User
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase, override_settings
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
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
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
        response = self.client.get(reverse("home"), secure=True)
        self.assertContains(response, "Practical guidance from Principal Systems")
        self.assertContains(response, 'href="/whitepaper/"')
        self.assertContains(response, "/static/psl/site.css")

    def test_whitepaper_list_shows_only_published(self):
        response = self.client.get(reverse("whitepaper:list"), secure=True)
        self.assertContains(response, "Best Practice Guide")
        self.assertContains(response, f'href="{self.live.get_absolute_url()}"')
        self.assertNotContains(response, "Draft Paper")

    def test_whitepaper_detail(self):
        response = self.client.get(self.live.get_absolute_url(), secure=True)
        self.assertContains(response, "Best Practice Guide")
        self.assertContains(response, "<p>Hello</p>")
        draft = self.client.get(
            reverse("whitepaper:detail", kwargs={"slug": self.draft.slug}), secure=True
        )
        self.assertEqual(draft.status_code, 404)

    def test_admin_login_page(self):
        response = self.client.get("/admin/", follow=True, secure=True)
        self.assertContains(response, "Log in")

    def test_missing_paper(self):
        response = self.client.get("/whitepaper/does-not-exist/", secure=True)
        self.assertEqual(response.status_code, 404)

    def test_empty_list(self):
        self.live.published = False
        self.live.save(update_fields=["published"])
        response = self.client.get("/whitepaper/", secure=True)
        self.assertContains(response, "No white papers have been published yet.")

    def test_slug_is_unique_across_drafts_and_published_posts(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Post.objects.create(
                title="Different title", slug=self.draft.slug, content="Text", author=self.author
            )

    def test_admin_can_create_a_draft_and_rejects_duplicate_generated_slug(self):
        admin = User.objects.create_superuser(username="editor")
        self.client.force_login(admin)
        url = reverse("admin:psl_post_add")
        post = {"title": "Editorial draft", "content": "Text", "author": admin.pk}
        response = self.client.post(url, post, secure=True)
        self.assertRedirects(
            response, reverse("admin:psl_post_changelist"), fetch_redirect_response=False
        )
        self.assertFalse(Post.objects.get(slug="editorial-draft").published)

        response = self.client.post(url, post, secure=True)
        self.assertFormError(
            response.context["adminform"].form, "slug", "Post with this Slug already exists."
        )


class PostSlugMigrationTest(TransactionTestCase):
    initial = [("psl", "0001_initial")]
    latest = [("psl", "0002_unique_post_slug")]

    def setUp(self):
        executor = MigrationExecutor(connection)
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(self.latest))
        old_apps = executor.migrate(self.initial).apps
        self.old_posts = old_apps.get_model("psl", "Post").objects

    def test_existing_published_url_wins_over_a_newer_draft(self):
        old_posts = self.old_posts
        author = User.objects.create_user(username="legacy")
        published = old_posts.create(title="Live", slug="shared", author_id=author.pk)
        draft = old_posts.create(title="Draft", slug="shared", published=False, author_id=author.pk)
        blank = old_posts.create(title="Old Blank Slug", slug="", author_id=author.pk)
        existing = old_posts.create(title="Collision", slug=f"shared-{draft.pk}", author_id=author.pk)

        MigrationExecutor(connection).migrate(self.latest)

        self.assertEqual(Post.objects.get(pk=published.pk).slug, "shared")
        self.assertEqual(Post.objects.get(pk=draft.pk).slug, f"shared-{draft.pk}-2")
        self.assertEqual(Post.objects.get(pk=blank.pk).slug, "old-blank-slug")
        self.assertEqual(Post.objects.get(pk=existing.pk).slug, f"shared-{draft.pk}")

    def test_blank_slugs_are_bounded_when_normalization_expands_the_title(self):
        author = User.objects.create_user(username="legacy")
        title = "ﬃ" * 255
        first = self.old_posts.create(title=title, slug="", author_id=author.pk)
        second = self.old_posts.create(title=title, slug="", author_id=author.pk)

        MigrationExecutor(connection).migrate(self.latest)

        prefix = "ffi" * 85
        suffix = f"-{second.pk}"
        self.assertEqual(Post.objects.get(pk=first.pk).slug, prefix)
        self.assertEqual(Post.objects.get(pk=second.pk).slug, prefix[:-len(suffix)] + suffix)
