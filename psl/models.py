from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(published=True)


class Post(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, blank=True, unique=True)
    content = models.TextField()
    published = models.BooleanField(default=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts"
    )
    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title

    def _set_slug(self):
        if not self.slug:
            self.slug = slugify(self.title) or "post"

    def clean(self):
        super().clean()
        self._set_slug()

    def save(self, *args, **kwargs):
        self._set_slug()
        return super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("whitepaper:detail", kwargs={"slug": self.slug})