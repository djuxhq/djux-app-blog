import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from blog.models import BlogCategory, BlogComment, BlogPost, BlogTag


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def staff_user():
    User = get_user_model()
    return User.objects.create_user(
        username="admin",
        email="admin@example.com",
        password="password123",
        is_staff=True,
    )


@pytest.fixture
def normal_user():
    User = get_user_model()
    return User.objects.create_user(username="ada", email="ada@example.com", password="password123")


@pytest.mark.django_db
def test_staff_can_create_category_and_tag(api_client, staff_user):
    api_client.force_authenticate(user=staff_user)

    category = api_client.post(reverse("blog-categories-list"), {"name": "News", "slug": "news"}, format="json")
    tag = api_client.post(reverse("blog-tags-list"), {"name": "Django", "slug": "django"}, format="json")

    assert category.status_code == 201
    assert tag.status_code == 201
    assert BlogCategory.objects.get(slug="news").name == "News"
    assert BlogTag.objects.get(slug="django").name == "Django"


@pytest.mark.django_db
def test_authenticated_author_can_create_draft_post(api_client, normal_user):
    category = BlogCategory.objects.create(name="News", slug="news")
    tag = BlogTag.objects.create(name="Django", slug="django")
    api_client.force_authenticate(user=normal_user)

    response = api_client.post(
        reverse("blog-posts-list"),
        {
            "category": category.id,
            "tag_ids": [tag.id],
            "title": "First post",
            "slug": "first-post",
            "content": "Body",
        },
        format="json",
    )

    assert response.status_code == 201
    post = BlogPost.objects.get(slug="first-post")
    assert post.author == normal_user
    assert post.status == BlogPost.STATUS_DRAFT
    assert list(post.tags.values_list("slug", flat=True)) == ["django"]


@pytest.mark.django_db
def test_non_staff_cannot_publish_post(api_client, normal_user):
    api_client.force_authenticate(user=normal_user)

    response = api_client.post(
        reverse("blog-posts-list"),
        {"title": "Publish", "slug": "publish", "content": "Body", "status": "published"},
        format="json",
    )

    assert response.status_code == 400
    assert "status" in response.data


@pytest.mark.django_db
def test_public_list_only_shows_published_posts(api_client, normal_user):
    BlogPost.objects.create(author=normal_user, title="Draft", slug="draft", content="Draft")
    published = BlogPost.objects.create(
        author=normal_user,
        title="Published",
        slug="published",
        content="Published",
        status=BlogPost.STATUS_PUBLISHED,
        published_at=timezone.now(),
    )

    response = api_client.get(reverse("blog-posts-list"))

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [published.id]


@pytest.mark.django_db
def test_author_can_update_own_post(api_client, normal_user):
    post = BlogPost.objects.create(author=normal_user, title="Draft", slug="draft", content="Draft")
    api_client.force_authenticate(user=normal_user)

    response = api_client.patch(reverse("blog-posts-detail", kwargs={"slug": post.slug}), {"title": "Updated"}, format="json")

    assert response.status_code == 200
    post.refresh_from_db()
    assert post.title == "Updated"


@pytest.mark.django_db
def test_comment_creation_requires_published_post_and_defaults_pending(api_client, normal_user):
    post = BlogPost.objects.create(
        author=normal_user,
        title="Published",
        slug="published",
        content="Published",
        status=BlogPost.STATUS_PUBLISHED,
        published_at=timezone.now(),
    )
    api_client.force_authenticate(user=normal_user)

    response = api_client.post(
        reverse("blog-post-comments-list", kwargs={"slug": post.slug}),
        {"body": "Nice post", "author_name": "Ada"},
        format="json",
    )

    assert response.status_code == 201
    comment = BlogComment.objects.get()
    assert comment.status == BlogComment.STATUS_PENDING
    assert comment.author == normal_user


@pytest.mark.django_db
def test_public_comments_only_show_approved(api_client, normal_user):
    post = BlogPost.objects.create(
        author=normal_user,
        title="Published",
        slug="published",
        content="Published",
        status=BlogPost.STATUS_PUBLISHED,
        published_at=timezone.now(),
    )
    approved = BlogComment.objects.create(post=post, body="Approved", status=BlogComment.STATUS_APPROVED)
    BlogComment.objects.create(post=post, body="Pending", status=BlogComment.STATUS_PENDING)

    response = api_client.get(reverse("blog-post-comments-list", kwargs={"slug": post.slug}))

    assert response.status_code == 200
    assert [item["id"] for item in response.data] == [approved.id]


@pytest.mark.django_db
def test_staff_can_moderate_comment(api_client, staff_user, normal_user):
    post = BlogPost.objects.create(
        author=normal_user,
        title="Published",
        slug="published",
        content="Published",
        status=BlogPost.STATUS_PUBLISHED,
        published_at=timezone.now(),
    )
    comment = BlogComment.objects.create(post=post, body="Pending", status=BlogComment.STATUS_PENDING)
    api_client.force_authenticate(user=staff_user)

    response = api_client.patch(reverse("blog-comments-detail", kwargs={"id": comment.id}), {"status": "approved"}, format="json")

    assert response.status_code == 200
    comment.refresh_from_db()
    assert comment.status == BlogComment.STATUS_APPROVED
