# djux-app-blog

Blog app for Djux projects with posts, categories, tags, comments, publishing workflow, and public read APIs.

## Install

```bash
djux add auth
djux add blog
python manage.py migrate
```

## Settings

```python
DJUX_BLOG_COMMENTS_REQUIRE_APPROVAL = True
```

When approval is enabled, new comments are stored as `pending` until staff approves them.

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/blog/posts/` | Public list of published posts. Staff see all posts. |
| POST | `/api/blog/posts/` | Authenticated users create posts. |
| GET | `/api/blog/posts/<slug>/` | Public published post detail. Authors/staff can read drafts. |
| PATCH/DELETE | `/api/blog/posts/<slug>/` | Post author or staff update/delete. |
| GET/POST | `/api/blog/posts/<slug>/comments/` | List approved comments or create a comment. |
| PATCH/DELETE | `/api/blog/comments/<id>/` | Staff-only moderate comments. |
| GET/POST | `/api/blog/categories/` | List categories; staff create categories. |
| GET/PATCH/DELETE | `/api/blog/categories/<slug>/` | Staff manage one category. |
| GET/POST | `/api/blog/tags/` | List tags; staff create tags. |
| GET/PATCH/DELETE | `/api/blog/tags/<slug>/` | Staff manage one tag. |

## Publishing

Posts support `draft`, `published`, and `archived` statuses. Setting a post to `published` automatically sets `published_at` if it was empty.

## Notes

- Slugs are unique and used as stable public identifiers.
- Public post list only includes `published` posts with `published_at <= now`.
- Authors can edit their own posts. Staff can manage all posts, categories, tags, and comments.
- Comment bodies are stored as plain text; render them safely in clients.
