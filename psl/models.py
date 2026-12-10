from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.template.defaultfilters import slugify


class PostManager(models.Manager):
    def live(self):
        return self.model.objects.filter(published=True)


class Post(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, blank=True, unique=True)
    content = models.TextField()
    published = models.BooleanField(default=True)
    author = models.ForeignKey(User, related_name="posts", on_delete=models.CASCADE)
    objects = PostManager()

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
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("whitepaper:detail", kwargs={"slug": self.slug})
