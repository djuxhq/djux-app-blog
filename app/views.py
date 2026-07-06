from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from .models import BlogCategory, BlogComment, BlogPost, BlogTag
from .serializers import (
    BlogCategorySerializer,
    BlogCommentModerationSerializer,
    BlogCommentSerializer,
    BlogPostSerializer,
    BlogTagSerializer,
)


class IsStaffUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class IsAuthorOrStaff(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return bool(request.user and request.user.is_authenticated and (request.user.is_staff or obj.author_id == request.user.id))


class StaffWriteOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class BlogCategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = BlogCategorySerializer
    permission_classes = [StaffWriteOrReadOnly]

    def get_queryset(self):
        queryset = BlogCategory.objects.all()
        if not (self.request.user and self.request.user.is_staff):
            queryset = queryset.filter(is_active=True)
        return queryset


class BlogCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogCategorySerializer
    permission_classes = [IsStaffUser]
    lookup_field = "slug"
    queryset = BlogCategory.objects.all()


class BlogTagListCreateView(generics.ListCreateAPIView):
    serializer_class = BlogTagSerializer
    permission_classes = [StaffWriteOrReadOnly]
    queryset = BlogTag.objects.all()


class BlogTagDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogTagSerializer
    permission_classes = [IsStaffUser]
    lookup_field = "slug"
    queryset = BlogTag.objects.all()


class BlogPostListCreateView(generics.ListCreateAPIView):
    serializer_class = BlogPostSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        queryset = BlogPost.objects.select_related("author", "category").prefetch_related("tags")
        user = self.request.user
        if user and user.is_authenticated and user.is_staff:
            pass
        else:
            queryset = queryset.filter(status=BlogPost.STATUS_PUBLISHED, published_at__lte=timezone.now())
        category = self.request.query_params.get("category")
        tag = self.request.query_params.get("tag")
        author = self.request.query_params.get("author")
        if category:
            queryset = queryset.filter(category__slug=category)
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        if author:
            queryset = queryset.filter(author_id=author)
        return queryset.distinct()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class BlogPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogPostSerializer
    lookup_field = "slug"

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsAuthorOrStaff()]

    def get_queryset(self):
        queryset = BlogPost.objects.select_related("author", "category").prefetch_related("tags")
        user = self.request.user
        if user and user.is_authenticated and user.is_staff:
            return queryset
        if user and user.is_authenticated:
            return queryset.filter(status=BlogPost.STATUS_PUBLISHED, published_at__lte=timezone.now()) | queryset.filter(author=user)
        return queryset.filter(status=BlogPost.STATUS_PUBLISHED, published_at__lte=timezone.now())

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        return context


class BlogPostCommentListCreateView(generics.ListCreateAPIView):
    serializer_class = BlogCommentSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_post(self):
        return generics.get_object_or_404(
            BlogPost,
            slug=self.kwargs["slug"],
            status=BlogPost.STATUS_PUBLISHED,
            published_at__lte=timezone.now(),
            allow_comments=True,
        )

    def get_queryset(self):
        post = self.get_post()
        queryset = post.comments.select_related("author")
        if self.request.user and self.request.user.is_staff:
            return queryset
        return queryset.filter(status=BlogComment.STATUS_APPROVED)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["request"] = self.request
        context["post"] = self.get_post()
        return context

    def create(self, request, *args, **kwargs):
        post = self.get_post()
        serializer = self.get_serializer(data=request.data, context={"request": request, "post": post})
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        return Response(BlogCommentSerializer(comment).data, status=status.HTTP_201_CREATED)


class BlogCommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogCommentModerationSerializer
    permission_classes = [IsStaffUser]
    lookup_field = "id"
    queryset = BlogComment.objects.select_related("post", "author")
