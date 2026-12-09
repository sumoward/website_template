from django.views.generic import DetailView, ListView

from .models import Post


class PublishedPostsMixin:
    def get_queryset(self):
        return super().get_queryset().published()


class PostListView(PublishedPostsMixin, ListView):
    model = Post


class PostDetailView(PublishedPostsMixin, DetailView):
    model = Post
