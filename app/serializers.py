from django.conf import settings
from rest_framework import serializers

from .models import BlogCategory, BlogComment, BlogPost, BlogTag


class BlogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = ("id", "name", "slug", "description", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class BlogTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogTag
        fields = ("id", "name", "slug", "created_at")
        read_only_fields = ("id", "created_at")


class BlogPostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(source="author.id", read_only=True)
    author_username = serializers.CharField(source="author.username", read_only=True)
    category_detail = BlogCategorySerializer(source="category", read_only=True)
    tags_detail = BlogTagSerializer(source="tags", many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(source="tags", queryset=BlogTag.objects.all(), many=True, required=False)

    class Meta:
        model = BlogPost
        fields = (
            "id",
            "author_id",
            "author_username",
            "category",
            "category_detail",
            "tags_detail",
            "tag_ids",
            "title",
            "slug",
            "excerpt",
            "content",
            "featured_image_url",
            "status",
            "allow_comments",
            "meta_title",
            "meta_description",
            "published_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "author_id", "author_username", "published_at", "created_at", "updated_at")

    def validate_status(self, value):
        request = self.context.get("request")
        if value != BlogPost.STATUS_DRAFT and not (request and request.user and request.user.is_staff):
            raise serializers.ValidationError("Only staff users can publish or archive posts.")
        return value

    def create(self, validated_data):
        tags = validated_data.pop("tags", [])
        post = BlogPost.objects.create(author=self.context["request"].user, **validated_data)
        post.tags.set(tags)
        return post

    def update(self, instance, validated_data):
        tags = validated_data.pop("tags", None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if tags is not None:
            instance.tags.set(tags)
        return instance


class BlogCommentSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(source="author.id", read_only=True)
    author_username = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = BlogComment
        fields = (
            "id",
            "post",
            "author_id",
            "author_username",
            "author_name",
            "author_email",
            "body",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "post", "author_id", "author_username", "status", "created_at", "updated_at")

    def create(self, validated_data):
        request = self.context["request"]
        post = self.context["post"]
        default_status = BlogComment.STATUS_PENDING
        if not getattr(settings, "DJUX_BLOG_COMMENTS_REQUIRE_APPROVAL", True):
            default_status = BlogComment.STATUS_APPROVED
        return BlogComment.objects.create(
            post=post,
            author=request.user if request.user.is_authenticated else None,
            status=default_status,
            **validated_data,
        )


class BlogCommentModerationSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogComment
        fields = ("id", "status", "body", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")
