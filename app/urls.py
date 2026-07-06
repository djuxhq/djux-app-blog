from django.urls import path

from .views import (
    BlogCategoryDetailView,
    BlogCategoryListCreateView,
    BlogCommentDetailView,
    BlogPostCommentListCreateView,
    BlogPostDetailView,
    BlogPostListCreateView,
    BlogTagDetailView,
    BlogTagListCreateView,
)

urlpatterns = [
    path("categories/", BlogCategoryListCreateView.as_view(), name="blog-categories-list"),
    path("categories/<slug:slug>/", BlogCategoryDetailView.as_view(), name="blog-categories-detail"),
    path("tags/", BlogTagListCreateView.as_view(), name="blog-tags-list"),
    path("tags/<slug:slug>/", BlogTagDetailView.as_view(), name="blog-tags-detail"),
    path("posts/", BlogPostListCreateView.as_view(), name="blog-posts-list"),
    path("posts/<slug:slug>/", BlogPostDetailView.as_view(), name="blog-posts-detail"),
    path("posts/<slug:slug>/comments/", BlogPostCommentListCreateView.as_view(), name="blog-post-comments-list"),
    path("comments/<int:id>/", BlogCommentDetailView.as_view(), name="blog-comments-detail"),
]
