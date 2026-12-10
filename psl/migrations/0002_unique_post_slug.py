from django.db import migrations, models
from django.db.models import Count
from django.utils.text import slugify


def repair_slugs(apps, schema_editor):
    posts = apps.get_model("psl", "Post").objects.using(schema_editor.connection.alias)
    duplicates = list(
        posts.order_by()
        .exclude(slug="")
        .values("slug")
        .annotate(count=Count("pk"))
        .filter(count__gt=1)
        .values_list("slug", flat=True)
    )
    max_length = posts.model._meta.get_field("slug").max_length

    def assign_slug(post, base):
        candidate = base[:max_length]
        sequence = 0
        while posts.filter(slug=candidate).exists():
            sequence += 1
            suffix = f"-{post.pk}" if sequence == 1 else f"-{post.pk}-{sequence}"
            candidate = f"{base[:max_length - len(suffix)]}{suffix}"
        posts.filter(pk=post.pk).update(slug=candidate)

    for slug in duplicates:
        for post in posts.filter(slug=slug).order_by("-published", "-created_at", "pk")[1:]:
            assign_slug(post, slug)
    for post in posts.filter(slug="").order_by("pk"):
        assign_slug(post, slugify(post.title) or "post")


class Migration(migrations.Migration):
    dependencies = [("psl", "0001_initial")]

    operations = [
        migrations.RunPython(repair_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="post",
            name="slug",
            field=models.SlugField(blank=True, max_length=255, unique=True),
        ),
    ]
